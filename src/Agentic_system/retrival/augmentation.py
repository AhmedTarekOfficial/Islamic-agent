"""Step 5: Build a clean LLM Augmentation context from the Top-10 ranked chunks."""

from langchain_core.prompts import PromptTemplate

AUGMENTATION_TEMPLATE = PromptTemplate.from_template(
    "=== السياق المعرفي المسترجع (Top {count} Hybrid RAG Results) ===\n"
    "السؤال/الموضوع: {query}\n"
    "التعليمات: استخدم المقتطفات التالية لفهم الحجج والمفاهيم الواردة في الكتب بدقة، "
    "واذكر اسم الكتاب ورقم الصفحة عند الاستشهاد، ثم قدّم إجابة منظمة ومفصلة.\n\n"
    "{sources}"
)


def build_augmented_context(query: str, results: list[dict]) -> str:
    """Format the ranked chunks into an augmented prompt block for the LLM."""
    if not results:
        return f"لم يتم العثور على مقاطع مطابقة في القاعدة المعرفية للسؤال: {query}"

    blocks: list[str] = []
    for r in results:
        header = (
            f"[مصدر {r['rank']}] الكتاب: {r['book_title']} | "
            f"التصنيف: {r['category']} | صفحة: {r['page_start']} | "
            f"Cosine: {r['cosine_similarity']:.3f} | Score: {r['hybrid_score']:.3f}"
        )
        blocks.append(f"{header}\n{r['text']}\n" + "-" * 60)

    return AUGMENTATION_TEMPLATE.format(
        count=len(results),
        query=query,
        sources="\n".join(blocks),
    )
