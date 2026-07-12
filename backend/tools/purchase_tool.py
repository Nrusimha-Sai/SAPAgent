"""Purchase Tool — domain tool for Purchase Order analytics."""
from __future__ import annotations
from tools.base_tool import BaseTool
from config.settings import get_settings

class PurchaseTool(BaseTool):
    """Purchase domain tool. Handles A_PurchaseOrder and A_PurchaseOrderItem."""
    def get_domain(self) -> str:
        return "purchase"

    def get_base_url(self) -> str:
        return get_settings().sap.purchase_order_url
