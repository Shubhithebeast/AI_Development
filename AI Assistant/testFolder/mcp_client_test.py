import asyncio
from pathlib import Path

from fastmcp import Client

SERVER_FILE = Path(__file__).resolve().parent.parent / "mcp_servers" / "utilityServer.py"


def result_to_text(result):
    parts= []
    
    for item in result.content:
        if item.type == "text":
            parts.append(item.text)
            
    return "\n".join(parts).strip()

async def main():
    async with Client(SERVER_FILE) as client:
        tools = await client.list_tools()
        print(f"{SERVER_FILE} has {len(tools)} tools \n")
        
        
        for tool in tools:
            print("Tool         :", tool.name)
            print("Description  :", tool.description)
            print("Inputs       :", tool.input_schema)
            
            result =  await client.call_tool(tool.name, {})
            print("Result       :", result_to_text(result))
            print()
        

asyncio.run(main())