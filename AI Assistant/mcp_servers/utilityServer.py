from datetime import datetime
from fastmcp import FastMCP

mcp = FastMCP("Utility Server")

@mcp.tool()
def get_current_time():
    """"Returns the current date and time in the format YYYY-MM-DD HH:MM:S"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

@mcp.tool()
def get_city():
    """Returns the current city"""
    return "Bangalore"


mcp.run(show_banner=False)