from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import numpy as np
from google import genai
from app.core.config import settings

# Adjust sys.path or use relative imports correctly in standard python environment.
# Since we run from root, we can import from app.services
from app.services.loader import chunks, embeddings, model as embedding_model
from app.services.vector_store import create_faiss_index, search

router = APIRouter()

# Initialize FAISS index
index = create_faiss_index(embeddings)

# Initialize Gemini Client
client = genai.Client(api_key=settings.GEMINI_API_KEY)

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    query: str
    history: Optional[List[ChatMessage]] = []

class ChatResponse(BaseModel):
    answer: str
    sources: List[str]

@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    user_query = request.query
    
    # Extract recent history
    recent_history = request.history[-6:] if request.history else []
    history_text = "\n".join([f"{msg.role.capitalize()}: {msg.content}" for msg in recent_history])
    
    # Create embedding for query
    query_embedding = embedding_model.encode([user_query])
    query_embedding = np.array(query_embedding).astype("float32")
    
    # Search for similar chunks
    results = search(index, query_embedding)
    
    if not results:
        return ChatResponse(
            answer="Sorry, I don't have enough information.",
            sources=[]
        )
    
    context = []
    sources = []
    
    for result in results:
        retrieved_chunk = chunks[result["index"]]
        context.append(retrieved_chunk["text"])
        sources.append(retrieved_chunk["source"])
    
    unique_sources = list(set(sources))
    context_text = "\n".join(context)
    
    system_prompt = f"""
    You are a smart customer support AI.

    Use only given context to answer:
    {context_text}

    Conversation History:
    {history_text}

    Rules:
    - Answer only from context
    - keep answer short and clear
    - Reply in the same language as the user.
    - If answer not found, say: "Sorry, I don't have enough information."
    """
    
    try:
        response = client.models.generate_content(
            model="gemini-3-flash-preview",
            contents=system_prompt + "\nUser Question: " + user_query
        )
        return ChatResponse(
            answer=response.text,
            sources=unique_sources
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
