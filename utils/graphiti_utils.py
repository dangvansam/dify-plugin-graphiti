from graphiti_core import Graphiti
from graphiti_core.llm_client.openai_generic_client import OpenAIGenericClient
from graphiti_core.llm_client.openai_client import OpenAIClient
from graphiti_core.embedder.openai import OpenAIEmbedder, OpenAIEmbedderConfig
from graphiti_core.cross_encoder.openai_reranker_client import OpenAIRerankerClient
from graphiti_core.llm_client.config import LLMConfig


def init_graphiti_instance(credentials: dict) -> Graphiti:
    """Initialize a Graphiti instance from Dify provider credentials.

    graphiti-core connects to Neo4j or FalkorDB.
    LLM supports OpenAI and OpenAI-compatible APIs (Ollama, vLLM).
    """

    # --- 1. Database Configuration ---
    db_provider = credentials.get("db_provider", "neo4j")
    db_uri = credentials.get("db_uri", "")
    db_user = credentials.get("db_user", "")
    db_password = credentials.get("db_password", "")

    if not db_uri:
        raise ValueError("Database URI is required (e.g., bolt://localhost:7687 or redis://localhost:6379).")


    # --- 2. LLM Client, Embedder, Cross-Encoder ---
    llm_type = credentials.get("llm_type", "openai")
    api_key = credentials.get("llm_api_key", "")
    model_name = credentials.get("llm_model", "gpt-4o-mini")
    api_base = credentials.get("llm_api_base", "")

    if llm_type == "openai":
        if not api_key:
            raise ValueError("OpenAI API key is required.")
        llm_config = LLMConfig(api_key=api_key, model=model_name)
        llm_client = OpenAIClient(config=llm_config)
        embedder = OpenAIEmbedder(config=OpenAIEmbedderConfig(api_key=api_key))
        cross_encoder = OpenAIRerankerClient(config=llm_config)

    elif llm_type in ("ollama", "vllm"):
        if not api_base:
            raise ValueError(
                f"API Base URL is required for {llm_type}. "
                "Example: http://localhost:11434/v1 for Ollama."
            )
        llm_config = LLMConfig(
            api_key=api_key or "dummy",
            model=model_name,
            base_url=api_base,
        )
        llm_client = OpenAIGenericClient(config=llm_config)
        embedder = OpenAIEmbedder(
            config=OpenAIEmbedderConfig(
                api_key=api_key or "dummy",
                embedding_model="nomic-embed-text",
                base_url=api_base,
            )
        )
        cross_encoder = OpenAIRerankerClient(config=llm_config)
    else:
        raise ValueError(f"Unsupported LLM type: {llm_type}")

    if db_provider == "falkordb":
        # Ensure graphiti_core supports falkordb driver directly if used differently,
        # but the standard Graphiti constructor accepts graph_driver if supported
        # We will attempt to use graph_driver for FalkorDB
        try:
            from graphiti_core.driver.falkordb_driver import FalkorDriver
            from urllib.parse import urlparse
            parsed = urlparse(db_uri)
            falkor_driver = FalkorDriver(
                host=parsed.hostname or "localhost",
                port=parsed.port or 6379,
                password=db_password if db_password else "",
                database="default_db",
            )
            return Graphiti(
                graph_driver=falkor_driver,
                llm_client=llm_client,
                embedder=embedder,
                cross_encoder=cross_encoder,
            )
        except ImportError:
            raise ValueError("FalkorDB driver not found. Please ensure graphiti-core is updated with FalkorDB support.")
    else:
        # Default Neo4j
        return Graphiti(
            uri=db_uri,
            user=db_user,
            password=db_password,
            llm_client=llm_client,
            embedder=embedder,
            cross_encoder=cross_encoder,
        )
