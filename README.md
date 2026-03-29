# Graphiti Knowledge Graph Plugin for Dify

**Version:** 0.0.1 | **Type:** Tool | **Author:** samdv

## Overview

The Graphiti Knowledge Graph plugin integrates [Graphiti](https://github.com/getzep/graphiti) — a temporal knowledge graph engine by Zep — into Dify workflows. It automatically extracts entities and relationships from text using an LLM, stores them in Neo4j or FalkorDB graph databases, and provides hybrid search (semantic + keyword + graph traversal) for RAG context retrieval.

## Available Tools

### ✅ Fully Implemented (v0.5.0 compatible)

| Tool | Description |
|------|-------------|
| **Graphiti Ingest** | Extract entities and relationships from text and store in the graph |
| **Graphiti Search** | Search the knowledge graph and return facts as LLM context |

### ⚠️ Requires graphiti-core > 0.5.0

The following 7 tools are defined but require a newer version of `graphiti-core`:

| Tool | Description |
|------|-------------|
| **Search Nodes** | Find specific entity nodes (people, organizations, etc.) |
| **Delete Entity Edge** | Remove a specific relationship from the graph |
| **Delete Episode** | Remove a specific episode by UUID |
| **Get Entity Edge** | Retrieve a specific edge by UUID |
| **Get Episodes** | List episodes with optional group filtering |
| **Clear Graph** | Remove all data from specified group IDs |
| **Get Status** | Check server and database connection health |

## Configuration

### Database Options

**Neo4j** (Production recommended):
- URI: `bolt://localhost:7687` or `neo4j+s://xxx.databases.neo4j.io`
- Requires username and password
- Best for production deployments

**FalkorDB** (Redis-based, lightweight):
- URI: `redis://localhost:6379`
- Optional password
- Bundled with Graphiti MCP server
- Good for development/testing

### LLM Options

| Provider | API Key Required | API Base URL Required |
|----------|------------------|----------------------|
| OpenAI | Yes | No |
| Ollama | No | Yes (`http://localhost:11434/v1`) |
| vLLM | No | Yes (your vLLM endpoint) |

## Installation

### Prerequisites

- Dify instance (self-hosted or cloud)
- Graph database (Neo4j or FalkorDB)
- LLM API access

### From Source (Debug Mode)

```bash
# Create virtual environment
uv venv .venv --python 3.12
source .venv/bin/activate

# Install dependencies
uv pip install -r requirements.txt

# Configure debug connection
cp .env.example .env
# Edit .env with your Dify debug credentials

# Run the plugin
python -m main
```

The plugin will appear in Dify's **Plugins > Debugging** section.

### From Package

```bash
# Build package
dify plugin package ./

# Upload the .difypkg file in Dify Studio > Plugins > Install from File
```

## Example Workflow

```
[Document Chunk] → [Graphiti Ingest] → Neo4j/FalkorDB
                                            ↓
[User Query] → [Graphiti Search] → [LLM with Graph Context] → Answer
```

## Upgrading to Full MCP Support

To enable all 9 tools, upgrade to a newer `graphiti-core`:

```bash
# Check for latest version
pip install --upgrade graphiti-core

# Update requirements.txt
graphiti-core>=0.6.0  # or latest version
```

Then update the tool implementations to call the actual Graphiti MCP methods.

## Dependencies

- `dify_plugin` >= 0.4.0, < 0.7.0
- `graphiti-core` == 0.5.0
- `openai`

## License

Apache License 2.0
