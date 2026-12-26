from fastapi import APIRouter

from app.schemas import ChatRequest, ChatResponse
from app.services.llm import get_reply

router = APIRouter()

@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    reply = get_reply(request.text)
    return ChatResponse(reply=reply)