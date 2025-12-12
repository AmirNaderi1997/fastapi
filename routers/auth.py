from fastapi import APIRouter, Depends, Form, Request, Response, status
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlmodel import Session, select
from database import get_session
from models import User
from passlib.context import CryptContext
from itsdangerous import URLSafeTimedSerializer

router = APIRouter(prefix="/auth", tags=["auth"])
templates = Jinja2Templates(directory="templates")
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")
SECRET_KEY = "super-secret-key-change-this" # In production use env var
serializer = URLSafeTimedSerializer(SECRET_KEY)

def get_current_user_from_cookie(request: Request):
    token = request.cookies.get("auth_token")
    if not token:
        return None
    try:
        data = serializer.loads(token, max_age=3600*24) # 1 day
        return data["username"]
    except:
        return None

@router.get("/login")
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "page_title": "Login"})

@router.post("/login")
async def login(request: Request, response: Response, username: str = Form(...), password: str = Form(...), session: Session = Depends(get_session)):
    user = session.exec(select(User).where(User.username == username)).first()
    if not user or not pwd_context.verify(password, user.password_hash):
        return templates.TemplateResponse("login.html", {"request": request, "page_title": "Login", "error": "Invalid credentials"})
    
    token = serializer.dumps({"username": user.username})
    resp = RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)
    resp.set_cookie(key="auth_token", value=token, httponly=True)
    return resp

@router.get("/logout")
async def logout():
    resp = RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)
    resp.delete_cookie("auth_token")
    return resp

@router.get("/register")
async def register_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "page_title": "Register", "mode": "register"})

@router.post("/register")
async def register(request: Request, username: str = Form(...), password: str = Form(...), session: Session = Depends(get_session)):
    existing = session.exec(select(User).where(User.username == username)).first()
    if existing:
        return templates.TemplateResponse("login.html", {"request": request, "page_title": "Register", "error": "Username taken", "mode": "register"})
    
    hashed = pwd_context.hash(password)
    user = User(username=username, password_hash=hashed)
    session.add(user)
    session.commit()
    
    return RedirectResponse(url="/auth/login", status_code=status.HTTP_303_SEE_OTHER)
