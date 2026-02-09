from fastmcp import FastMCP

# Initialize a dummy server
mcp = FastMCP("Dummy Server")


@mcp.tool()
def echo(message: str) -> str:
    """Echoes the message back."""
    return f"Echo: {message}"


if __name__ == "__main__":
    mcp.run(port=8100)
