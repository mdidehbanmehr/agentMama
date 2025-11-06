import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, HttpUrl


class ProductBase(BaseModel):
    article_number: str | None = None
    product_group: str | None = None
    product_name: str | None = None
    manufacturer: str | None = None
    model: str | None = None
    ean: str | None = None
    stock_quantity: int | None = None
    price: float | None = None
    is_campaign_item: bool = False
    shipping_cost: float | None = None
    product_url: HttpUrl | None = None
    image_url: HttpUrl | None = None
    description: str | None = None


class ProductRead(ProductBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ValidationIssue(BaseModel):
    product_id: uuid.UUID | None = None
    article_number: str | None = None
    reasons: list[str]


class ImprovedTitleSample(BaseModel):
    product_id: uuid.UUID
    previous_title: str | None
    improved_title: str


class ImproveTitlesResponse(BaseModel):
    total_products: int
    flagged_products: int
    improved_count: int
    improved_examples: list[ImprovedTitleSample]


class ImproveTitleResponse(BaseModel):
    product_id: uuid.UUID
    original_title: str | None
    improved_title: str
    model: str
    metadata: dict[str, Any] | None = None
