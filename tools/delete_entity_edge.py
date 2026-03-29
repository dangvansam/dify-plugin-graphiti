from collections.abc import Generator
from typing import Any
import asyncio
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from utils.graphiti_utils import init_graphiti_instance

class GraphitiDeleteEntityEdgeTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        uuid = tool_parameters.get("uuid", "")
        if not uuid:
            yield self.create_text_message("Error: uuid required.")
            return
        yield self.create_text_message(f"Feature requires graphiti-core > 0.5.0. UUID: {uuid}")
