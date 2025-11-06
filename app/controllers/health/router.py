from fastapi import APIRouter
from fastapi.responses import JSONResponse

router = APIRouter(tags=["health"])


@router.get("/healthz")
async def healthcheck() -> JSONResponse:
    return JSONResponse(content={"status": "ok"})
