from fastapi import APIRouter, Request, Form, HTTPException
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from passlib.context import CryptContext
import psycopg2
import psycopg2.extras
from psycopg2.errors import UniqueViolation
from db import get_db_connection

router = APIRouter()
templates = Jinja2Templates(directory="templates")
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_current_doctor(request: Request):
    doctor_id = request.session.get("doctor_id")
    if not doctor_id:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return doctor_id

@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@router.post("/login")
async def login(request: Request, username: str = Form(...), password: str = Form(...)):
    username = (username or "").strip()
    password = (password or "").strip()

    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database connection failed")
    try:
        cursor = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        cursor.execute(
            "SELECT id, username, email, password FROM medecins WHERE username = %s",
            (username,)
        )
        doctor = cursor.fetchone()
        if doctor and verify_password(password, doctor["password"]):
            request.session["doctor_id"] = doctor["id"]
            request.session["username"] = doctor["username"]
            return RedirectResponse(url="/home", status_code=303)
        else:
            return templates.TemplateResponse("login.html", {
                "request": request,
                "error": "Nom d'utilisateur ou mot de passe incorrect"
            })
    except Exception as e:
        print(f"Login error: {e}")
        return templates.TemplateResponse("login.html", {
            "request": request,
            "error": "Erreur lors de la connexion"
        })
    finally:
        conn.close()

@router.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

@router.post("/register")
async def register(
    request: Request,
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...)
):
    username = (username or "").strip()
    email = (email or "").strip().lower()
    password = (password or "").strip()
    confirm_password = (confirm_password or "").strip()

    if password != confirm_password:
        return templates.TemplateResponse("register.html", {
            "request": request,
            "error": "Les mots de passe ne correspondent pas"
        })

    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database connection failed")
    try:
        cursor = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        # Optional: pre-check
        cursor.execute(
            "SELECT 1 FROM medecins WHERE username = %s OR email = %s",
            (username, email)
        )
        if cursor.fetchone():
            return templates.TemplateResponse("register.html", {
                "request": request,
                "error": "Nom d'utilisateur ou email déjà utilisé"
            })

        hashed_password = hash_password(password)
        cursor.execute(
            "INSERT INTO medecins (username, email, password) VALUES (%s, %s, %s)",
            (username, email, hashed_password)
        )
        conn.commit()
        return templates.TemplateResponse("login.html", {
            "request": request,
            "success": "Compte créé avec succès. Vous pouvez maintenant vous connecter."
        })
    except UniqueViolation:
        conn.rollback()
        return templates.TemplateResponse("register.html", {
            "request": request,
            "error": "Nom d'utilisateur ou email déjà utilisé"
        })
    except Exception as e:
        conn.rollback()
        print(f"Registration error: {e}")
        return templates.TemplateResponse("register.html", {
            "request": request,
            "error": "Erreur lors de la création du compte"
        })
    finally:
        conn.close()

@router.get("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/login", status_code=303)
