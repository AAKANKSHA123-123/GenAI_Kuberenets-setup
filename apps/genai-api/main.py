from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
from motor.motor_asyncio import AsyncIOMotorClient
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
import httpx
import uvicorn

app = FastAPI(title="GenAI API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Environment variables
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://mongodb:27017/genai_metadata")
QDRANT_HOST = os.getenv("QDRANT_HOST", "qdrant")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", "6333"))
MODEL_BROKER_URL = os.getenv("MODEL_BROKER_URL", "http://model-broker:8080")

# Initialize clients
mongodb_client = AsyncIOMotorClient(MONGODB_URI)
db = mongodb_client.genai_metadata
qdrant_client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)

# Models
class QueryRequest(BaseModel):
    query: str
    top_k: int = 5

class DocumentResponse(BaseModel):
    id: str
    content: str
    metadata: dict
    score: float

class QueryResponse(BaseModel):
    results: List[DocumentResponse]

@app.on_event("startup")
async def startup_event():
    # Initialize Qdrant collection if it doesn't exist
    try:
        collections = qdrant_client.get_collections()
        if "genai_documents" not in [c.name for c in collections.collections]:
            qdrant_client.create_collection(
                collection_name="genai_documents",
                vectors_config=VectorParams(size=384, distance=Distance.COSINE)
            )
    except Exception as e:
        print(f"Error initializing Qdrant: {e}")

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.get("/ready")
async def ready():
    try:
        # Check MongoDB
        await mongodb_client.admin.command('ping')
        # Check Qdrant
        qdrant_client.get_collections()
        return {"status": "ready"}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Not ready: {str(e)}")

@app.post("/documents", response_model=dict)
async def create_document(content: str, metadata: dict = None):
    """Create a new document and store in MongoDB and Qdrant"""
    try:
        # Get embedding from model broker
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{MODEL_BROKER_URL}/embed",
                json={"text": content}
            )
            embedding = response.json()["embedding"]
        
        # Store in MongoDB
        doc = {
            "content": content,
            "metadata": metadata or {}
        }
        result = await db.documents.insert_one(doc)
        doc_id = str(result.inserted_id)
        
        # Store in Qdrant
        qdrant_client.upsert(
            collection_name="genai_documents",
            points=[PointStruct(
                id=doc_id,
                vector=embedding,
                payload={"content": content, "metadata": metadata or {}}
            )]
        )
        
        return {"id": doc_id, "status": "created"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/query", response_model=QueryResponse)
async def query_documents(request: QueryRequest):
    """Query documents using vector similarity"""
    try:
        # Get query embedding
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{MODEL_BROKER_URL}/embed",
                json={"text": request.query}
            )
            query_embedding = response.json()["embedding"]
        
        # Search in Qdrant
        search_results = qdrant_client.search(
            collection_name="genai_documents",
            query_vector=query_embedding,
            limit=request.top_k
        )
        
        # Format results
        results = []
        for result in search_results:
            doc = await db.documents.find_one({"_id": result.id})
            results.append(DocumentResponse(
                id=str(result.id),
                content=result.payload.get("content", ""),
                metadata=result.payload.get("metadata", {}),
                score=result.score
            ))
        
        return QueryResponse(results=results)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/documents/{document_id}")
async def get_document(document_id: str):
    """Get a document by ID"""
    from bson import ObjectId
    try:
        doc = await db.documents.find_one({"_id": ObjectId(document_id)})
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")
        doc["_id"] = str(doc["_id"])
        return doc
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run(app, host="0.0.0.0", port=port)

