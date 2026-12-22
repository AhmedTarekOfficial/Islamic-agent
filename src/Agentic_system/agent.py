import os

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import (
    ModelRequest,
    SummarizationMiddleware,
    dynamic_prompt,
)
from langchain_groq import ChatGroq

from src.Agentic_system import instructions
from src.Agentic_system.functions import (
    AgentContext,
    get_learner_profile,
    knowledge_rag_search,
    quran_semantic_search,
    quran_verse_lookup,
    update_learner_profile,
    web_search,
)
from src.Routes.chat_store import get_chat_store

load_dotenv()

MODEL_NAME = os.getenv("GROQ_MODEL", "qwen/qwen3.8-27b")

_llm_kwargs: dict = {
    "model": MODEL_NAME,
    "max_tokens": 2000,
    "temperature": 0.2,
    "model_kwargs": {"parallel_tool_calls": False},
}
if "qwen" in MODEL_NAME.lower():
    _llm_kwargs["reasoning_format"] = "hidden"
elif "gpt-oss" in MODEL_NAME.lower():
    _llm_kwargs["reasoning_effort"] = "low"

llm = ChatGroq(**_llm_kwargs)

tools = [
    web_search,
    quran_verse_lookup,
    quran_semantic_search,
    knowledge_rag_search,
    get_learner_profile,
    update_learner_profile,
]

# Built-in LangChain rolling summarization: compresses older turns automatically
# on long conversations (10+ messages or 4,500+ tokens) while keeping the last 6 intact.
summarization_middleware = SummarizationMiddleware(
    model=llm,
    trigger=[("messages", 10), ("tokens", 4500)],
    keep=("messages", 6),
)


@dynamic_prompt
def learner_aware_prompt(request: ModelRequest) -> str:
    """Inject persistent cross-session learner profile and active UI language."""
    ctx = getattr(getattr(request, "runtime", None), "context", None)
    user_id = getattr(ctx, "user_id", "default_user") or "default_user"
    language = getattr(ctx, "language", "ar") or "ar"

    prompt = instructions.systtem_prompt
    profile_block = get_chat_store().format_learner_profile_for_prompt(user_id)
    if profile_block:
        prompt += (
            "\n\nملف المتعلم المحفوظ (استخدمه لتكييف مستوى الشرح والأسلوب وتجنب تكرار ما أتقنه):\n"
            f"{profile_block}"
        )
    if language == "en":
        prompt += (
            "\n\nLanguage preference: The user interface is set to English. "
            "Respond in clear, accessible English unless the user explicitly asks in Arabic."
        )
    return prompt


agent = create_agent(
    model=llm,
    tools=tools,
    middleware=[summarization_middleware, learner_aware_prompt],
    context_schema=AgentContext,
)
