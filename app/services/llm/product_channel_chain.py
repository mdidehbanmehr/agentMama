from functools import lru_cache
import logging

from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableSerializable
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

from ...config import settings

logger = logging.getLogger(__name__)


class ProductChannelChainInput(BaseModel):
    title: str
    description: str | None = None
    category: str | None = None
    manufacturer: str | None = None
    model: str | None = None


class ProductChannelAssets(BaseModel):
    google_ads_headline: str = Field(description="Single PPC-ready headline.")
    instagram_caption: str = Field(description="Single caption tailored for Instagram.")
    short_form_video_script: str = Field(
        description="Single idea or script for TikTok or YouTube Shorts."
    )


class ProductChannelChainOutput(BaseModel):
    assets: ProductChannelAssets


_PRODUCT_CHANNEL_PARSER = PydanticOutputParser(pydantic_object=ProductChannelChainOutput)

_PRODUCT_CHANNEL_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            (
                "You are a concise performance marketer. Reuse the supplied product details to "
                "produce exactly one Google Ads headline, one Instagram caption, and one short-form "
                "video script. "
                "Respect the source facts and respond as JSON: {format_instructions}."
            ),
        ),
        (
            "human",
            (
                "Product title: {title}\n"
                "Category: {category}\n"
                "Manufacturer: {manufacturer}\n"
                "Model: {model}\n"
                "Description: {description}"
            ),
        ),
    ]
).partial(format_instructions=_PRODUCT_CHANNEL_PARSER.get_format_instructions())


@lru_cache(maxsize=1)
def _build_product_channel_chain() -> RunnableSerializable:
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
    return _PRODUCT_CHANNEL_PROMPT | chat_model | _PRODUCT_CHANNEL_PARSER


async def generate_product_channel_assets(
    input_payload: ProductChannelChainInput,
) -> ProductChannelChainOutput:
    chain = _build_product_channel_chain()
    logger.info("Calling LLM for channel assets (title=%r)", input_payload.title)
    return await chain.ainvoke(input_payload.model_dump())
