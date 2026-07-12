# Integrate Real SAP S/4HANA Sandboxes

The system currently uses a single `SAP_BASE_URL`. Since SAP S/4HANA OData V4 APIs often expose different services on different paths (e.g., `api_salesorder` vs `api_purchaseorder_2`), we need to update the configuration, client, and tools to route queries to the correct domain-specific URL.

## Open Questions
> [!IMPORTANT]
> The metadata XML you provided was truncated because it is very large. 
> How would you like to handle the full metadata files?
> **Option A**: You can manually save the full XML contents into `backend/data/sample_metadata/sales_order_metadata.xml` and `backend/data/sample_metadata/purchase_order_metadata.xml`.
> **Option B**: If you provide the SAP credentials (Username/Password) in the `.env` file, I can write a script to automatically download the V4 `$metadata` directly from those URLs.

## Proposed Changes

### Configuration
Update `settings.py` and `.env` to replace `SAP_BASE_URL` with domain-specific URLs.

#### [MODIFY] [settings.py](file:///g:/SAPAgent/backend/config/settings.py)
- Remove `base_url`.
- Add `sales_order_url` and `purchase_order_url`.

#### [MODIFY] [.env](file:///g:/SAPAgent/backend/.env)
- Remove `SAP_BASE_URL`.
- Add `SAP_SALES_ORDER_URL` and `SAP_PURCHASE_ORDER_URL`.

### SAP Integration Layer
Update the `SAPClient` and `ODataQueryBuilder` to accept the URL dynamically per request rather than globally.

#### [MODIFY] [sap/models.py](file:///g:/SAPAgent/backend/sap/models.py)
- Add `base_url` to the `SAPRequest` model.

#### [MODIFY] [sap/query_builder.py](file:///g:/SAPAgent/backend/sap/query_builder.py)
- Ensure the builder uses the `base_url` provided by the `SAPRequest`.

#### [MODIFY] [sap/client.py](file:///g:/SAPAgent/backend/sap/client.py)
- Remove the global base URL resolution; use the URL from the `SAPRequest`.

### Domain Tools
Update the tools to inject the correct URL based on their domain.

#### [MODIFY] [tools/sales_tool.py](file:///g:/SAPAgent/backend/tools/sales_tool.py)
- Inject `settings.sap.sales_order_url` into the `SAPRequest`.

#### [MODIFY] [tools/purchase_tool.py](file:///g:/SAPAgent/backend/tools/purchase_tool.py)
- Inject `settings.sap.purchase_order_url` into the `SAPRequest`.

## Verification Plan
1. Start the application.
2. Verify that `main.py` parses the real XML metadata (once provided) without error.
3. Test a `/analyze` request and verify that the `ODataQueryBuilder` constructs the correct URL for the respective domain.
