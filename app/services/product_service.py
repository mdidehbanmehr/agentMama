from __future__ import annotations

import csv
import io
import logging
from typing import Any

import httpx
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import settings
from ..models import Product
from ..repositories import product_repository
from .llm_service import (
    BlogOutlineChainInput,
    ProductChannelChainInput,
    generate_blog_outline,
    generate_product_channel_assets,
    generate_title,
)
from ..controllers.products.schemas import (
    ImproveTitlesResponse,
    ImprovedTitleSample,
    ProductMarketingAssetsRequest,
    ProductMarketingAssetsResponse,
    ProductMarketingChannelAssets,
    MarketingProductSummary,
    BlogOutlineRequest,
    BlogOutlineResponse,
    ValidationIssue,
)

logger = logging.getLogger(__name__)


FEED_FIELD_MAP = {
    "Artnr": "article_number",
    "Varugrupp": "product_group",
    "Produktnamn": "product_name",
    "Tillverkare": "manufacturer",
    "Modell": "model",
    "EAN": "ean",
    "Lagersaldo": "stock_quantity",
    "Pris": "price",
    "Kampanjvara(1/0)": "is_campaign_item",
    "Frakt": "shipping_cost",
    "URL": "product_url",
    "BildURL": "image_url",
    "Beskrivning": "description",
}


async def fetch_feed_text() -> str:
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(settings.product_feed_url)
            response.raise_for_status()
            return response.text
    except httpx.HTTPError as exc:
        raise RuntimeError(f"Failed to fetch product feed: {exc!s}") from exc


def _convert_row(raw_row: dict[str, str]) -> dict[str, Any]:
    row: dict[str, Any] = {}
    for swedish_key, english_key in FEED_FIELD_MAP.items():
        value = raw_row.get(swedish_key, "").strip()
        if not value:
            row[english_key] = None
            continue
        if english_key in {"price", "shipping_cost"}:
            value = value.replace(",", ".")
            try:
                row[english_key] = float(value)
            except ValueError:
                row[english_key] = None
        elif english_key == "stock_quantity":
            try:
                row[english_key] = int(float(value))
            except ValueError:
                row[english_key] = None
        elif english_key == "is_campaign_item":
            row[english_key] = value in {"1", "true", "True"}
        else:
            row[english_key] = value
    return row


def parse_feed(feed_text: str) -> list[dict[str, Any]]:
    reader = csv.DictReader(io.StringIO(feed_text), delimiter=";")
    products: list[dict[str, Any]] = []
    for raw_row in reader:
        if not raw_row:
            continue
        products.append(_convert_row(raw_row))
    return products


def validate_products(products: list[Product]) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    for product in products:
        reasons: list[str] = []
        if product.price is None or float(product.price) <= 0:
            reasons.append("missing_or_invalid_price")
        if not product.ean:
            reasons.append("missing_gtin")
        if not product.image_url or not product.image_url.startswith("http"):
            reasons.append("missing_or_invalid_image_url")
        if reasons:
            issues.append(
                ValidationIssue(
                    product_id=product.id,
                    article_number=product.article_number,
                    reasons=reasons,
                )
            )
    return issues


async def ingest_products(session: AsyncSession) -> int:
    feed_text = await fetch_feed_text()
    parsed_products = parse_feed(feed_text)
    stored_products = await product_repository.upsert_products(session, parsed_products)
    logger.info("Ingested %s products", len(stored_products))
    return len(stored_products)


def _needs_title_improvement(product: Product) -> bool:
    if not product.product_name:
        return True
    return len(product.product_name.split()) < 2


async def preview_improved_titles(session: AsyncSession) -> ImproveTitlesResponse:
    products = await product_repository.list_products(session)
    total_products = len(products)
    validation_issues = validate_products(products)

    improvable_products = [product for product in products if _needs_title_improvement(product)]
    improved_examples: list[ImprovedTitleSample] = []

    for product in improvable_products:
        new_title = await generate_title(
            product.product_name,
            manufacturer=product.manufacturer,
            model=product.model,
            product_group=product.product_group,
            description=product.description,
        )
        improved_examples.append(
            ImprovedTitleSample(
                product_id=product.id,
                previous_title=product.product_name,
                improved_title=new_title,
            )
        )

    return ImproveTitlesResponse(
        total_products=total_products,
        flagged_products=len(validation_issues),
        improved_count=len(improved_examples),
        improved_examples=improved_examples,
    )


async def generate_product_marketing_assets(
    session: AsyncSession, request: ProductMarketingAssetsRequest
) -> ProductMarketingAssetsResponse:
    product = await product_repository.get_product_by_id(session, request.product_id)
    if product is None:
        raise RuntimeError("Product not found.")
    if not product.product_name:
        raise RuntimeError("Selected product is missing a title.")
    if not product.description:
        raise RuntimeError("Selected product is missing a description.")

    chain_input = ProductChannelChainInput(
        title=product.product_name,
        description=(product.description or "")[:600],
        category=product.product_group or "General",
        manufacturer=product.manufacturer or "",
        model=product.model or "",
    )

    result = await generate_product_channel_assets(chain_input)

    return ProductMarketingAssetsResponse(
        product=MarketingProductSummary(
            product_id=product.id,
            product_name=product.product_name,
            product_group=product.product_group,
            manufacturer=product.manufacturer,
            model=product.model,
            description=(product.description or "")[:300],
        ),
        assets=ProductMarketingChannelAssets(**result.assets.model_dump()),
        model=settings.openai_model,
    )


async def generate_category_blog_outline(
    session: AsyncSession, request: BlogOutlineRequest
) -> BlogOutlineResponse:
    products = await product_repository.list_products(session)
    category_lower = request.category.lower()

    talking_points: list[str] = []
    highlight_products: list[tuple[str, str]] = []
    highlight_names: list[str] = []
    for product in products:
        product_category = (product.product_group or "").lower()
        if category_lower in product_category or product_category in category_lower:
            snippet = product.description or product.product_name or ""
            if snippet:
                talking_points.append(f"{product.product_name or 'Product'}: {snippet[:200]}")
            if len(highlight_products) < 2:
                highlight_products.append((product.product_name or "Product", (product.description or "")[:200]))
                highlight_names.append(product.product_name or "Product")
        if len(talking_points) >= 8:
            break

    if not talking_points:
        talking_points.append(
            f"Highlight common customer questions and trends for {request.category} products."
        )
    if not highlight_products:
        placeholder = (
            f"{request.category} hero product",
            "Beskriv produktens hållbarhet, användningsområden och kundnytta.",
        )
        highlight_products.append(placeholder)
        highlight_names.append(placeholder[0])

    chain_input = BlogOutlineChainInput(
        category=request.category,
        talking_points=talking_points,
        highlight_products=[
            f"{name}: {snippet}" for name, snippet in highlight_products
        ],
        product_names=highlight_names,
    )

    result = await generate_blog_outline(chain_input)

    return BlogOutlineResponse(
        category=request.category,
        blog_post=result.blog_post,
        model=settings.openai_model,
    )
