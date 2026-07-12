"""Sales Tool — domain tool for Sales Order analytics."""
from __future__ import annotations
from tools.base_tool import BaseTool
from config.settings import get_settings

class SalesTool(BaseTool):
    """Sales domain tool. Handles A_SalesOrder and A_SalesOrderItem."""
    def get_domain(self) -> str:
        return "sales"

    def get_base_url(self) -> str:
        return get_settings().sap.sales_order_url
