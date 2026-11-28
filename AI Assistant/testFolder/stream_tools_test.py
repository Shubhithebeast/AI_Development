import os
from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOLS
from types import SimpleNamespace

load_dotenv()

client = OpenAI(api_key=os.getenv("API_KEY"), base_url=os.getenv("BASE_URL"))


stream = client.chat.completions.create(
    model=os.getenv('MODEL'),
    messages=[
        {"role": "user", "content": "Tell me the weatehr of current city and weather of delhi"}
    ],
    tools= TOOLS,
    stream=True,
)

calls = {}

for chunk in stream:
    if not chunk.choices:
        continue
    
    delta = chunk.choices[0].delta
    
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

calls_list = []

for key in sorted(calls):
    calls_list.append(calls[key])