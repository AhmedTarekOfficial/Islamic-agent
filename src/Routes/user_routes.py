"""FastAPI routes connecting the frontend UI to the Islamic Agentic System."""

from __future__ import annotations

import ast
import base64
import io
import json
import logging
import re
import xml.etree.ElementTree as ET
import zipfile
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator
from pypdf import PdfReader

from src.Agentic_system.agent import AgentContext, agent, llm, tools
from src.Routes.chat_store import get_chat_store

logger = logging.getLogger(__name__)

# Legacy router kept for direct GET compatibility
router = APIRouter(prefix="/questions", tags=["Questions"])

# Primary structured API router used by the frontend UI
api_router = APIRouter(prefix="/api", tags=["Agent API"])

MAX_ATTACHMENT_BYTES = 10 * 1024 * 1024  # 10 MB per file
MAX_ATTACHMENT_CHARS = 3500
# Pass fuller history into LangChain's SummarizationMiddleware (which auto-summarizes
# older turns while keeping the latest 6 messages verbatim).
MAX_HISTORY_MESSAGES = 30
MAX_SINGLE_HISTORY_MSG_CHARS = 3500


class UserQuestionRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)

    @field_validator("question")
    @classmethod
    def is_empty(cls, q: str) -> str:
        value = q.strip()
        if not value:
            raise ValueError("للاسف السؤال مينفعش تسيبه فاضي")
        return value


class AttachmentPayload(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    mime_type: str = Field(default="application/octet-stream", max_length=120)
    content_base64: str = Field(min_length=1, max_length=15_000_000)


class ChatRequest(BaseModel):
    question: str = Field(default="", max_length=4000)
    conversation_id: str | None = Field(default=None, max_length=128)
    user_id: str = Field(default="default_user", max_length=128)
    language: str = Field(default="ar", max_length=16)
    attachments: list[AttachmentPayload] = Field(default_factory=list, max_length=5)


class LearnerProfileUpdateRequest(BaseModel):
    name: str | None = Field(default=None, max_length=80)
    level: str | None = Field(default=None, max_length=40)
    preferred_language: str | None = Field(default=None, max_length=40)
    add_interests: list[str] | None = Field(default=None, max_length=12)
    add_studied_topics: list[str] | None = Field(default=None, max_length=15)
    add_notes: list[str] | None = Field(default=None, max_length=10)


def _trim_cleanly(text: str, limit: int) -> str:
    """Trim only very long messages at a newline or word boundary."""
    cleaned = text.strip()
    if len(cleaned) <= limit:
        return cleaned
    clipped = cleaned[:limit]
    cut = max(clipped.rfind("\n"), clipped.rfind(". "), clipped.rfind(" "))
    if cut > limit // 2:
        clipped = clipped[:cut]
    return clipped.rstrip() + "..."


def _slice_current_turn_messages(all_messages: list[Any]) -> list[Any]:
    """Return messages emitted after the final user message (safe under summarization)."""
    for idx in range(len(all_messages) - 1, -1, -1):
        msg = all_messages[idx]
        if getattr(msg, "type", "") == "human" or msg.__class__.__name__ == "HumanMessage":
            return all_messages[idx + 1 :]
    return all_messages


def _strip_thinking_blocks(text: str) -> str:
    """Remove model chain-of-thought <think>...</think> wrappers if emitted."""
    cleaned = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()
    return cleaned or text.strip()


def _coerce_message_text(content: Any) -> str:
    """Safely convert LangChain message content (str or content block list) to str."""
    if isinstance(content, str):
        return _strip_thinking_blocks(content)
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict) and item.get("type") == "text":
                parts.append(str(item.get("text", "")))
        return _strip_thinking_blocks("\n".join(parts))
    return _strip_thinking_blocks(str(content or ""))


def _parse_tool_payload(raw: Any) -> Any:
    """Parse a ToolMessage payload whether it is a JSON string, Python literal, or object."""
    if isinstance(raw, (dict, list)):
        return raw
    if not isinstance(raw, str):
        return raw
    text = raw.strip()
    if not text:
        return None
    try:
        return json.loads(text)
    except (ValueError, TypeError):
        pass
    try:
        return ast.literal_eval(text)
    except (ValueError, SyntaxError):
        return text


def _extract_sources_from_messages(
    new_messages: list[Any],
) -> tuple[list[dict[str, Any]], list[str]]:
    """Extract verified, real sources produced by agent tools in the current turn."""
    sources: list[dict[str, Any]] = []
    tools_used: list[str] = []
    seen_keys: set[str] = set()

    def add_source(key: str, item: dict[str, Any]) -> None:
        if key not in seen_keys:
            seen_keys.add(key)
            sources.append(item)

    for msg in new_messages:
        msg_type = getattr(msg, "type", "")
        if msg_type != "tool" and msg.__class__.__name__ != "ToolMessage":
            continue

        tool_name = str(getattr(msg, "name", "") or "").strip()
        if tool_name and tool_name not in tools_used:
            tools_used.append(tool_name)

        payload = _parse_tool_payload(getattr(msg, "content", None))
        if not payload:
            continue

        if tool_name == "quran_verse_lookup" and isinstance(payload, dict):
            if payload.get("error"):
                continue
            surah_name = str(payload.get("surah_name") or "").strip()
            ayah_num = payload.get("ayah_number")
            text = str(payload.get("text") or "").strip()
            tafsir = str(payload.get("tafsir_muyassar") or "").strip()
            juz = payload.get("juz")
            page = payload.get("page")
            if surah_name and ayah_num is not None:
                meta_parts = []
                if juz:
                    meta_parts.append(f"الجزء {juz}")
                if page:
                    meta_parts.append(f"صفحة {page}")
                add_source(
                    f"quran:{payload.get('surah_number', surah_name)}:{ayah_num}",
                    {
                        "type": "quran",
                        "tool": tool_name,
                        "label": f"{surah_name} : {ayah_num}",
                        "title": f"{surah_name} ({ayah_num})",
                        "excerpt": text,
                        "detail": tafsir,
                        "meta": " · ".join(meta_parts),
                    },
                )

        elif tool_name == "quran_semantic_search" and isinstance(payload, list):
            for verse in payload[:5]:
                if not isinstance(verse, dict) or verse.get("error"):
                    continue
                surah_name = str(verse.get("surah_name") or "").strip()
                ayah_num = verse.get("ayah_number")
                text = str(verse.get("text") or "").strip()
                tafsir = str(verse.get("tafsir_muyassar") or "").strip()
                if surah_name and ayah_num is not None:
                    add_source(
                        f"quran:{verse.get('surah_number', surah_name)}:{ayah_num}",
                        {
                            "type": "quran",
                            "tool": tool_name,
                            "label": f"{surah_name} : {ayah_num}",
                            "title": f"{surah_name} ({ayah_num})",
                            "excerpt": text,
                            "detail": tafsir,
                            "meta": (
                                f"الجزء {verse.get('juz')} · صفحة {verse.get('page')}"
                                if verse.get("juz") and verse.get("page")
                                else ""
                            ),
                        },
                    )

        elif tool_name == "knowledge_rag_search" and isinstance(payload, dict):
            results = payload.get("results") or []
            for item in results[:5]:
                if not isinstance(item, dict):
                    continue
                book_title = str(item.get("book_title") or "").strip()
                page_start = item.get("page_start")
                category = str(item.get("category") or "").strip()
                snippet = str(item.get("text") or "").strip()
                if not book_title:
                    continue
                page_label = f" (ص {page_start})" if page_start else ""
                add_source(
                    f"book:{book_title}:{page_start}",
                    {
                        "type": "book",
                        "tool": tool_name,
                        "label": f"{book_title}{page_label}",
                        "title": book_title,
                        "excerpt": snippet[:480] + ("..." if len(snippet) > 480 else ""),
                        "detail": category.replace("_", " "),
                        "meta": f"صفحة {page_start}" if page_start else "",
                    },
                )

        elif tool_name == "web_search":
            web_results = (
                payload.get("results", [])
                if isinstance(payload, dict)
                else (payload if isinstance(payload, list) else [])
            )
            for item in web_results[:4]:
                if not isinstance(item, dict):
                    continue
                url = str(item.get("url") or "").strip()
                title = str(item.get("title") or "").strip()
                content = str(item.get("content") or "").strip()
                if not (url or title):
                    continue
                add_source(
                    f"web:{url or title}",
                    {
                        "type": "web",
                        "tool": tool_name,
                        "label": (title[:42] + "...") if len(title) > 42 else (title or url),
                        "title": title or url,
                        "excerpt": content[:420] + ("..." if len(content) > 420 else ""),
                        "detail": url,
                        "url": url,
                        "meta": "islamweb.net" if "islamweb.net" in url else "",
                    },
                )

    return sources, tools_used


def _extract_docx_text(raw_bytes: bytes) -> str:
    """Extract plain paragraph text from a .docx ZIP XML archive without extra libraries."""
    with zipfile.ZipFile(io.BytesIO(raw_bytes)) as archive:
        if "word/document.xml" not in archive.namelist():
            return ""
        xml_data = archive.read("word/document.xml")
    root = ET.fromstring(xml_data)
    paragraphs: list[str] = []
    for p in root.iter():
        if p.tag.endswith("}p") or p.tag == "p":
            texts = [t.text for t in p.iter() if (t.tag.endswith("}t") or t.tag == "t") and t.text]
            line = "".join(texts).strip()
            if line:
                paragraphs.append(line)
    return "\n".join(paragraphs)


def _process_attachments(
    attachments: list[AttachmentPayload],
) -> tuple[list[dict[str, Any]], str]:
    """Decode and extract text from uploaded user attachments for the agent prompt."""
    metadata_list: list[dict[str, Any]] = []
    context_blocks: list[str] = []

    for att in attachments:
        b64 = att.content_base64
        if "," in b64 and b64.startswith("data:"):
            b64 = b64.split(",", 1)[1]

        try:
            raw_bytes = base64.b64decode(b64, validate=True)
        except Exception as exc:
            raise HTTPException(
                status_code=400,
                detail=f"تعذر قراءة الملف المرفق ({att.name}): تنسيق غير صالح.",
            ) from exc

        if len(raw_bytes) > MAX_ATTACHMENT_BYTES:
            raise HTTPException(
                status_code=413,
                detail=f"حجم الملف ({att.name}) يتجاوز الحد المسموح به (10 MB).",
            )

        lower_name = att.name.lower()
        mime = att.mime_type.lower()
        extracted_text = ""
        extraction_note = ""

        if lower_name.endswith(".pdf") or mime == "application/pdf":
            try:
                reader = PdfReader(io.BytesIO(raw_bytes))
                pages_text: list[str] = []
                total_len = 0
                for page_idx, page in enumerate(reader.pages, start=1):
                    page_str = (page.extract_text() or "").strip()
                    if not page_str:
                        continue
                    block = f"[صفحة {page_idx}]\n{page_str}"
                    pages_text.append(block)
                    total_len += len(block)
                    if total_len >= MAX_ATTACHMENT_CHARS:
                        break
                extracted_text = "\n\n".join(pages_text)[:MAX_ATTACHMENT_CHARS]
                if not extracted_text:
                    extraction_note = "الملف PDF لا يحتوي على نص قابل للاستخراج (قد يكون مصوراً)."
            except Exception:
                extraction_note = "تعذر استخراج النص من ملف PDF."

        elif lower_name.endswith(".docx") or "wordprocessingml" in mime:
            try:
                extracted_text = _extract_docx_text(raw_bytes)[:MAX_ATTACHMENT_CHARS]
            except Exception:
                extraction_note = "تعذر استخراج النص من مستند DOCX."

        elif (
            lower_name.endswith((".txt", ".md", ".csv", ".json"))
            or mime.startswith("text/")
        ):
            for encoding in ("utf-8", "cp1256", "latin-1"):
                try:
                    extracted_text = raw_bytes.decode(encoding)[:MAX_ATTACHMENT_CHARS]
                    break
                except UnicodeDecodeError:
                    continue

        elif mime.startswith("image/"):
            extraction_note = "تم إرفاق صورة؛ النموذج الحالي نصي فقط ولا يحلل محتوى الصور مباشرة."
        else:
            extraction_note = "نوع الملف غير مدعوم لاستخراج النص مباشرة."

        metadata_list.append(
            {
                "name": att.name,
                "mime_type": att.mime_type,
                "size_bytes": len(raw_bytes),
                "extracted_chars": len(extracted_text),
                "note": extraction_note,
            }
        )

        if extracted_text:
            context_blocks.append(
                f"--- محتوى الملف المرفق: {att.name} ---\n{extracted_text}\n--- نهاية الملف ---"
            )
        elif extraction_note:
            context_blocks.append(f"[ملاحظة حول المرفق {att.name}: {extraction_note}]")

    return metadata_list, "\n\n".join(context_blocks)


@router.get("/{user_question:path}")
async def user_question(user_question: str) -> str:
    clean_question = user_question.strip()
    if not clean_question:
        raise HTTPException(status_code=400, detail="للاسف السؤال مينفعش تسيبه فاضي")
    result = await agent.ainvoke(
        {"messages": [{"role": "user", "content": clean_question}]},
        context=AgentContext(user_id="default_user", language="ar"),
    )
    return _coerce_message_text(result["messages"][-1].content)


@api_router.get("/profile/{user_id}")
async def get_profile(user_id: str) -> dict[str, Any]:
    return get_chat_store().get_learner_profile(user_id)


@api_router.put("/profile/{user_id}")
async def update_profile(user_id: str, body: LearnerProfileUpdateRequest) -> dict[str, Any]:
    return get_chat_store().update_learner_profile(
        user_id,
        name=body.name,
        level=body.level,
        preferred_language=body.preferred_language,
        add_interests=body.add_interests,
        add_studied_topics=body.add_studied_topics,
        add_notes=body.add_notes,
    )


@api_router.get("/health")
async def health_check() -> dict[str, Any]:
    return {
        "status": "ok",
        "model": getattr(llm, "model_name", None) or getattr(llm, "model", "unknown"),
        "tools": [getattr(t, "name", str(t)) for t in tools],
    }


@api_router.get("/conversations")
async def list_conversations() -> dict[str, Any]:
    store = get_chat_store()
    return {"conversations": store.list_conversations()}


@api_router.get("/conversations/{conversation_id}")
async def get_conversation(conversation_id: str) -> dict[str, Any]:
    store = get_chat_store()
    conv = store.get_conversation(conversation_id)
    if conv is None:
        raise HTTPException(status_code=404, detail="المحادثة غير موجودة")
    return conv


@api_router.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str) -> dict[str, Any]:
    store = get_chat_store()
    deleted = store.delete_conversation(conversation_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="المحادثة غير موجودة")
    return {"deleted": True, "conversation_id": conversation_id}


@api_router.post("/chat")
async def chat_with_agent(body: ChatRequest) -> dict[str, Any]:
    clean_question = body.question.strip()
    if not clean_question and not body.attachments:
        raise HTTPException(
            status_code=400,
            detail="يرجى كتابة سؤالك أو إرفاق مستند نصي قبل الإرسال.",
        )

    attachments_meta, attachments_context = _process_attachments(body.attachments)

    if not clean_question and attachments_meta:
        clean_question = (
            "لخّص وبسّط محتوى الملف المرفق بوضوح."
            if body.language != "en"
            else "Summarize and simplify the attached document clearly."
        )

    store = get_chat_store()
    conversation_id = body.conversation_id
    history_messages: list[dict[str, str]] = []

    if conversation_id:
        existing = store.get_conversation(conversation_id)
        if existing is None:
            conversation_id = None
        else:
            raw_history = store.get_recent_history(
                conversation_id, limit=MAX_HISTORY_MESSAGES
            )
            history_messages = [
                {
                    "role": m["role"],
                    "content": _trim_cleanly(m["content"], MAX_SINGLE_HISTORY_MSG_CHARS),
                }
                for m in raw_history
            ]

    agent_prompt = clean_question
    if attachments_context:
        agent_prompt = f"{clean_question}\n\n{attachments_context}"

    invoke_messages = history_messages + [{"role": "user", "content": agent_prompt}]
    user_id = (body.user_id or "default_user").strip() or "default_user"

    result = None
    last_exc: Exception | None = None
    for attempt in range(3):
        try:
            result = await agent.ainvoke(
                {"messages": invoke_messages},
                context=AgentContext(user_id=user_id, language=body.language),
            )
            break
        except Exception as exc:
            last_exc = exc
            err_str = str(exc)
            if (
                attempt < 2
                and ("output_parse_failed" in err_str or "tool_use_failed" in err_str)
            ):
                logger.warning(
                    "Groq tool/output parse glitch on attempt %d, retrying...",
                    attempt + 1,
                )
                continue
            logger.exception("Agent invocation failed")
            if "413" in err_str or "Request too large" in err_str:
                detail_msg = (
                    "حجم السؤال أو المحادثة تجاوز حد التوكنز المسموح في الدقيقة على خطة Groq المجانية. "
                    "جرّب اختصار السؤال أو بدء محادثة جديدة."
                    if body.language != "en"
                    else "This request exceeded the per-minute token limit on Groq's free tier. Try shortening your prompt or starting a new chat."
                )
                raise HTTPException(status_code=413, detail=detail_msg) from exc
            if "429" in err_str or "rate_limit" in err_str.lower():
                detail_msg = (
                    "تم الوصول للحد المؤقت للطلبات في الدقيقة على Groq. انتظر بضع ثوانٍ ثم اضغط إعادة المحاولة."
                    if body.language != "en"
                    else "Temporary Groq rate limit reached. Please wait a few seconds and click Retry."
                )
                raise HTTPException(status_code=429, detail=detail_msg) from exc
            raise HTTPException(
                status_code=502,
                detail=f"تعذر الحصول على رد من النظام الذكي حالياً: {exc}",
            ) from exc

    if result is None:
        raise HTTPException(
            status_code=502,
            detail=f"تعذر الحصول على رد من النظام الذكي حالياً: {last_exc}",
        )

    all_messages = result.get("messages") or []
    if not all_messages:
        raise HTTPException(
            status_code=502,
            detail="لم يرجع النظام الذكي أي استجابة.",
        )

    new_messages = _slice_current_turn_messages(all_messages)
    sources, tools_used = _extract_sources_from_messages(new_messages)

    assistant_content = ""
    for msg in reversed(all_messages):
        if getattr(msg, "type", "") == "ai" or msg.__class__.__name__ == "AIMessage":
            candidate = _coerce_message_text(getattr(msg, "content", ""))
            if candidate:
                assistant_content = candidate
                break

    if not assistant_content:
        assistant_content = _coerce_message_text(getattr(all_messages[-1], "content", ""))

    # Create the conversation only after the agent succeeds so failed requests never leave empty threads
    if not conversation_id:
        title_seed = clean_question.splitlines()[0][:64]
        created = store.create_conversation(title_seed)
        conversation_id = created["id"]
        conversation_title = created["title"]
    else:
        conv_data = store.get_conversation(conversation_id)
        conversation_title = conv_data["title"] if conv_data else clean_question[:64]

    user_msg = store.add_message(
        conversation_id,
        "user",
        clean_question,
        attachments=attachments_meta,
    )
    assistant_msg = store.add_message(
        conversation_id,
        "assistant",
        assistant_content,
        sources=sources,
        tools_used=tools_used,
    )

    return {
        "conversation_id": conversation_id,
        "title": conversation_title,
        "user_message": user_msg,
        "assistant_message": assistant_msg,
        "tools_used": tools_used,
    }
