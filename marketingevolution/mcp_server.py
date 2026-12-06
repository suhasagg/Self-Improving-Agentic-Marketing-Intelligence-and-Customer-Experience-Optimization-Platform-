"""Local, read-only MCP tools."""
import os
from mcp.server.fastmcp import FastMCP
from .store import Store
from .graph import Graph
mcp=FastMCP("MarketingEvolution")
def store():return Store(os.environ.get("ME_DB","marketing.db"))
@mcp.tool()
def experiment_history()->list[dict]:
    """List synthetic experiment lineage and status."""
    return store().history()
@mcp.tool()
def evidence(root:str,question:str)->list[dict]:
    """Retrieve bounded lexical evidence."""
    return Graph(store().history(100)).retrieve(root,question)
if __name__=="__main__":mcp.run(transport="stdio")
