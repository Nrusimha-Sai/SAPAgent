"""Tool Registry — maps domain names to tool instances."""
from __future__ import annotations
from tools.base_tool import BaseTool
from tools.sales_tool import SalesTool
from tools.purchase_tool import PurchaseTool
from sap.client import SAPClient
from config.logging import get_logger
logger = get_logger(__name__)

class ToolRegistry:
    """Registry of domain tools. Routes execution to the correct tool."""
    def __init__(self, sap_client: SAPClient) -> None:
        self._tools: dict[str, BaseTool] = {
            "sales_tool": SalesTool(sap_client),
            "purchase_tool": PurchaseTool(sap_client),
        }
    def get_tool(self, tool_name: str) -> BaseTool | None:
        return self._tools.get(tool_name)
    def list_tools(self) -> list[str]:
        return list(self._tools.keys())
