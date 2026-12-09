import requests

from fastmcp import FastMCP

mcp = FastMCP("Weather Server")

@mcp.tool()
def get_weather(city):
    url = f"http://wttr.in/{city}?format=3"
    response = requests.get(url,timeout=5)
    response.raise_for_status() # Raise an exception if the request was unsuccessful
    return response.text


mcp.run(show_banner=False)