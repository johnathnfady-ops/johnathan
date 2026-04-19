"""
app.py — HemoVision Flask Application
AI-powered Anemia Detection & Patient Support Platform
"""
import os
import json
from flask import Flask, render_template, request, jsonify, redirect, url_for
from werkzeug.utils import secure_filename

from modules.analyzer       import analyze_conjunctiva, analyze_nailbed
from modules.ocr_engine     import parse_document
from modules.nutrition_engine import generate_meal_plan

# ---------------------------------------------------------------------------
app = Flask(__name__)
app.secret_key = "hemovision-secret-2026"

UPLOAD_FOLDER = os.path.join("static", "uploads")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "bmp", "pdf"}
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ---------------------------------------------------------------------------
# Dashboard mock data (in production this would come from a DB)
# ---------------------------------------------------------------------------
DASHBOARD_DATA = {
    "patient": {
        "name":     "Johnathan",
        "age":       34,
        "gender":   "Male",
        "blood_type": "A+",
        "doctor":   "Dr. Sara Khalil",
    },
    "hb_trend": [
        {"date": "Oct 2025", "hb": 8.2},
        {"date": "Nov 2025", "hb": 8.9},
        {"date": "Dec 2025", "hb": 9.6},
        {"date": "Jan 2026", "hb": 10.4},
        {"date": "Feb 2026", "hb": 11.1},
        {"date": "Mar 2026", "hb": 11.8},
        {"date": "Apr 2026", "hb": 12.3},
    ],
    "screenings": [
        {"date": "14 Apr 2026", "method": "Conjunctiva", "hb": 12.3, "status": "mild",     "color": "#FFA502"},
        {"date": "15 Mar 2026", "method": "Nailbed",     "hb": 11.8, "status": "mild",     "color": "#FFA502"},
        {"date": "10 Feb 2026", "method": "Conjunctiva", "hb": 11.1, "status": "mild",     "color": "#FFA502"},
        {"date": "05 Jan 2026", "method": "Nailbed",     "hb": 10.4, "status": "moderate", "color": "#FF6B35"},
        {"date": "12 Dec 2025", "method": "Conjunctiva", "hb": 9.6,  "status": "moderate", "color": "#FF6B35"},
    ],
    "reminders": [
        {"title": "Iron Supplement",   "time": "08:00 AM", "icon": "💊", "days": "Daily"},
        {"title": "Vitamin C Tablet",  "time": "08:00 AM", "icon": "🍊", "days": "Daily"},
        {"title": "CBC Follow-up",     "time": "10:00 AM", "icon": "🩺", "days": "25 Apr 2026"},
        {"title": "Next Screening",    "time": "09:00 AM", "icon": "👁️", "days": "14 May 2026"},
    ],
    "stats": {
        "total_screenings":  5,
        "improvement_pct":   "50%",
        "days_on_treatment": 162,
        "current_hb":        12.3,
    },
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# ---------------------------------------------------------------------------
# Routes — Pages
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/login")
def login():
    return render_template("login.html")

@app.route("/onboarding")
def onboarding():
    return render_template("onboarding.html")


@app.route("/screening/eye")
def screening_eye():
    return render_template("screening_eye.html")


@app.route("/screening/nail")
def screening_nail():
    return render_template("screening_nail.html")


@app.route("/ocr")
def ocr():
    return render_template("ocr.html")


@app.route("/nutrition")
def nutrition():
    return render_template("nutrition.html")


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html", data=DASHBOARD_DATA)


# ---------------------------------------------------------------------------
# Routes — API Endpoints
# ---------------------------------------------------------------------------
@app.route("/api/analyze/eye", methods=["POST"])
def api_analyze_eye():
    if "image" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    file = request.files["image"]
    if file.filename == "" or not allowed_file(file.filename):
        return jsonify({"error": "Invalid file type"}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    file.save(filepath)

    result = analyze_conjunctiva(filename)
    result["image_url"] = f"/static/uploads/{filename}"
    return jsonify(result)


@app.route("/api/analyze/nail", methods=["POST"])
def api_analyze_nail():
    if "image" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    file = request.files["image"]
    if file.filename == "" or not allowed_file(file.filename):
        return jsonify({"error": "Invalid file type"}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    file.save(filepath)

    result = analyze_nailbed(filename)
    result["image_url"] = f"/static/uploads/{filename}"
    return jsonify(result)


@app.route("/api/ocr", methods=["POST"])
def api_ocr():
    if "document" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    file = request.files["document"]
    if file.filename == "" or not allowed_file(file.filename):
        return jsonify({"error": "Invalid file type"}), 400

    doc_type = request.form.get("doc_type", "lab")
    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    file.save(filepath)

    result = parse_document(filename, doc_type)
    return jsonify(result)


@app.route("/api/nutrition", methods=["POST"])
def api_nutrition():
    data = request.get_json()
    anemia_type  = data.get("anemia_type",  "iron_deficiency")
    severity     = data.get("severity",     "mild")
    diet_pref    = data.get("diet_pref",    "omnivore")
    allergies    = data.get("allergies",    "")
    result = generate_meal_plan(anemia_type, severity, diet_pref, allergies)
    return jsonify(result)


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True, port=5000)
