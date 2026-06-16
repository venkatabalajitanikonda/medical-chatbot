from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func
from typing import List, Dict, Any

from app.database import get_db
from app.routers.auth import get_current_admin
from app.models import User, ChatSession, Message, AnalyticsLog
from app.schemas import AnalyticsSummary, AdminUserResponse

router = APIRouter(prefix="/admin", tags=["Admin Telemetry"])

@router.get("/analytics", response_model=AnalyticsSummary)
async def get_analytics(
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    # 1. Total users
    res_users = await db.execute(select(func.count(User.id)))
    total_users = res_users.scalar() or 0

    # 2. Total messages
    res_msgs = await db.execute(select(func.count(Message.id)))
    total_messages = res_msgs.scalar() or 0

    # 3. Total sessions
    res_sess = await db.execute(select(func.count(ChatSession.id)))
    total_sessions = res_sess.scalar() or 0

    # 4. Average response time
    res_avg = await db.execute(select(func.avg(AnalyticsLog.response_time_ms)))
    avg_resp = res_avg.scalar() or 0.0

    # 5. Domain counts
    domain_counts = {"medical": 0, "programming": 0, "education": 0, "general": 0}
    res_domains = await db.execute(
        select(AnalyticsLog.domain, func.count(AnalyticsLog.id))
        .group_by(AnalyticsLog.domain)
    )
    for domain, count in res_domains.all():
        domain_counts[domain] = count

    # 6. Recent activity (joined with messages and users)
    res_activity = await db.execute(
        select(AnalyticsLog, Message, User)
        .join(Message, AnalyticsLog.message_id == Message.id, isouter=True)
        .join(User, AnalyticsLog.user_id == User.id)
        .order_by(AnalyticsLog.timestamp.desc())
        .limit(10)
    )
    
    recent_activity = []
    for log, msg, user in res_activity.all():
        query = msg.content if msg else ""
        snippet = query[:60] + "..." if len(query) > 60 else query
        recent_activity.append({
            "id": log.id,
            "user_email": user.email,
            "user_name": user.full_name or user.email,
            "domain": log.domain,
            "response_time_ms": log.response_time_ms,
            "timestamp": log.timestamp.isoformat(),
            "query_snippet": snippet
        })

    return AnalyticsSummary(
        total_users=total_users,
        total_messages=total_messages,
        total_sessions=total_sessions,
        average_response_time=float(avg_resp),
        domain_counts=domain_counts,
        recent_activity=recent_activity
    )

@router.get("/users", response_model=List[AdminUserResponse])
async def list_users(
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(User).order_by(User.created_at.desc()))
    users = result.scalars().all()
    return users

@router.put("/users/{user_id}/role", response_model=AdminUserResponse)
async def update_user_role(
    user_id: int,
    role: str,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    if role not in ["user", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid role. Must be 'user' or 'admin'."
        )
    
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalars().first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
        
    user.role = role
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user

@router.delete("/users/{user_id}", status_code=status.HTTP_200_OK)
async def delete_user(
    user_id: int,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    if user_id == current_admin.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own admin account."
        )
        
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalars().first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
        
    await db.delete(user)
    await db.commit()
    return {"message": "User deleted successfully"}
