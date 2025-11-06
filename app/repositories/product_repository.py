from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import Product


async def upsert_products(session: AsyncSession, products: list[dict[str, Any]]) -> list[Product]:
    stored: list[Product] = []
    for product_data in products:
        lookup_key = product_data.get("article_number") or product_data.get("ean")
        existing = None
        if lookup_key:
            result = await session.execute(
                select(Product).where(
                    (Product.article_number == lookup_key) | (Product.ean == lookup_key)
                )
            )
            existing = result.scalar_one_or_none()
        if existing:
            for field, value in product_data.items():
                setattr(existing, field, value)
            stored.append(existing)
        else:
            product = Product(**product_data)
            session.add(product)
            stored.append(product)
    await session.commit()
    for product in stored:
        await session.refresh(product)
    return stored


async def list_products(session: AsyncSession) -> list[Product]:
    result = await session.execute(select(Product))
    return result.scalars().all()


async def get_product_by_id(session: AsyncSession, product_id: UUID) -> Product | None:
    result = await session.execute(select(Product).where(Product.id == product_id))
    return result.scalar_one_or_none()
