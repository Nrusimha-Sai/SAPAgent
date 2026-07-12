import asyncio
import os
import sys

# Add backend to path so we can import modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config.settings import get_settings
from sap.client import SAPClient
from sap.models import SAPRequest

async def main():
    settings = get_settings()
    client = SAPClient(settings.sap)
    await client.initialize()

    print("--- Testing SAP Sales Order API ---")
    req_sales = SAPRequest(
        base_url=settings.sap.sales_order_url,
        domain="sales",
        entity_set="SalesOrder",
        select=["SalesOrder", "TotalNetAmount", "TransactionCurrency"],
        top=1
    )
    try:
        res = await client.execute_query(req_sales)
        print(f"Success! Retrieved {res.count} records.")
        if res.data:
            print("Sample Data:", res.data[0])
    except Exception as e:
        print(f"Error fetching Sales Orders: {e}")

    print("\n--- Testing SAP Purchase Order API ---")
    req_purchase = SAPRequest(
        base_url=settings.sap.purchase_order_url,
        domain="purchase",
        entity_set="PurchaseOrder",
        select=["PurchaseOrder", "CompanyCode", "PurchasingOrganization"],
        top=1
    )
    try:
        res = await client.execute_query(req_purchase)
        print(f"Success! Retrieved {res.count} records.")
        if res.data:
            print("Sample Data:", res.data[0])
    except Exception as e:
        print(f"Error fetching Purchase Orders: {e}")
        
    await client.close()

if __name__ == "__main__":
    asyncio.run(main())
