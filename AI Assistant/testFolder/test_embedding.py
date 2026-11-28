from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url=os.getenv("EMB_BASE_URL"),
    api_key=os.getenv("EMB_API_KEY"),
)

response = client.embeddings.create(
    model=os.getenv("EMBED_MODEL"),
    input=["Hello, world! how are you", "I am fine, thank you!","What about you?"]
)

print(len(response.data[0].embedding))
print(len(response.data[1].embedding))