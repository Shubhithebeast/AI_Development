import os
import json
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
VECTOR_STORE_FILE = os.getenv("VECTOR_STORE_FILE")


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
    return documents


# Add embeddings to chunks
def add_embeddings(chunks):
    for chunk in chunks:
        vector = get_embedding(chunk["text"])
        chunk["vector"] = vector
        
    return chunks


## search method to search top-k chunks for a user_query
def search(query, chunks, top_k=3):
    query_vector = get_embedding(query)
    
    results = []
    for chunk in chunks:
        score = cosine_similarity(query_vector, chunk["vector"])
        results.append(
            {
                "score":float(score),
                "source": chunk["source"],
                "chunk_id": chunk["chunk_id"],
                "text": chunk["text"],
                "size": len(chunk["text"])
            }
        )
        
    results.sort(reverse=True, key=lambda x: x["score"])
    return results[:top_k]


# testing method
def test(user_query, chunks, top_k=3):
    
    print(f"\nUser Query: {user_query}")
    
    results = search(user_query, chunks, top_k=top_k)
    
    for res in results:
        print(f"Score: {res['score']:.2f} -  Source: {res['source']} - Size: {res['size']} - Text: {res['text']}...")
   

# create multiple chunks from a document   
def chunk_document(document):
    chunks = []
    chunk_id = 0
    
    for part in document["text"].split("\n\n"):
        part = part.strip()
        
        if part:
            chunks.append({
                "source": document["source"],
                "chunk_id": chunk_id,
                "text": part
            })
            chunk_id += 1
    
    return chunks

def create_chunks():
    documents = load_documents()
    chunks = []
    
    for doc in documents:
        chunks.extend(chunk_document(doc))
        
    return chunks


def save_vector_store(chunks):
    with open(VECTOR_STORE_FILE, "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False, indent=4)
        
def load_vector_store():
    with open(VECTOR_STORE_FILE, "r", encoding="utf-8") as f:
        chunks = json.load(f)
    return chunks


chunks = []

if os.path.exists(VECTOR_STORE_FILE):
    chunks = load_vector_store()
    print(f"Loaded {len(chunks)} chunks from vector store file {VECTOR_STORE_FILE}")
else:
    chunks = create_chunks();        
    chunks = add_embeddings(chunks)
    save_vector_store(chunks)
    print(f"Created and saved {len(chunks)} chunks to vector store file {VECTOR_STORE_FILE}")
    
    


print(f"We have embedded vectors for {len(chunks)} chunks from our documents")

user_query = "How many days leaves I can get in maternity?"
test(user_query, chunks, 3)