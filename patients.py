from fastapi import APIRouter, Request, Form, HTTPException
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
import numpy as np
import joblib
import psycopg2.extras
from db import get_db_connection

router = APIRouter()
templates = Jinja2Templates(directory="templates")

# Load ML model
try:
    model = joblib.load("best_xgboost_model.pkl")
    print("XGBoost ML model loaded successfully")
except Exception as e:
    print(f"Warning: model not loaded ({e}). Predictions will be disabled.")
    model = None

@router.get("/add", response_class=HTMLResponse)
async def add_patient_page(request: Request):
    if not request.session.get("doctor_id"):
        return RedirectResponse(url="/login", status_code=303)
    return templates.TemplateResponse("add_patient.html", {"request": request})

@router.post("/add", response_class=HTMLResponse)
async def submit_patient(
    request: Request,
    name: str = Form(...),
    age: int = Form(...),
    sex: str = Form(...),
    glucose: float = Form(...),
    bmi: float = Form(...),
    bloodpressure: float = Form(...),  # matches DB column
    pedigree: float = Form(...)
):
    doctor_id = request.session.get("doctor_id")
    if not doctor_id:
        return RedirectResponse(url="/login", status_code=303)

    # Predict (order must match training)
    prediction, confidence = None, 0.0
    if model is not None:
        try:
            X = np.array([[float(glucose), float(bmi), int(age), float(pedigree)]], dtype=float)
            prediction = int(model.predict(X)[0])
            if hasattr(model, "predict_proba"):
                proba = model.predict_proba(X)[0]
                confidence = float(max(proba) * 100.0)
        except Exception as e:
            print(f"Prediction error: {e}")

    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database connection failed")

    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        cur.execute(
            """
            INSERT INTO patients
                (medecin_id, name, age, sex, glucose, bmi, bloodpressure, pedigree, result)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
            """,
            (doctor_id, name, age, sex, glucose, bmi, bloodpressure, pedigree, prediction if prediction is not None else 0),
        )
        patient_id = cur.fetchone()["id"]

        if prediction is not None:
            cur.execute(
                "INSERT INTO predictions (patient_id, result) VALUES (%s, %s)",
                (patient_id, prediction),
            )

        conn.commit()

        msg = (
            "Diabétique" if prediction == 1 else
            "Non diabétique" if prediction == 0 else
            "Prédiction non disponible"
        )
        return templates.TemplateResponse(
            "add_patient.html",
            {
                "request": request,
                "success": f"Patient ajouté avec succès. Prédiction: {msg}"
                           + (f" (Confiance: {confidence:.1f}%)" if confidence else ""),
            },
        )
    except Exception as e:
        conn.rollback()
        print(f"Submit patient error: {e}")
        return templates.TemplateResponse(
            "add_patient.html",
            {"request": request, "error": "Erreur lors de l'ajout du patient"},
        )
    finally:
        conn.close()

@router.get("", response_class=HTMLResponse)
async def patients_page(request: Request):
    doctor_id = request.session.get("doctor_id")
    if not doctor_id:
        return RedirectResponse(url="/login", status_code=303)

    status_filter = (request.query_params.get("status") or "").strip().lower()
    sort_by = (request.query_params.get("sort") or "created_at").strip().lower()
    allowed_sorts = {"created_at", "name", "age", "glucose", "bmi", "result"}
    if sort_by not in allowed_sorts:
        sort_by = "created_at"

    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database connection failed")

    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)

        base_query = f"""
            SELECT
                id,
                name,
                age,
                sex,
                glucose,
                bmi,
                bloodpressure AS blood_pressure,  -- alias for template
                pedigree,
                result,
                created_at,
                to_char(created_at, 'DD/MM/YYYY') AS created_date
            FROM patients
            WHERE medecin_id = %s
        """
        params = [doctor_id]
        if status_filter == "diabetic":
            base_query += " AND result = 1"
        elif status_filter == "non_diabetic":
            base_query += " AND result = 0"

        query = f"{base_query} ORDER BY {sort_by} DESC"
        cur.execute(query, params)
        patients = cur.fetchall() or []

        cur.execute(
            """
            SELECT
                COUNT(*)::int AS total,
                COUNT(CASE WHEN result = 1 THEN 1 END)::int AS diabetic,
                COUNT(CASE WHEN result = 0 THEN 1 END)::int AS non_diabetic
            FROM patients
            WHERE medecin_id = %s
            """,
            (doctor_id,),
        )
        stats = cur.fetchone() or {"total": 0, "diabetic": 0, "non_diabetic": 0}
        diabetic_percentage = (stats["diabetic"] / stats["total"] * 100.0) if stats["total"] else 0.0

        return templates.TemplateResponse(
            "patients.html",
            {
                "request": request,
                "patients": patients,
                "stats": stats,
                "diabetic_percentage": diabetic_percentage,
                "current_filter": status_filter,
                "current_sort": sort_by,
            },
        )
    except Exception as e:
        print(f"Patients page error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
    finally:
        conn.close()

@router.get("/delete/{patient_id}")
async def delete_patient(request: Request, patient_id: int):
    doctor_id = request.session.get("doctor_id")
    if not doctor_id:
        return RedirectResponse(url="/login", status_code=303)

    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database connection failed")

    try:
        cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        cur.execute("SELECT id FROM patients WHERE id = %s AND medecin_id = %s", (patient_id, doctor_id))
        if not cur.fetchone():
            raise HTTPException(status_code=404, detail="Patient not found")

        cur.execute("DELETE FROM predictions WHERE patient_id = %s", (patient_id,))
        cur.execute("DELETE FROM patients WHERE id = %s", (patient_id,))
        conn.commit()
        return RedirectResponse(url="/patients", status_code=303)
    except Exception as e:
        conn.rollback()
        print(f"Delete patient error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
    finally:
        conn.close()
