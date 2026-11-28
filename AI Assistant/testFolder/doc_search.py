import os
import numpy
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url=os.getenv("EMB_BASE_URL"),
    api_key=os.getenv("EMB_API_KEY"),
)

EMBED_MODEL = os.getenv("EMBED_MODEL")
KB_FOLDER = os.getenv("KB_FOLDER")


#get embeddings of the text
def get_embedding(text, model=EMBED_MODEL):
    response = client.embeddings.create(
        model=model,
        input=text
    )
    return response.data[0].embedding

# get cosine similarity between two vectors
def cosine_similarity(vec1, vec2):
    dot_product = numpy.dot(vec1, vec2)
    norm1 = numpy.linalg.norm(vec1)
    norm2 = numpy.linalg.norm(vec2)
    if norm1 == 0 or norm2 == 0:
        return 0
    return dot_product / (norm1 * norm2)


# load documents
def load_documents(folder=KB_FOLDER):
    documents = []
    
    for filename in os.listdir(folder):
        if not filename.endswith(".txt"):
            continue
        
        path = os.path.join(folder, filename) # full path to the file
        with open(path, "r", encoding="utf-8") as f:
            documents.append(
                {
                    "source": filename,
                    "text":f.read()
                }
            )
            print(f"Document successfully loaded: {filename}")
    return documents


# Add embeddings to documents
def add_embeddings(documents):
    for doc in documents:
        vector = get_embedding(doc["text"])
        doc["vector"] = vector
        
    print(f"Embeddings added for {len(documents)} documents")
    return documents


## search method to search top-k docs for a user_query
def search(query, documents, top_k=3):
    query_vector = get_embedding(query)
    
    results = []
    for doc in documents:
        score = cosine_similarity(query_vector, doc["vector"])
        results.append(
            {
                "score":float(score),
                "source": doc["source"],
                "text": doc["text"],
                "size": len(doc["text"])
            }
        )
        
    results.sort(reverse=True, key=lambda x: x["score"])
    return results[:top_k]


# testing method
def test(user_query, documents, top_k=3):
    
    print(f"\nUser Query: {user_query}")
    
    results = search(user_query, documents, top_k=top_k)
    
    for res in results:
        print(f"Score: {res['score']:.2f} -  Source: {res['source']} - Size: {res['size']} - Text: {res['text'][:50]}...")
        
        
        
documents = load_documents()
documents = add_embeddings(documents)


user_query = "How many days of paid leaves I can get?"
test(user_query, documents)