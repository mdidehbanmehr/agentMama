# Product Feed Enhancer

FastAPI service that downloads the HEfitness CSV product feed, stores the data in PostgreSQL, validates for common issues, and uses LangChain + OpenAI to improve product titles.

---

## Step-by-step Guide

### 1. Clone & Configure
```bash
git clone <repo-url> product-feed-enhancer
cd product-feed-enhancer
cp .env .env.local  # optional if you want a local copy
```
Edit `.env` (or `.env.local`) with your chosen credentials and paste your OpenAI key.

### 2. Start PostgreSQL with Docker
```bash
docker compose up
```
This boots a PostgreSQL 15 container with the credentials from `.env`. Verify it is running:
```bash
docker ps
```

### 3. Create Python Environment & Install Dependencies
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
For development/testing install extras:
```bash
pip install -r requirements-dev.txt
```

### 4. Launch the API
```bash
uvicorn app.main:app --reload
```
The API listens on `http://localhost:8000`.

### 5. Use the Endpoints
- `GET /healthz` – sanity check
- `POST /products/ingest` – fetch the HEfitness feed and store products in PostgreSQL
- `GET /products/improve-titles` – preview AI-improved titles for all products with weak titles (no DB writes). Response includes total product count, number of flagged items, and a list of proposed improved titles.
- `POST /products/marketing-assets` – submit a `product_id` and receive a single Google Ads headline, Instagram caption, and short-form video script tailored to that product.
- `POST /products/blog-outline` – provide a category name to generate a markdown blog post that highlights up to two products detected in that category.

Example curl sequence:
```bash
curl -X POST http://localhost:8000/products/ingest
curl http://localhost:8000/products/improve-titles
curl -X POST http://localhost:8000/products/marketing-assets -H "Content-Type: application/json" -d '{"product_id": "<uuid>"}'
curl -X POST http://localhost:8000/products/blog-outline -H "Content-Type: application/json" -d '{"category": "HEfitness"}'
```

### 6. Run the Integration Tests
```bash
pytest
```
Tests call the real services (feed, database, OpenAI). Ensure PostgreSQL is running and `OPENAI_API_KEY` is set before executing.
