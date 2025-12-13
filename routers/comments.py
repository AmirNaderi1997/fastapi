from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from database import get_session
from models import Comment, User

router = APIRouter(prefix="/comments", tags=["comments"])

@router.get("/", response_model=list[Comment])
async def get_comments(session: Session = Depends(get_session)):
    comments = session.exec(select(Comment).where(Comment.status == "approved")).all()
    return comments

@router.post("/")
async def create_comment(comment: Comment, session: Session = Depends(get_session)):
    # Anonymous comment
    comment.user_id = None # Or nullable
    comment.username = comment.username or "Anonymous" # Use provided or default
    comment.status = "approved" 
    session.add(comment)
    session.commit()
    session.refresh(comment)
    return comment 
    session.add(comment)
    session.commit()
    session.refresh(comment)
    return comment


