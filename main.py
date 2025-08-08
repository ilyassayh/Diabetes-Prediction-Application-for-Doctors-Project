from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from fastapi.templating import Jinja2Templates
import os
from dotenv import load_dotenv
import psycopg2.extras

load_dotenv()

app = FastAPI(title="DiabetoWeb", description="Application de gestion des patients diabétiques")

# Sessions
app.add_middleware(SessionMiddleware, secret_key=os.getenv("SECRET_KEY", "your-secret-key-here"))

# Static & templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Routers
from auth import router as auth_router
from patients import router as patients_router
from db import get_db_connection

app.include_router(auth_router)
app.include_router(patients_router, prefix="/patients")  # important prefix

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    if request.session.get("doctor_id"):
        return RedirectResponse(url="/home", status_code=303)
    return RedirectResponse(url="/login", status_code=303)

@app.get("/home", response_class=HTMLResponse)
async def home(request: Request):
    doctor_id = request.session.get("doctor_id")
    if not doctor_id:
        return RedirectResponse(url="/login", status_code=303)

    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database connection failed")

    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)

        # Stats
        cur.execute(
            """
            SELECT 
                COUNT(*)::int AS total_patients,
                COUNT(CASE WHEN result = 1 THEN 1 END)::int AS diabetic_patients
            FROM patients
            WHERE medecin_id = %s
            """,
            (doctor_id,),
        )
        stats = cur.fetchone() or {"total_patients": 0, "diabetic_patients": 0}

        # Recent patients (show the last 5)
        cur.execute(
            """
            SELECT id, name, age, glucose, bmi, result, created_at
            FROM patients
            WHERE medecin_id = %s
            ORDER BY created_at DESC
            LIMIT 5
            """,
            (doctor_id,),
        )
        recent_patients = cur.fetchall() or []

        return templates.TemplateResponse(
            "home.html",
            {
                "request": request,
                "username": request.session.get("username"),
                "stats": stats,
                "recent_patients": recent_patients,
            },
        )
    finally:
        conn.close()

# Optional: keep old /add URL working
@app.get("/add")
def old_add_redirect():
    return RedirectResponse(url="/patients/add", status_code=307)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
