from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from typing import List
import uuid
import time
import json
from datetime import datetime

from app.database import get_db
from app.routers.auth import get_current_user
from app.models import User, ChatSession, Message, AnalyticsLog
from app.schemas import (
    ChatSessionCreate, 
    ChatSessionResponse, 
    ChatSessionListResponse, 
    MessageCreate, 
    MessageResponse
)
from app.services.ai import ai_service

router = APIRouter(prefix="/chat", tags=["Chat"])

@router.post("/sessions", response_model=ChatSessionResponse, status_code=status.HTTP_201_CREATED)
async def create_session(
    session_in: ChatSessionCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    session_id = str(uuid.uuid4())
    new_session = ChatSession(
        id=session_id,
        user_id=current_user.id,
        title=session_in.title or "New Conversation",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    db.add(new_session)
    await db.commit()
    await db.refresh(new_session)
    
    return ChatSessionResponse(
        id=new_session.id,
        title=new_session.title,
        created_at=new_session.created_at,
        updated_at=new_session.updated_at,
        messages=[]
    )

@router.get("/sessions", response_model=List[ChatSessionListResponse])
async def list_sessions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(ChatSession)
        .where(ChatSession.user_id == current_user.id)
        .order_by(ChatSession.updated_at.desc())
    )
    sessions = result.scalars().all()
    return sessions

@router.get("/sessions/{session_id}", response_model=ChatSessionResponse)
async def get_session(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(ChatSession)
        .options(selectinload(ChatSession.messages))
        .where(ChatSession.id == session_id, ChatSession.user_id == current_user.id)
    )
    session = result.scalars().first()
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    # Sort messages by creation time ascending to maintain conversation flow
    session.messages.sort(key=lambda x: x.created_at)
    return session

@router.post("/sessions/{session_id}/messages", response_model=MessageResponse)
async def send_message(
    session_id: str,
    message_in: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # 1. Fetch Session
    result = await db.execute(
        select(ChatSession)
        .where(ChatSession.id == session_id, ChatSession.user_id == current_user.id)
    )
    session = result.scalars().first()
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
        
    # 2. Get past messages in session (context window for AI service)
    history_result = await db.execute(
        select(Message)
        .where(Message.session_id == session_id)
        .order_by(Message.created_at.asc())
    )
    past_messages = history_result.scalars().all()
    
    # Format history list for AI service
    history_list = []
    for msg in past_messages:
        history_list.append({
            "role": msg.role,
            "content": msg.content
        })
        
    # 3. Create and Save User Message
    user_msg = Message(
        session_id=session_id,
        role="user",
        content=message_in.content,
        doc_name=message_in.doc_name,
        domain="general"  # Will update post-classification
    )
    db.add(user_msg)
    await db.flush()  # Populates user_msg.id
    
    # 4. Generate AI response and measure response time
    start_time = time.perf_counter()
    response_text, domain, expert_rec = ai_service.generate_response(
        query=message_in.content,
        history=history_list,
        session_id=session_id,
        doc_name=message_in.doc_name
    )
    end_time = time.perf_counter()
    response_time_ms = (end_time - start_time) * 1000.0
    
    # Update user message domain with classified domain
    user_msg.domain = domain
    db.add(user_msg)
    
    # 5. Create and Save Assistant Message
    rec_str = json.dumps(expert_rec) if expert_rec else None
    assistant_msg = Message(
        session_id=session_id,
        role="assistant",
        content=response_text,
        domain=domain,
        doc_name=message_in.doc_name,
        recommendation=rec_str
    )
    db.add(assistant_msg)
    await db.flush()  # Populates assistant_msg.id
    
    # 6. Save Analytics Log
    analytics_log = AnalyticsLog(
        message_id=assistant_msg.id,
        user_id=current_user.id,
        domain=domain,
        response_time_ms=response_time_ms
    )
    db.add(analytics_log)
    
    # 7. Update session title if it is default
    if session.title == "New Conversation" or session.title == "":
        # Generate short title from query (first 5 words)
        words = message_in.content.split()
        title_suggestion = " ".join(words[:5])
        if len(words) > 5:
            title_suggestion += "..."
        session.title = title_suggestion or "New Conversation"
    
    # Update session updated_at timestamp
    session.updated_at = datetime.utcnow()
    db.add(session)
    
    await db.commit()
    await db.refresh(assistant_msg)
    
    return assistant_msg

@router.delete("/sessions/{session_id}", status_code=status.HTTP_200_OK)
async def delete_session(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(ChatSession)
        .where(ChatSession.id == session_id, ChatSession.user_id == current_user.id)
    )
    session = result.scalars().first()
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
        
    await db.delete(session)
    await db.commit()
    return {"message": "Session deleted successfully"}
