from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from database import get_session
from models import Comment, User
from routers.auth import get_current_user_from_cookie

router = APIRouter(prefix="/comments", tags=["comments"])

@router.get("/", response_model=list[Comment])
async def get_comments(session: Session = Depends(get_session)):
    comments = session.exec(select(Comment).where(Comment.status == "approved")).all()
    return comments

@router.post("/")
async def create_comment(comment: Comment, session: Session = Depends(get_session), username: str = Depends(get_current_user_from_cookie)):
    if not username:
        raise HTTPException(status_code=401, detail="Not authenticated. Please login.")
    
    user = session.exec(select(User).where(User.username == username)).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    comment.user_id = user.id
    comment.username = user.username # Save denormalized for simplicity
    comment.status = "approved" 
    session.add(comment)
    session.commit()
    session.refresh(comment)
    return comment


