"""LLM chain modules for the marketing service."""

from .title_chain import generate_title
from .product_channel_chain import (
    ProductChannelChainInput,
    ProductChannelChainOutput,
    generate_product_channel_assets,
)
from .blog_outline_chain import (
    BlogOutlineChainInput,
    BlogOutlineChainOutput,
    generate_blog_outline,
)

__all__ = [
    "generate_title",
    "ProductChannelChainInput",
    "ProductChannelChainOutput",
    "generate_product_channel_assets",
    "BlogOutlineChainInput",
    "BlogOutlineChainOutput",
    "generate_blog_outline",
]
