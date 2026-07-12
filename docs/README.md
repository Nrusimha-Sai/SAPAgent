# Enterprise Metadata-Driven Analytical Agentic AI for SAP S/4HANA

This project provides an Analytical Intelligence Engine that connects directly to SAP S/4HANA OData V4 APIs. It parses live metadata, executes optimized deterministic queries using Polars, and integrates an LLM (Gemini/OpenAI) *strictly* for natural language intent parsing and response formatting.

## Architecture

1. **Metadata Intelligence**: Discovers and classifies SAP schema at startup from OData `$metadata` files (Sales & Purchase).
2. **LLM Query Planner**: Determines intent and generates a deterministic query plan.
3. **Execution Engine**:
   - Fetches exactly the needed data natively via `httpx` and normalizes the payload.
   - Computes aggregations, KPIs, trends, and rankings completely locally using `polars`.

## Setup

1. Copy `.env.example` to `.env` (or create `.env`) and add your variables:
   ```env
   # SAP Configuration
   SAP_USERNAME=your_username
   SAP_PASSWORD=your_password
   SAP_CLIENT=100
   SAP_SALES_ORDER_URL=https://yawss4hsbx.sapyash.com:44301/sap/opu/odata4/sap/api_salesorder/srvd_a2x/sap/salesorder/0001
   SAP_PURCHASE_ORDER_URL=https://yawss4hsbx.sapyash.com:44301/sap/opu/odata4/sap/api_purchaseorder_2/srvd_a2x/sap/purchaseorder/0001

   # LLM Configuration
   LLM_API_KEY=your_key
   ```
2. Install dependencies (e.g. `pip install -r backend/requirements.txt`).

## Running the Application

To run the FastAPI server, you **must navigate into the `backend` directory** because `main.py` is located there:

```bash
cd backend
python -m uvicorn main:app --reload
```

## Documentation

Full architectural documentation, including the implementation plan, tasks, and walkthroughs, can be found in the `docs/` folder:
- [docs/implementation_plan.md](docs/implementation_plan.md)
- [docs/task.md](docs/task.md)
- [docs/walkthrough.md](docs/walkthrough.md)
