from collections.abc import Generator
from datetime import datetime, timezone
from typing import Any
import asyncio

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from utils.graphiti_utils import init_graphiti_instance


class GraphitiIngestTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        text = tool_parameters.get("text", "")
        if not text or not text.strip():
            yield self.create_text_message(
                "Error: text parameter is required and cannot be empty."
            )
            return

        episode_name = tool_parameters.get("episode_name", "dify_ingest")
        source_description = tool_parameters.get("source_description", "dify_pipeline")
        group_id = tool_parameters.get("group_id", "")

        try:
            result = asyncio.run(
                self._run_ingest(text, episode_name, source_description, group_id)
            )
            yield self.create_json_message(result)
        except Exception as e:
            yield self.create_text_message(f"Ingest Error: {str(e)}")

    async def _run_ingest(
        self, text: str, episode_name: str, source_description: str, group_id: str
    ) -> dict:
        graphiti = init_graphiti_instance(self.runtime.credentials)
        try:
            await graphiti.build_indices_and_constraints()
            episode_result = await graphiti.add_episode(
                name=episode_name,
                episode_body=text,
                source_description=source_description,
                reference_time=datetime.now(timezone.utc),
                group_id=group_id,
            )
            nodes_count = len(episode_result.nodes) if hasattr(episode_result, "nodes") else 0
            edges_count = len(episode_result.edges) if hasattr(episode_result, "edges") else 0
            return {
                "status": "success",
                "text_length": len(text),
                "nodes_extracted": nodes_count,
                "edges_extracted": edges_count,
            }
        finally:
            await graphiti.close()
