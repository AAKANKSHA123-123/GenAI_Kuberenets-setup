from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
import uvicorn
from sentence_transformers import SentenceTransformer
import torch

app = FastAPI(title="Model Broker", version="1.0.0")

# Load model
model = None

class EmbedRequest(BaseModel):
    text: str

class EmbedResponse(BaseModel):
    embedding: list

@app.on_event("startup")
async def load_model():
    global model
    try:
        model = SentenceTransformer('all-MiniLM-L6-v2')
        print("Model loaded successfully")
    except Exception as e:
        print(f"Error loading model: {e}")

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.get("/ready")
async def ready():
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    return {"status": "ready"}

@app.post("/embed", response_model=EmbedResponse)
async def embed_text(request: EmbedRequest):
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    try:
        embedding = model.encode(request.text).tolist()
        return EmbedResponse(embedding=embedding)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    port = int(os.getenv("PORT", "8080"))
    uvicorn.run(app, host="0.0.0.0", port=port)

