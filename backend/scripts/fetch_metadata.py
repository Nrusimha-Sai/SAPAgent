import asyncio
import os
import httpx
from dotenv import load_dotenv

# Load environment variables
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))

USERNAME = os.environ.get("SAP_USERNAME")
PASSWORD = os.environ.get("SAP_PASSWORD")
CLIENT = os.environ.get("SAP_CLIENT")
SALES_URL = os.environ.get("SAP_SALES_ORDER_URL")
PURCHASE_URL = os.environ.get("SAP_PURCHASE_ORDER_URL")

async def fetch_and_save(url, filename):
    metadata_url = f"{url.rstrip('/')}/$metadata"
    params = {}
    if CLIENT:
        params["sap-client"] = CLIENT
        
    print(f"Fetching {metadata_url} with params {params}")
    
    async with httpx.AsyncClient(auth=(USERNAME, PASSWORD), verify=False) as client:
        response = await client.get(metadata_url, params=params, headers={"Accept": "application/xml"})
        if response.status_code == 200:
            filepath = os.path.join(os.path.dirname(__file__), "..", "data", "sample_metadata", filename)
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(response.text)
            print(f"Successfully saved to {filepath}")
        else:
            print(f"Failed to fetch {metadata_url}: {response.status_code}")
            print(response.text)

async def main():
    await fetch_and_save(SALES_URL, "sales_order_metadata.xml")
    await fetch_and_save(PURCHASE_URL, "purchase_order_metadata.xml")

if __name__ == "__main__":
    asyncio.run(main())
