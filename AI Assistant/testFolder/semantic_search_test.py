from openai import OpenAI
import os
import numpy
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url=os.getenv("EMB_BASE_URL"),
    api_key=os.getenv("EMB_API_KEY"),
)

def get_embedding(text):
    response = client.embeddings.create(
        model=os.getenv("EMBED_MODEL"),
        input=[text]
    )
    return response.data[0].embedding

def cosine_similarity(vec1, vec2):
    dot_product = numpy.dot(vec1, vec2)
    norm1 = numpy.linalg.norm(vec1)
    norm2 = numpy.linalg.norm(vec2)
    if norm1 == 0 or norm2 == 0:
        return 0
    return dot_product / (norm1 * norm2)


text1 = "Hello,  how are you"
text2 = "I am fine, thank you!"
text3 = "Ai means Artificial intelligence"

embedding1 = get_embedding(text1)
embedding2 = get_embedding(text2)
embedding3 = get_embedding(text3)

similarity = cosine_similarity(embedding1, embedding2)
print(f"{similarity:.2f}")

similarity = cosine_similarity(embedding1, embedding3)
print(f"{similarity:.2f}")

similarity = cosine_similarity(embedding2, embedding3)
print(f"{similarity:.2f}")
    

