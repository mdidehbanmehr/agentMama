import pytest
from httpx import ASGITransport, AsyncClient


PRODUCT_ID_PLACEHOLDER = "ee046742-78bf-451a-9c66-1df51875f258"


# @pytest.mark.asyncio
# async def test_marketing_assets_endpoint(test_app):
#     if PRODUCT_ID_PLACEHOLDER == "":
#         pytest.skip("Populate PRODUCT_ID_PLACEHOLDER with a real product ID before running this test.")

#     app, _ = test_app

#     transport = ASGITransport(app=app)
#     async with AsyncClient(transport=transport, base_url="http://test") as client:
#         response = await client.post(
#             "/products/marketing-assets",
#             json={"product_id": PRODUCT_ID_PLACEHOLDER},
#         )

#     if response.status_code == 503:
#         pytest.skip(f"Marketing assets endpoint unavailable: {response.text}")

#     assert response.status_code == 200
#     payload = response.json()
#     print("Marketing assets payload:", payload)

#     assert payload["product"]["product_id"] == PRODUCT_ID_PLACEHOLDER
#     assets = payload["assets"]
#     assert isinstance(assets.get("google_ads_headline"), str)
#     assert isinstance(assets.get("instagram_caption"), str)
#     assert isinstance(assets.get("short_form_video_script"), str)


@pytest.mark.asyncio
async def test_blog_outline_endpoint(test_app):
    app, _ = test_app
    category = "HEfitness"

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/products/blog-outline",
            json={"category": category},
        )

    if response.status_code == 503:
        pytest.skip(f"Blog outline endpoint unavailable: {response.text}")

    assert response.status_code == 200
    payload = response.json()
    print("Blog outline payload:", payload)

    assert payload["category"] == category
    assert isinstance(payload["blog_post"], str)
    assert payload["blog_post"]
