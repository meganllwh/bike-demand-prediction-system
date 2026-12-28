import os
from pathlib import Path
import chromadb
from chromadb.utils import embedding_functions
from dotenv import load_dotenv
from google import genai
from google.genai import types
from rag.document_processing import chunks

# Load .env from the main project folder
load_dotenv(Path(__file__).resolve().parents[1] / ".env")

# Connect to Gemini
client_llm = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

# Create persistent ChromaDB database
client = chromadb.PersistentClient(
    path=str(Path(__file__).resolve().parents[1] / "chroma_db")
)

# Load embedding model
embedding_function = (
    embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )
)

# Create collection
collection = client.get_or_create_collection(
    name="bike_sharing_documents",
    embedding_function=embedding_function,
    metadata={"hnsw:space": "cosine"}
)

# Prepare data
ids = []
texts = []
metadatas = []

for i, chunk in enumerate(chunks):
    ids.append(str(i))
    texts.append(chunk["text"])

    metadatas.append({
        "source": chunk["source"],
        "page": chunk["page"]
    })

# Store documents
if texts:
    collection.upsert(
        ids=ids,
        documents=texts,
        metadatas=metadatas
    )

print("Total stored chunks:", collection.count())


def retrieve_documents(question, top_k=4):
    results = collection.query(
        query_texts=[question],
        n_results=top_k
    )
    retrieved_documents = []

    for i in range(len(results["documents"][0])):
        retrieved_documents.append({
            "text": results["documents"][0][i],
            "source": results["metadatas"][0][i]["source"],
            "page": results["metadatas"][0][i]["page"],
            "distance": results["distances"][0][i]
        })
    return retrieved_documents


def answer_question(question):
    # Retrieve relevant document chunks
    documents = retrieve_documents(question, top_k=4)
    if not documents:
        return {
            "answer": "No relevant information was found in the documents.",
            "sources": []
        }
    # Combine retrieved document information
    context = ""
    for doc in documents:
        context += (
            f"\nSource: {doc['source']}\n"
            f"Page: {doc['page']}\n"
            f"Content: {doc['text']}\n"
        )
    # Prepare prompt for Gemini
    prompt = f"""
You are a helpful bike-sharing planning assistant.

Answer the user's question using ONLY the
information provided in the retrieved documents.

Instructions:
1. Keep the answer concise, around 100-150 words.
2. Include only the 4-6 most important points.
3. Use simple and clear language.
4. Avoid unnecessary explanations and repetition.
5. Do not include overly detailed sub-points.
6. If the documents do not contain sufficient information, clearly state that.
7. Mention the relevant source document and page number.
8. Do not invent facts or numerical recommendations.

User question:
{question}

Retrieved document information:
{context}

Provide a clear and concise answer.
Mention the relevant document sources and page numbers.
"""

    # Generate answer using Gemini
    response = client_llm.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )
    # Collect source information
    sources = []

    for doc in documents:
        source_info = {
            "source": doc["source"],
            "page": doc["page"]
        }
        if source_info not in sources:
            sources.append(source_info)
    return {
        "answer": response.text,
        "sources": sources
    }