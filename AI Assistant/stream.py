import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("API_KEY"), base_url=os.getenv("BASE_URL"))


stream = client.chat.completions.create(
    model=os.getenv('MODEL'),
    messages=[
        {"role": "user", "content": "Explain quantum computing in simple terms in 100 words."}
    ],
    stream=True,
)

fullresponse = ""

for chunk in stream:
    if not chunk.choices:
        continue
    piece = chunk.choices[0].delta.content
    if piece:
        print(piece, end='', flush=True)
        fullresponse += piece

# print("\n\nFull Response:\n", fullresponse)