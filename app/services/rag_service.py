import uuid
from pathlib import Path
from typing import Any

import chromadb

from app.services.ollama_service import (
    generate_embedding,
    generate_response
)


# ==========================================
# RAG CONFIGURATION
# ==========================================

CHROMA_PATH = Path("./chroma_db")

COLLECTION_NAME = "marsai_medical_knowledge"

CHUNK_SIZE = 1000

CHUNK_OVERLAP = 150


# ==========================================
# CHROMADB INITIALIZATION
# ==========================================

client = chromadb.PersistentClient(
    path=str(CHROMA_PATH)
)

collection = client.get_or_create_collection(
    name=COLLECTION_NAME,
    metadata={"hnsw:space": "cosine"}
)


# ==========================================
# TEXT CHUNKING
# ==========================================

def split_text(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP
) -> list[str]:

    text = text.strip()

    if not text:
        return []

    if overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size")

    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - overlap

    return chunks


# ==========================================
# DOCUMENT INGESTION
# ==========================================

async def ingest_document(
    document_name: str,
    document_text: str
) -> dict[str, Any]:

    chunks = split_text(document_text)

    if not chunks:
        raise ValueError("Document contains no usable text")

    document_id = str(uuid.uuid4())

    embeddings = []

    for chunk in chunks:

        embedding = await generate_embedding(chunk)

        embeddings.append(embedding)

    ids = [
        f"{document_id}_{index}"
        for index in range(len(chunks))
    ]

    metadatas = [
        {
            "document_id": document_id,
            "document_name": document_name,
            "chunk_index": index
        }
        for index in range(len(chunks))
    ]

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return {
        "status": "success",
        "document_id": document_id,
        "document_name": document_name,
        "total_chunks": len(chunks),
        "message": "Medical knowledge document indexed successfully"
    }


# ==========================================
# SEMANTIC SEARCH
# ==========================================

async def search_knowledge(
    query: str,
    top_k: int = 3
) -> list[dict[str, Any]]:

    if collection.count() == 0:
        return []

    query_embedding = await generate_embedding(query)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count()),
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    retrieved = []

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    for document, metadata, distance in zip(
        documents,
        metadatas,
        distances
    ):

        retrieved.append({
            "content": document,
            "document_name": metadata.get("document_name"),
            "document_id": metadata.get("document_id"),
            "chunk_index": metadata.get("chunk_index"),
            "distance": distance
        })

    return retrieved


# ==========================================
# RAG ANSWER GENERATION
# ==========================================

async def generate_rag_answer(
    question: str,
    top_k: int = 3
) -> dict[str, Any]:

    retrieved_documents = await search_knowledge(
        query=question,
        top_k=top_k
    )

    if not retrieved_documents:

        return {
            "answer": (
                "No relevant medical knowledge documents "
                "were found. Please index documents first."
            ),
            "model": "none",
            "sources": [],
            "documents_retrieved": 0
        }

    context_parts = []

    for index, document in enumerate(
        retrieved_documents,
        start=1
    ):

        context_parts.append(
            f"""
            SOURCE {index}
            Document: {document['document_name']}
            Content:
            {document['content']}
            """
        )

    context = "\n".join(context_parts)

    prompt = f"""
You are MarsAI HealthOS Medical Knowledge Assistant.

Answer the question using ONLY the supplied reference documents.

REFERENCE DOCUMENTS:

{context}

USER QUESTION:

{question}

INSTRUCTIONS:

1. Use only information from the supplied documents.
2. Do not invent medical facts.
3. Do not invent diagnoses or prescriptions.
4. If the documents do not contain the answer, say so.
5. Explain the information in simple professional language.
6. Mention the source document names used.
7. This is educational knowledge retrieval, not clinical advice.
8. Recommend qualified clinician review for patient-care decisions.

Provide a structured answer.
"""

    result = await generate_response(
        prompt=prompt,
        model_type="fast"
    )

    sources = [
        {
            "document_name": item["document_name"],
            "document_id": item["document_id"],
            "chunk_index": item["chunk_index"],
            "distance": item["distance"]
        }
        for item in retrieved_documents
    ]

    return {
        "answer": result["response"],
        "model": result["model"],
        "sources": sources,
        "documents_retrieved": len(retrieved_documents)
    }


# ==========================================
# COLLECTION INFORMATION
# ==========================================

def get_collection_stats() -> dict[str, Any]:

    return {
        "collection_name": COLLECTION_NAME,
        "total_chunks": collection.count(),
        "storage_path": str(CHROMA_PATH.resolve())
    }