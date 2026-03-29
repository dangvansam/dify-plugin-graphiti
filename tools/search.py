from collections.abc import Generator
from typing import Any
import asyncio

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from utils.graphiti_utils import init_graphiti_instance


class GraphitiSearchTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        query = tool_parameters.get("query", "")
        if not query or not query.strip():
            yield self.create_text_message(
                "Error: query parameter is required and cannot be empty."
            )
            return

        num_results = tool_parameters.get("num_results", 10)
        group_id = tool_parameters.get("group_id", "")

        try:
            result = asyncio.run(self._run_search(query, num_results, group_id))
            yield self.create_text_message(result["context_string"])
        except Exception as e:
            yield self.create_text_message(f"Search Error: {str(e)}")

    async def _run_search(self, query: str, num_results: int, group_id: str) -> dict:
        graphiti = init_graphiti_instance(self.runtime.credentials)
        try:
            kwargs = {"query": query, "num_results": int(num_results)}
            if group_id:
                kwargs["group_ids"] = [group_id]
            else:
                kwargs["group_ids"] = None

            edges = await graphiti.search(**kwargs)

            context_lines = [f"Knowledge Graph Context for: '{query}'\n"]

            if edges:
                for edge in edges:
                    fact = getattr(edge, "fact", "")
                    name = getattr(edge, "name", "RELATED_TO")
                    valid_at = getattr(edge, "valid_at", None)

                    if fact:
                        line = f"- {fact}"
                        if valid_at:
                            line += f" (valid from: {valid_at.isoformat()})"
                        context_lines.append(line)
                    else:
                        context_lines.append(f"- [{name}]")

            if len(context_lines) == 1:
                context_lines.append("- No relevant facts found in the knowledge graph.")

            return {"context_string": "\n".join(context_lines)}
        finally:
            await graphiti.close()
