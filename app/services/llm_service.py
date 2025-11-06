import logging
from functools import lru_cache

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableSerializable
from langchain_openai import ChatOpenAI

from ..config import settings

logger = logging.getLogger(__name__)


_title_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            (
                "You are an expert e-commerce merchandiser. Rewrite product titles to make them "
                "descriptive, compelling, and within 6 words. Use the same language as the provided "
                "product information (description, manufacturer, etc.), avoid marketing fluff, and "
                "highlight the key differentiators such as manufacturer, model, and target use."
            ),
        ),
        (
            "human",
            (
                "Current title: {title}\n"
                "Product information:\n"
                "- Manufacturer: {manufacturer}\n"
                "- Model: {model}\n"
                "- Product group: {group}\n"
                "- Description excerpt: {description}\n"
                "Return only the improved title text."
            ),
        ),
    ]
)


@lru_cache(maxsize=1)
def _build_chain() -> RunnableSerializable:
    api_key = settings.openai_api_key
    if api_key is None:
        raise RuntimeError("Missing OpenAI API key. Set OPENAI_API_KEY in environment.")
    reasoning_config = None
    if settings.openai_reasoning_effort:
        reasoning_config = {"effort": settings.openai_reasoning_effort}

    chat_model = ChatOpenAI(
        api_key=api_key,
        model=settings.openai_model,
        temperature=0.4,
        max_retries=3,
        reasoning=reasoning_config,
    )
    return _title_prompt | chat_model | StrOutputParser()


async def generate_title(
    original_title: str | None,
    manufacturer: str | None = None,
    model: str | None = None,
    product_group: str | None = None,
    description: str | None = None,
) -> str:
    chain = _build_chain()
    logger.info(
        "Calling LLM for title improvement (title=%r, manufacturer=%r, model=%r)",
        original_title,
        manufacturer,
        model,
    )
    # return "predicted title improved"
    return await chain.ainvoke(
        {
            "title": original_title or "Untitled Product",
            "manufacturer": manufacturer or "Unknown",
            "model": model or "Unknown",
            "group": product_group or "General",
            "description": (description or "")[:400],
        }
    )
