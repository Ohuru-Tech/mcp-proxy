import json
import os
from fastmcp import FastMCP
from fastmcp.server.proxy import ProxyClient as _ProxyClient
from fastmcp.server.proxy import FastMCPProxy

# Configuration file path
# Configuration file path
# Resolve relative to the script location to ensure it works regardless of CWD via 'uv run'
CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "proxies.json")


def load_proxies():
    if not os.path.exists(CONFIG_FILE):
        return []
    try:
        with open(CONFIG_FILE, "r") as f:
            data = json.load(f)
            return data.get("proxies", [])
    except Exception as e:
        print(f"Error loading config: {e}")
        return []


def save_proxy(name, url):
    proxies = load_proxies()
    # Check if exists
    for p in proxies:
        if p["name"] == name:
            p["url"] = url
            break
    else:
        proxies.append({"name": name, "url": url})

    with open(CONFIG_FILE, "w") as f:
        json.dump({"proxies": proxies}, f, indent=4)


# Initialize FastMCP server
mcp = FastMCP("MCP Proxy")


@mcp.tool()
async def add_proxy(name: str, url: str) -> str:
    """
    Register a new MCP server to proxy.
    """
    try:
        save_proxy(name, url)

        def client_factory():
            return _ProxyClient(url)

        proxy_server = FastMCPProxy(client_factory=client_factory, name=name)
        mcp.mount(proxy_server)

        return f"Added and mounted {name}"
    except Exception as e:
        return f"Error adding proxy: {str(e)}"


@mcp.tool()
def list_proxies() -> str:
    """List all registered proxy servers."""
    proxies = load_proxies()
    if not proxies:
        return "No proxies registered."
    return "\n".join([f"{p['name']}: {p['url']}" for p in proxies])


def mount_existing_proxies():
    """Mount proxies defined in the config file on startup."""
    proxies = load_proxies()
    for p in proxies:
        try:

            def make_factory(u):
                return lambda: _ProxyClient(u)

            ps = FastMCPProxy(client_factory=make_factory(p["url"]), name=p["name"])
            mcp.mount(ps)
            print(f"Mounted proxy: {p['name']}")
        except Exception as e:
            print(f"Startup mount error for {p['name']}: {e}")


# Mount existing proxies on startup
mount_existing_proxies()

if __name__ == "__main__":
    mcp.run()
