from functools import lru_cache
import logging

from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableSerializable
from langchain_openai import ChatOpenAI
from pydantic import BaseModel

from ...config import settings

logger = logging.getLogger(__name__)


class BlogOutlineChainInput(BaseModel):
    category: str
    talking_points: list[str]
    highlight_products: list[str]
    product_names: list[str]


class BlogOutlineChainOutput(BaseModel):
    blog_post: str


_BLOG_OUTLINE_PARSER = PydanticOutputParser(pydantic_object=BlogOutlineChainOutput)

_BLOG_OUTLINE_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            (
                "You are a merchandising editor. Draft a single markdown blog post centered on the "
                "provided category. Highlight up to two supplied products organically, mention each "
                "product name verbatim, and keep the content grounded in the talking points. The post "
                "must stay in the same language as the supplied product descriptions. Return JSON "
                "only: {format_instructions}."
            ),
        ),
        (
            "human",
            (
                "Category focus: {category}\n"
                "Supporting talking points:\n{talking_points}"
                "Products to highlight:\n{highlight_products}"
                "Product names (use exactly): {product_names}"
            ),
        ),
    ]
).partial(format_instructions=_BLOG_OUTLINE_PARSER.get_format_instructions())


@lru_cache(maxsize=1)
def _build_blog_outline_chain() -> RunnableSerializable:
    api_key = settings.openai_api_key
    if api_key is None:
        raise RuntimeError("Missing OpenAI API key. Set OPENAI_API_KEY in environment.")
    reasoning_config = None
    if settings.openai_reasoning_effort:
        reasoning_config = {"effort": settings.openai_reasoning_effort}

    chat_model = ChatOpenAI(
        api_key=api_key,
        model=settings.openai_model,
        temperature=0.3,
        max_retries=3,
        reasoning=reasoning_config,
    )
    return _BLOG_OUTLINE_PROMPT | chat_model | _BLOG_OUTLINE_PARSER


async def generate_blog_outline(
    input_payload: BlogOutlineChainInput,
) -> BlogOutlineChainOutput:
    chain = _build_blog_outline_chain()
    logger.info("Calling LLM for blog outline (category=%r)", input_payload.category)
    return await chain.ainvoke(input_payload.model_dump())
