# IndustryFlow AI

A responsive operations dashboard with a React/Vite frontend and FastAPI + SQLite backend. The seeded workspace is clearly presented as demo data.

## Requirements

- Python 3.10+
- Node.js 18+

## Run locally

From the project directory, start the API in one terminal:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Start the frontend in another terminal:

```bash
npm install
npm run dev
```

Open the Vite URL printed in the terminal. The API docs are at `http://localhost:8000/docs`. SQLite creates `backend/industryflow.db` on first launch and seeds 15 products, 10 employees, 10 customers, 5 suppliers, and 10 orders. Delete that database file to reset the demo data.

## Working flows

- Add products, record stock-in/out, edit product details, and delete products via the API (`DELETE /api/products/{id}`). Stock-out validates available quantity. Low-stock alerts are created at or below the reorder point, deduplicated while unresolved, and resolved after stock rises above the threshold.
- Dashboard and all views refresh every 8 seconds. Inventory CSV export is available from Reports.
- Employees can be added and their current attendance status toggled. Customers can be added with opportunity stage and follow-up date. Orders can be progressed through their lifecycle. Notifications include stock, overdue follow-up, and delayed-order conditions.
- Analytics and AI insight cards are computed from records in the database. Insights are operational suggestions based on available records, not confirmed forecasts.

## Demo access and scope

The interface shows an Administrator demo profile and Settings describes the three role tiers. API authentication and authorization are not enabled in this hackathon demonstration; add an identity provider and server-side role checks before using with real users. Attendance is a current roster status rather than a historical punch ledger, and customer interactions are not yet stored as a separate history. Product create, movement, and threshold editing are available in the UI; product updates and deletes are exposed by the REST API.

## Public deployment

A Docker and Render Blueprint setup is included. Create a GitHub repository, push this project, then in Render choose **New + → Blueprint** and select the repository. Render reads `render.yaml`, builds the frontend and FastAPI service together, and assigns a public `*.onrender.com` URL. The root URL serves the website; `/api/health` is the service health check.

The default SQLite database is appropriate for a hackathon demo. Render's free instance uses ephemeral storage, so operational edits can reset after a restart or redeploy. Use a persistent disk or managed PostgreSQL before relying on saved records.
