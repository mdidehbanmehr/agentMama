import uuid

import pytest
from httpx import ASGITransport, AsyncClient


# @pytest.mark.asyncio
# async def test_ingest_creates_products_and_flags(test_app):
#     app, session_factory = test_app
#     transport = ASGITransport(app=app)
#     async with AsyncClient(transport=transport, base_url="http://test") as client:
#         response = await client.post("/products/ingest")
#     if response.status_code == 503:
#         pytest.skip("Product feed unavailable or external dependency offline.")
#     assert response.status_code == 200
#     payload = response.json()
#     assert payload["total_products"] >= 1
#     assert isinstance(payload["flagged_products"], list)
#     if payload["flagged_products"]:
#         flagged = payload["flagged_products"][0]
#         uuid.UUID(flagged["product_id"])
#         assert isinstance(flagged["reasons"], list)
#     async with session_factory() as session:
#         products = (await session.execute(select(Product))).scalars().all()
#         assert len(products) == payload["total_products"]

    
@pytest.mark.asyncio
async def test_improve_titles_preview(test_app):
    app, _ = test_app

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/products/improve-titles")

    if response.status_code == 503:
        print("Improve titles response (503):", response.text)
        pytest.skip("External dependencies unavailable for title improvement.")

    assert response.status_code == 200
    payload = response.json()
    print("Improve titles payload:", payload)

    assert "total_products" in payload
    assert "flagged_products" in payload
    assert "improved_count" in payload
    assert payload["total_products"] >= 0
    assert payload["flagged_products"] >= 0
    assert payload["improved_count"] >= 0

    samples = payload.get("improved_examples", [])
    for sample in samples:
        uuid.UUID(sample["product_id"])
        assert sample["improved_title"]
