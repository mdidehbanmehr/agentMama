"""Compatibility wrapper that exposes the specific LLM chains used by services."""

from .llm import (
    BlogOutlineChainInput,
    BlogOutlineChainOutput,
    ProductChannelChainInput,
    ProductChannelChainOutput,
    generate_blog_outline as _generate_blog_outline,
    generate_product_channel_assets as _generate_product_channel_assets,
    generate_title as _generate_title,
)

__all__ = [
    "BlogOutlineChainInput",
    "BlogOutlineChainOutput",
    "ProductChannelChainInput",
    "ProductChannelChainOutput",
    "generate_title",
    "generate_product_channel_assets",
    "generate_blog_outline",
]


async def generate_title(
    original_title: str | None,
    manufacturer: str | None = None,
    model: str | None = None,
    product_group: str | None = None,
    description: str | None = None,
) -> str:
    return await _generate_title(
        original_title,
        manufacturer=manufacturer,
        model=model,
        product_group=product_group,
        description=description,
    )


async def generate_product_channel_assets(
    input_payload: ProductChannelChainInput,
) -> ProductChannelChainOutput:
    return await _generate_product_channel_assets(input_payload)


async def generate_blog_outline(
    input_payload: BlogOutlineChainInput,
) -> BlogOutlineChainOutput:
    return await _generate_blog_outline(input_payload)
