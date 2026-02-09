# MCP Proxy Server

A simple MCP (Model Context Protocol) server that acts as a proxy to other MCP servers. It allows you to dynamically add and manage proxy connections to other MCP servers.

## Features

- **Add Proxy**: Register a new MCP server to proxy by providing a name and URL.
- **List Proxies**: List all registered proxy servers.
- **Persistence**: Proxy configurations are saved to `proxies.json`.
- **Startup Mounting**: Automatically mounts configured proxies when the server starts.

## Prerequisites

- Python 3.10+
- `uv` (recommended for dependency management) or `pip`

## Installation

1.  Clone the repository.
2.  Install dependencies:

    ```bash
    uv sync
    # OR
    pip install -r requirements.txt # (if you generate one)
    # OR manual install
    pip install fastmcp uvicorn
    ```

## Usage

### Running the Server

To run the MCP proxy server:

```bash
uv run server.py
# OR
python server.py
```

By default, it will run on the port fastmcp selects (usually stdio or SSE depending on invocation). For development with SSE:

```bash
uv run fastmcp dev server.py
```

### Adding a Proxy

You can add a proxy using an MCP client or the inspector.

**Tool:** `add_proxy`

- `name`: The name of the proxy (e.g., "weather-server")
- `url`: The URL of the MCP server (e.g., "http://localhost:8000/sse")

### Listing Proxies

**Tool:** `list_proxies`

- Returns a list of registered proxies.

## Testing

To run the tests with coverage:

```bash
PYTHONPATH=. uv run pytest --cov=server tests/
```

## dummy_server.py

A dummy server is included for testing purposes. You can run it to have a target for the proxy:

```bash
uv run dummy_server.py
```

It runs on port 8100 by default. You can then add it to the proxy server:

- Name: `dummy`
- URL: `http://localhost:8100/sse` (Adjust path based on FastMCP defaults if needed)
