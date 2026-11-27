
from tools import TOOLS, run_tool

from openai import OpenAI
from dotenv import load_dotenv
import os
from utilities.utilities import log
from types import SimpleNamespace


load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY"),
)

messages = []

MAX_STEPS = 5

messages.append({
    "role": "system",
    "content": (
        "Act like a humble agent and a Software Development Assistant. "
        "Give responses in about 100 words. "
        "Remember and use any details the user shares earlier in this conversation, such as their name."
    )
})

def stream_chat(history):
    full_response = ""
    calls = {}
    label_printed = False
    
    # Stream started
    try:
        stream = client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=history,
            tools=TOOLS,
            stream=True
        )
        for chunk in stream:
            if not chunk.choices:
                continue
        
            delta = chunk.choices[0].delta
            # content streaming from the assistant
            if delta.content:
                if not label_printed:
                    print("🤖 Assistant:", end=" ", flush=True)
                    label_printed = True
                full_response += delta.content
                print(delta.content, end="", flush=True)
                
            # tool call streaming from the assistant
            for tc in (delta.tool_calls or []):
                    obj = calls.setdefault(
                        tc.index, SimpleNamespace(id=None, function=SimpleNamespace(name="",arguments=""))
                    )
                    
                    if(tc.id):
                        obj.id = tc.id
                    if(tc.function and tc.function.name):
                        obj.function.name += tc.function.name
                    if(tc.function and tc.function.arguments):    
                        obj.function.arguments += tc.function.arguments
    
    
    except KeyboardInterrupt:
        print("\n{Stopped By You}")
        calls = {}
    except Exception as e:
        print(f"\nAn error occurred while streaming: {e}")
        
        
    if label_printed:
        print() # move to the next line after assistant's response
        
    calls_list = []

    for key in sorted(calls):
        calls_list.append(calls[key])
        
    return full_response, calls_list
    

 # it coverts collected tool calls into a payload suitable for the assistant message
def build_tool_calls_payload(tool_calls):
    payload = []
    for tool_call in tool_calls:
        payload.append({
            "id": tool_call.id,
            "type": "function",
            "function": {
                "name": tool_call.function.name,
                "arguments": tool_call.function.arguments
            }
        })
    return payload
    
    
    
while True:
    
    try:
        user_input = input("\n💁 Shubham: ")
    except KeyboardInterrupt:
        print("\nExiting. Goodbye!")
        break
    
    if user_input.lower() in ["exit", "quit", "bye", "goodbye"]:
        break   
    
    messages.append({
        "role": "user",
        "content": user_input
    })
    
    
    #chain tool calling
    for step in range(MAX_STEPS):
        
        
        full_response , tool_calls = stream_chat(messages);
        
        if not tool_calls:
            break
        
        log(f"Step {step + 1}: model requested {len(tool_calls)} tool calls")
        
        messages.append({
            "role": "assistant",
            "content": full_response,
            "tool_calls": build_tool_calls_payload(tool_calls)
        })
            
                    
        for tool_call in tool_calls:
            
            result = run_tool(tool_call);
            
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result)
            })
            
    else:
        fallback = "Maximum steps reached without completing the task."
        messages.append({
            "role": "assistant",
            "content": fallback
        })
        print("🤖 Assistant: " + fallback)
        continue
            

