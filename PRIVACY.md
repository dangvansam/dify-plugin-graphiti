## Privacy Policy

### Data Access
This plugin accesses only the data you explicitly provide through tool parameters (text for ingestion, queries for search) and the credentials you configure (database connection details, LLM API keys).

### Data Processing
- Text submitted to tools is processed by the configured LLM provider to extract entities and relationships, which are stored in your configured graph database.
- Queries are sent to the configured graph database for retrieval.
- LLM API keys and database credentials are used solely for authentication and are never logged or transmitted to third parties.

### Data Storage
- All knowledge graph data is stored in your own graph database instance (Neo4j or FalkorDB).
- This plugin does not store any data externally.
- Credentials are managed by the Dify platform and encrypted at rest.

### Third-Party Services
- Depending on your LLM provider configuration, text data may be sent to OpenAI or your local Ollama/vLLM instance for processing.
- No data is shared with the plugin author or any other third party.
