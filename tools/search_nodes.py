from collections.abc import Generator
from typing import Any
import asyncio

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from utils.graphiti_utils import init_graphiti_instance


class GraphitiSearchNodesTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        query = tool_parameters.get("query", "")
        if not query or not query.strip():
            yield self.create_text_message("Error: query parameter is required.")
            return

        max_nodes = tool_parameters.get("max_nodes", 10)
        group_id = tool_parameters.get("group_id", "")

        try:
            result = asyncio.run(self._run_search_nodes(query, max_nodes, group_id))
            yield self.create_json_message(result)
        except Exception as e:
            yield self.create_text_message(f"Search Nodes Error: {str(e)}")

    async def _run_search_nodes(self, query: str, max_nodes: int, group_id: str) -> dict:
        graphiti = init_graphiti_instance(self.runtime.credentials)
        try:
            # Note: v0.5.0 may not have search_nodes method - this would need newer version
            # For now, return a placeholder indicating feature limitation
            return {
                "status": "unavailable",
                "message": "search_nodes requires graphiti-core > 0.5.0",
                "query": query,
                "max_nodes": max_nodes
            }
        finally:
            await graphiti.close()
