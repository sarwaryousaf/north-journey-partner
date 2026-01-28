from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from typing import List
from backend.models import KnowledgeBase, ChatLog, User, UserRole
from backend.schemas import KBCreate, KBResponse
from backend.auth import get_current_user
import datetime

router = APIRouter(prefix="/api/chatbot", tags=["Chatbot"])

# Admin Knowledge Base Management
@router.post("/kb", response_model=KBResponse)
async def create_kb_item(kb: KBCreate, current_user: User = Depends(get_current_user)):
    if current_user.role != UserRole.ADMIN and current_user.role != UserRole.STAFF:
        raise HTTPException(status_code=403, detail="Not authorized")
    db_kb = KnowledgeBase(**kb.dict())
    await db_kb.create()
    return db_kb

@router.get("/kb", response_model=List[KBResponse])
async def get_kb_items():
    # Public can view? Maybe restricted to admin for management, but chatbot needs to query it internally.
    # We'll expose a public list or just keep it for admin management.
    # For now, let's keep it generally accessible or authorized. The internal search doesn't use this endpoint.
    return await KnowledgeBase.find(KnowledgeBase.is_active == True).to_list()

# Chat Logic
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

manager = ConnectionManager()

@router.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await manager.connect(websocket)
    # No session needed for Beanie
    try:
        while True:
            data = await websocket.receive_text()
            
            # Log User Message
            log_user = ChatLog(session_id=client_id, sender="user", message=data)
            await log_user.create()

            # Search Knowledge Base
            # Fetch all active items (caching this would be better for performance)
            kb_items = await KnowledgeBase.find(KnowledgeBase.is_active == True).to_list()
            response = "I'm sorry, I couldn't find a perfect match for that. Could you try rephrasing your question or asking about our destinations like Hunza, Skardu, or Fairy Meadows?"
            
            user_msg_lower = data.lower().strip()
            user_words = set(user_msg_lower.split())
            
            # 1. Check for very short greetings
            greetings = {"hi", "hello", "hey", "aoa", "assalam", "yo"}
            if user_msg_lower in greetings or (len(user_words) == 1 and list(user_words)[0] in greetings):
                # Find the greeting in KB
                greet_item = next((item for item in kb_items if item.category == "greetings"), None)
                if greet_item:
                    response = greet_item.answer
                    await manager.send_personal_message(response, websocket)
                    continue

            best_match = None
            max_matches = 0
            
            for item in kb_items:
                if not item.keywords: continue
                keywords = [k.strip().lower() for k in item.keywords.split(',')]
                
                # Matching score
                current_score = 0
                
                # Check for individual word matches
                word_matches = sum(1 for word in user_words if word in keywords)
                current_score += word_matches
                
                # Check for exact phrase matches (Weighted much higher)
                for k in keywords:
                    if len(k.split()) > 1: # Only for multi-word keywords
                        if k in user_msg_lower:
                            current_score += 5
                    elif k in user_words: # Single word match as a whole word
                        current_score += 2
                        
                if current_score > max_matches:
                    max_matches = current_score
                    best_match = item
            
            if best_match and max_matches > 0:
                response = best_match.answer
            
            # Log Bot Response
            log_bot = ChatLog(session_id=client_id, sender="bot", message=response)
            await log_bot.create()
            
            await manager.send_personal_message(response, websocket)
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    finally:
        pass # No session to close
