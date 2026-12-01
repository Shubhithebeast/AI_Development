import os
import json
import numpy
import chromadb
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
# def cosine_similarity(vec1, vec2):
#     dot_product = numpy.dot(vec1, vec2)
#     norm1 = numpy.linalg.norm(vec1)
#     norm2 = numpy.linalg.norm(vec2)
#     if norm1 == 0 or norm2 == 0:
#         return 0
#     return dot_product / (norm1 * norm2)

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
# def add_embeddings(chunks):
#     for chunk in chunks:
#         vector = get_embedding(chunk["text"])
#         chunk["vector"] = vector
#         
#     return chunks
  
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

# def save_vector_store(chunks):
#     with open(VECTOR_STORE_FILE, "w", encoding="utf-8") as f:
#         json.dump(chunks, f, ensure_ascii=False, indent=4)
#         
# def load_vector_store():
#     with open(VECTOR_STORE_FILE, "r", encoding="utf-8") as f:
#         chunks = json.load(f)
#     return chunks

# def load_chunks():
#     if os.path.exists(VECTOR_STORE_FILE):
#         chunks = load_vector_store()
#         print(f"Loaded {len(chunks)} chunks from vector store file {VECTOR_STORE_FILE}")
#     else:
#         chunks = create_chunks();        
#         chunks = add_embeddings(chunks)
#         save_vector_store(chunks)
#         print(f"Created and saved {len(chunks)} chunks to {VECTOR_STORE_FILE}")
#     return chunks

# chunks = load_chunks()

chunks = create_chunks()

ids = [f"{chunk['source']}#{chunk['chunk_id']}" for chunk in chunks]
documents = [chunk["text"] for chunk in chunks]
metadatas = [{"source": chunk["source"], "chunk_id": chunk["chunk_id"]} for chunk in chunks]

embeddings = []
for doc in documents:
    embeddings.append(get_embedding(doc))

chroma = chromadb.PersistentClient(path="./chromadbStorage")

zorvex_collection = chroma.get_or_create_collection( 
    name = "zorvex_technology",
    configuration={
        "hnsw": {
            "space": "cosine"
        }
    }
)

zorvex_collection.upsert(
    ids = ids,
    documents = documents,
    embeddings = embeddings,
    metadatas = metadatas
)

## search method to search top-k chunks for a user_query
# def search(query, top_k=3):
#     query_vector = get_embedding(query)
#     
#     results = []
#     for chunk in chunks:
#         score = cosine_similarity(query_vector, chunk["vector"])
#         results.append(
#             {
#                 "score":float(score),
#                 "source": chunk["source"],
#                 "chunk_id": chunk["chunk_id"],
#                 "text": chunk["text"],
#                 "size": len(chunk["text"])
#             }
#         )
#         
#     results.sort(reverse=True, key=lambda x: x["score"])
#     return results[:top_k]

def search(query, top_k=3):
    query_embedding = get_embedding(query)

    result = zorvex_collection.query(
        query_embeddings = [query_embedding],
        n_results=top_k
    )

    
    results = []
    for text, meta, distance in zip(result["documents"][0], result["metadatas"][0], result["distances"][0]):
        results.append(
            {
                "score": 1 - distance,
                "source": meta["source"],
                "chunk_id": meta["chunk_id"],
                "text": text,
                "size": len(text)
            }
        )
    return results
