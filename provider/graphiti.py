from typing import Any
import asyncio

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from utils.graphiti_utils import init_graphiti_instance


class GraphitiProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        """Validate provider credentials by performing a functional test."""

        # --- Step 1: Pre-validate required fields ---
        missing = []
        if not credentials.get("db_uri"):
            missing.append("Database URI")
        if not credentials.get("llm_model"):
            missing.append("LLM Model Name")

        db_provider = credentials.get("db_provider", "neo4j")
        llm_type = credentials.get("llm_type", "openai")

        if db_provider == "neo4j" and not credentials.get("db_user"):
            missing.append("Database Username (required for Neo4j)")
        if db_provider == "neo4j" and not credentials.get("db_password"):
            missing.append("Database Password (required for Neo4j)")
        if llm_type == "openai" and not credentials.get("llm_api_key"):
            missing.append("LLM API Key")
        if llm_type in ("ollama", "vllm") and not credentials.get("llm_api_base"):
            missing.append("LLM API Base URL")

        if missing:
            raise ToolProviderCredentialValidationError(
                f"Missing required credentials: {', '.join(missing)}."
            )

        # Validate URI scheme
        db_uri = credentials.get("db_uri", "")
        if db_provider == "neo4j":
            valid_schemes = ("bolt://", "bolt+s://", "bolt+ssc://", "neo4j://", "neo4j+s://", "neo4j+ssc://")
            if not db_uri.startswith(valid_schemes):
                raise ToolProviderCredentialValidationError(
                    "Invalid Neo4j URI. Must start with bolt://, bolt+s://, neo4j://, or neo4j+s://. "
                    "Example: bolt://localhost:7687"
                )
        elif db_provider == "falkordb":
            if not db_uri.startswith("redis://"):
                raise ToolProviderCredentialValidationError(
                    "Invalid FalkorDB URI. Must start with redis://. "
                    "Example: redis://localhost:6379"
                )

        # --- Step 2: Functional test ---
        try:
            graphiti = init_graphiti_instance(credentials)
            asyncio.run(self._functional_test(graphiti))
        except ToolProviderCredentialValidationError:
            raise
        except ValueError as e:
            raise ToolProviderCredentialValidationError(str(e))
        except Exception as e:
            error_msg = str(e).lower()
            if "authentication" in error_msg or "unauthorized" in error_msg:
                raise ToolProviderCredentialValidationError(
                    f"Database authentication failed. Check your username and password."
                )
            elif "connection" in error_msg or "refused" in error_msg or "resolve" in error_msg:
                raise ToolProviderCredentialValidationError(
                    f"Cannot connect to database at '{db_uri}'. "
                    f"Verify the URI is correct and the database is running. Error: {e}"
                )
            elif "api_key" in error_msg or "apikey" in error_msg or "invalid api key" in error_msg:
                raise ToolProviderCredentialValidationError(
                    f"LLM API key is invalid. Please check your API key for {llm_type}."
                )
            elif "model" in error_msg and ("not found" in error_msg or "does not exist" in error_msg):
                raise ToolProviderCredentialValidationError(
                    f"Model '{credentials.get('llm_model', '')}' not found. "
                    f"Verify the model name is correct for {llm_type}."
                )
            else:
                raise ToolProviderCredentialValidationError(f"Credential validation failed: {e}")

    async def _functional_test(self, graphiti) -> None:
        """Perform end-to-end functional test."""
        try:
            await graphiti.build_indices_and_constraints()
            await graphiti.search(query="test", num_results=1)
        finally:
            await graphiti.close()
