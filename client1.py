import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_openai import ChatOpenAI
from langchain_core.messages import ToolMessage


SERVER = {
    "math":{
        "transport":"stdio",
        "command":"C:\\Users\\Lenovo\\AppData\\Local\\Programs\\Python\\Python313\\Scripts\\uv.exe",
        "args":[
            "run",
            "fastmcp",
            "run",
            "C:\\Users\\Lenovo\\Documents\\Test-Local-MCP\\main.py"
        ]
    },
    "random":{
        "transport":"streamable_http",
        "url":"https://ultimate-maroon-cow.fastmcp.app/mcp"
    }
}

async def main():
    print("Client 1 main function executed.")

    client = MultiServerMCPClient(SERVER)

    tools = await client.get_tools()

    named_tools = {}

    for tool in tools:
        named_tools[tool.name] = tool

    print("Available tools:", named_tools.keys())

    llm = ChatOpenAI(model='gpt-4o')
    llm_with_tools = llm.bind_tools(tools)

    prompt = "provide me the multiplication of 1234 and 5678, and add 4000 to the multiplication result."
    # prompt ="What is the capital of France?"
    resp = await llm_with_tools.ainvoke(prompt)
    print("Response:", resp)

    if hasattr(resp, 'tool_calls') and resp.tool_calls:
        tool_messages = []
        for tool_call in resp.tool_calls:
            # print(tool_call)
            tool_id = tool_call["id"]
            tool_name = tool_call["name"]
            args = tool_call["args"]
            tool = named_tools.get(tool_name)
            if tool:
               tool_response = await tool.ainvoke(input=args)
               tool_message = ToolMessage(content=tool_response, tool_call_id=tool_id)
               tool_messages.append(tool_message)
               print(f"Tool '{tool_name}' response:", tool_message)
            else:
                print(f"Tool '{tool_name}' not found.")
        
        final_resp = await llm_with_tools.ainvoke([prompt, resp, *tool_messages])
        print(f"Final LLM Response after tool calls:{final_resp.content}")
        
    else:
        print(f"LLM Response:{resp.content}")
        return 

if __name__=="__main__":
    asyncio.run(main())