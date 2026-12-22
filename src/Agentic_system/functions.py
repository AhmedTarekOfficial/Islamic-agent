from dataclasses import dataclass
import os

import requests
from dotenv import load_dotenv
from langchain.tools import ToolRuntime, tool
from langchain_tavily import TavilySearch

from src.Agentic_system import quran_search
from src.Agentic_system.retrival import retrieve_and_augment
from src.Routes.chat_store import get_chat_store


@dataclass
class AgentContext:
    """Runtime context injected into LangChain tools and middleware per request."""

    user_id: str = "default_user"
    language: str = "ar"

load_dotenv()

QURAN_API_URL = os.getenv(
    "QURAN_API_URL", "https://api.alquran.cloud/v1/ayah/{ref}/editions/{editions}"
).strip()
QURAN_EDITIONS = os.getenv("QURAN_EDITIONS", "quran-uthmani,ar.muyassar").replace(" ", "")


def _truncate(text: str, limit: int) -> str:
    cleaned = str(text or "").strip()
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[:limit].rstrip() + "..."


@tool
def web_search(questions: str) -> dict:
    """بحث سريع في islamweb.net عن فتاوى ومصادر إسلامية موثوقة."""
    query = questions.strip()
    if not query:
        return {"error": "نص البحث فارغ"}

    try:
        search = TavilySearch(
            max_results=2,
            topic="general",
            include_answer=False,
            include_raw_content=False,
            include_domains=["islamweb.net"],
        )
        raw = search.invoke(query)
    except Exception as e:
        return {"error": f"تعذر الاتصال بخدمة البحث حالياً: {e}", "results": []}

    items = raw.get("results", []) if isinstance(raw, dict) else (raw if isinstance(raw, list) else [])
    compact_results = []
    for item in items[:2]:
        if not isinstance(item, dict):
            continue
        compact_results.append(
            {
                "title": _truncate(item.get("title", ""), 120),
                "url": str(item.get("url", "")).strip(),
                "content": _truncate(item.get("content", ""), 260),
            }
        )
    return {"query": query, "results": compact_results}


@tool
def quran_verse_lookup(surah: int, ayah: int) -> dict:
    """جلب نص آية بالرسم العثماني والتفسير الميسر برقم السورة (1-114) ورقم الآية."""
    if not 1 <= surah <= 114:
        return {"error": "رقم السورة لازم يكون بين 1 و 114"}
    if ayah < 1:
        return {"error": "رقم الآية لازم يكون 1 أو أكبر"}

    url = QURAN_API_URL.format(ref=f"{surah}:{ayah}", editions=QURAN_EDITIONS)
    try:
        response = requests.get(url, timeout=10)
        data = response.json()
    except (requests.RequestException, ValueError) as e:
        return {"error": f"فشل الاتصال بـ Quran API: {e}"}

    if data.get("code") != 200:
        return {"error": data.get("data", "الآية غير موجودة")}

    editions = {item["edition"]["identifier"]: item for item in data["data"]}
    arabic = editions["quran-uthmani"]

    return {
        "surah_number": surah,
        "surah_name": arabic["surah"]["name"],
        "ayah_number": ayah,
        "text": arabic["text"],
        "tafsir_muyassar": _truncate(editions["ar.muyassar"]["text"], 280),
        "juz": arabic["juz"],
        "page": arabic["page"],
    }


@tool
def quran_semantic_search(query: str, top_k: int = 3) -> list[dict] | dict:
    """بحث هجين (تطابق نصي + BM25 + بحث دلالي بالمعنى) في جميع آيات القرآن الكريم والتفسير الميسر."""
    query = query.strip()
    if not query:
        return {"error": "نص البحث مينفعش يكون فاضي"}
    top_k = max(1, min(top_k, 5))
    try:
        results = quran_search.search(query, top_k)
        return [
            {
                "surah_number": v.get("surah_number"),
                "surah_name": v.get("surah_name", ""),
                "ayah_number": v.get("ayah_number"),
                "text": v.get("text", ""),
                "tafsir_muyassar": _truncate(v.get("tafsir_muyassar", ""), 180),
                "juz": v.get("juz"),
                "page": v.get("page"),
                "score": v.get("score"),
            }
            for v in results
        ]
    except FileNotFoundError:
        return {"error": "فهرس القرآن مش موجود، شغل: python -m src.Agentic_system.quran_search"}


@tool
def knowledge_rag_search(
    query: str,
    keywords: str = "",
    category: str = "",
    top_k: int = 3,
) -> dict:
    """بحث هجين في مكتبة كتب إنجليزية متخصصة فقط في الشبهات الإلحادية والفلسفية (مثل ديفيد هيوم وتوماس باين).
    لا تستخدمها لأسئلة العقيدة الإسلامية أو الفقه أو القرآن؛ مرّر مصطلحات إنجليزية في keywords عند الحاجة.
    """
    query = query.strip()
    if not query:
        return {"error": "نص البحث مينفعش يكون فاضي"}
    top_k = max(1, min(top_k, 4))
    try:
        out = retrieve_and_augment(
            query,
            keywords=keywords.strip() or None,
            category=category.strip() or None,
            top_k=top_k,
        )
        # Return concise non-duplicated chunks to stay well inside LLM TPM limits
        compact_results = [
            {
                "rank": r.get("rank"),
                "book_title": r.get("book_title", ""),
                "category": r.get("category", ""),
                "page_start": r.get("page_start", 0),
                "hybrid_score": round(float(r.get("hybrid_score", 0.0)), 3),
                "text": _truncate(r.get("text", ""), 300),
            }
            for r in (out.get("results") or [])[:top_k]
        ]
        response: dict = {
            "query": out.get("query", query),
            "results": compact_results,
        }
        if not compact_results:
            response["message"] = (
                "لم يتم العثور على مقاطع ذات صلة كافية في كتب القاعدة المعرفية لهذا السؤال؛ "
                "جرّب إعادة صياغة الكلمات المفتاحية بالإنجليزية أو استخدم أداة بحث أخرى."
            )
        return response
    except FileNotFoundError:
        return {
            "error": "القاعدة المعرفية غير مفهرسة بعد، شغل: python -m src.Agentic_system.retrival --index"
        }


@tool
def get_learner_profile(runtime: ToolRuntime[AgentContext]) -> dict:
    """استرجاع ملف المتعلم المحفوظ عبر الجلسات (المستوى العلمي، اللغة المفضلة، الاهتمامات، والتقدم)."""
    ctx = runtime.context
    user_id = ctx.user_id if ctx else "default_user"
    return get_chat_store().get_learner_profile(user_id)


@tool
def update_learner_profile(
    runtime: ToolRuntime[AgentContext],
    name: str = "",
    level: str = "",
    preferred_language: str = "",
    add_interest: str = "",
    add_studied_topic: str = "",
    add_note: str = "",
) -> dict:
    """حفظ أو تحديث ملف المتعلم الدائم عبر المحادثات (المستوى: beginner/intermediate/advanced، اللغة أو اللهجة المفضلة، الاهتمامات، المواضيع المدروسة، أو ملاحظة مهمة)."""
    ctx = runtime.context
    user_id = ctx.user_id if ctx else "default_user"
    return get_chat_store().update_learner_profile(
        user_id,
        name=name or None,
        level=level or None,
        preferred_language=preferred_language or None,
        add_interests=[add_interest] if add_interest.strip() else None,
        add_studied_topics=[add_studied_topic] if add_studied_topic.strip() else None,
        add_notes=[add_note] if add_note.strip() else None,
    )
