from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from ...db import get_session
from .schemas import (
    ImproveTitlesResponse,
    ProductMarketingAssetsRequest,
    ProductMarketingAssetsResponse,
    BlogOutlineRequest,
    BlogOutlineResponse,
)
from ...services import product_service

router = APIRouter(prefix="/products", tags=["products"])


@router.post("/ingest")
async def ingest_products(session: AsyncSession = Depends(get_session)) -> dict[str, int]:
    try:
        stored = await product_service.ingest_products(session)
        return {"stored_products": stored}
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover - top-level safety net
        raise HTTPException(status_code=500, detail="Failed to ingest products.") from exc


@router.get("/improve-titles", response_model=ImproveTitlesResponse)
async def improve_titles(session: AsyncSession = Depends(get_session)) -> ImproveTitlesResponse:
    try:
        return await product_service.preview_improved_titles(session)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=500, detail="Failed to improve product titles.") from exc


@router.post(
    "/marketing-assets",
    response_model=ProductMarketingAssetsResponse,
)
async def marketing_assets(
    payload: ProductMarketingAssetsRequest,
    session: AsyncSession = Depends(get_session),
) -> ProductMarketingAssetsResponse:
    try:
        return await product_service.generate_product_marketing_assets(session, payload)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=500, detail="Failed to build marketing assets.") from exc


@router.post("/blog-outline", response_model=BlogOutlineResponse)
async def blog_outline(
    payload: BlogOutlineRequest,
    session: AsyncSession = Depends(get_session),
) -> BlogOutlineResponse:
    try:
        return await product_service.generate_category_blog_outline(session, payload)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=500, detail="Failed to build blog outline.") from exc
