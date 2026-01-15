from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import crud, models, auth
from ..database import get_db
from ..groq_service import groq_service
from pydantic import BaseModel
from typing import List, Dict

router = APIRouter()

class ChatRequest(BaseModel):
    message: str
    history: List[Dict[str, str]] = [] # Optional history context

@router.post("/chat/send")
def send_message(request: ChatRequest, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    # Prepare messages for Groq
    messages = [{"role": "system", "content": "You are a helpful assistant."}]
    if request.history:
        messages.extend(request.history)
    messages.append({"role": "user", "content": request.message})

    # Call Groq
    response_data = groq_service.chat_completion(messages)
    
    if "error" in response_data:
        raise HTTPException(status_code=500, detail=response_data["error"])

    # Log interaction
    interaction_data = {
        "query": request.message,
        "response": response_data["content"],
        "prompt_tokens": response_data["prompt_tokens"],
        "completion_tokens": response_data["completion_tokens"],
        "total_tokens": response_data["total_tokens"],
        "cost": response_data["cost"]
    }
    
    crud.create_interaction(db, interaction_data, current_user.id)

    return {
        "response": response_data["content"],
        "usage": {
            "tokens": response_data["total_tokens"],
            "cost": response_data["cost"]
        }
    }
