# app.py
import os
import time
from datetime import datetime
from flask import Flask, request, jsonify, render_template, send_file
from recommender import (
    score_resume_against_job,
    extract_missing_keywords,
    suggest_bullets,
    insert_keywords_into_resume
)
from resume_parser import parse_text_resume

app = Flask(__name__, static_folder="static", template_folder="templates")

def safe_score_call(resume_text, job_text):
    """Return (score_float_0_to_1, details_dict)"""
    try:
        result = score_resume_against_job(resume_text, job_text)
        # If recommender returns tuple (score, details)
        if isinstance(result, (list, tuple)):
            score = float(result[0])
            details = result[1] if len(result) > 1 else {}
        else:
            score = float(result)
            details = {}
        # normalize if score appears as 0-100
        if score > 1:
            score = score / 100.0
    except Exception:
        score = 0.0
        details = {}
    return score, details


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/score", methods=["POST"])
def api_score():
    """
    JSON API. Accepts {"resume": "...", "job": "..."}.
    Returns JSON with score (0-100), missing_keywords and suggested_bullets.
    """
    data = request.get_json(force=True, silent=True) or {}
    resume_text = data.get("resume", "")
    job_text = data.get("job", "")

    parsed = parse_text_resume(resume_text) if resume_text else {"skills": []}
    score, details = safe_score_call(resume_text, job_text)
    missing = extract_missing_keywords(resume_text, job_text)
    bullets = suggest_bullets(parsed, job_text, top_n=6)

    return jsonify({
        "score": round(score * 100, 2),
        "details": details,
        "missing_keywords": missing,
        "suggested_bullets": bullets
    })


@app.route("/process", methods=["POST"])
def process_form():
    """
    Form-based route used by the HTML UI. Expects form fields:
    - 'resume' and 'job_description'
    Returns same JSON structure as /api/score.
    """
    resume_text = request.form.get("resume", "")
    job_text = request.form.get("job_description", "")

    parsed = parse_text_resume(resume_text) if resume_text else {"skills": []}
    score, details = safe_score_call(resume_text, job_text)
    missing = extract_missing_keywords(resume_text, job_text)
    bullets = suggest_bullets(parsed, job_text, top_n=6)

    # Respond JSON so the single frontend JS can handle both endpoints consistently
    return jsonify({
        "score": round(score * 100, 2),
        "details": details,
        "missing_keywords": missing,
        "suggested_bullets": bullets
    })


@app.route("/auto_insert", methods=["POST"])
def auto_insert():
    """
    Optional endpoint to auto-insert missing keywords.
    Accepts form or JSON with fields:
      - resume (string)
      - job (string) OR missing_keywords (list)
      - section (optional) -> 'skills' or 'summary'
    Returns JSON with 'auto_inserted_resume' (string).
    """
    data = request.get_json(force=True, silent=True)
    if data is None:
        # Try form
        resume_text = request.form.get("resume", "")
        missing = request.form.getlist("missing_keywords")
        section = request.form.get("section", "skills")
    else:
        resume_text = data.get("resume", "")
        missing = data.get("missing_keywords", []) or []
        section = data.get("section", "skills")

    # If no missing provided, compute from job text if available
    if not missing:
        job_text = data.get("job", "") if data else request.form.get("job", "")
        if job_text:
            missing = extract_missing_keywords(resume_text, job_text)

    auto_text = insert_keywords_into_resume(resume_text, missing, section_preference=section)
    return jsonify({"auto_inserted_resume": auto_text})


@app.route("/download", methods=["POST"])
def download():
    """
    Accepts form field 'improved_text' (string). Generates a PDF and returns it.
    """
    improved_text = request.form.get("improved_text", "")
    if not improved_text:
        return "No improved_text provided", 400

    # create a unique temp filename
    ts = datetime.utcnow().strftime("%Y%m%d%H%M%S%f")
    tmp_path = f"tmp_improved_{ts}.pdf"

    try:
        # generate a simple paginated PDF using ReportLab
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas

        c = canvas.Canvas(tmp_path, pagesize=letter)
        width, height = letter
        x_margin = 40
        y = height - 50
        line_height = 12
        c.setFont("Helvetica", 10)

        for raw_line in improved_text.splitlines():
            line = raw_line.strip()
            if not line:
                y -= line_height
                if y < 60:
                    c.showPage()
                    c.setFont("Helvetica", 10)
                    y = height - 50
                continue

            words = line.split(" ")
            cur = ""
            for w in words:
                test = (cur + " " + w).strip()
                if c.stringWidth(test, "Helvetica", 10) < (width - 2 * x_margin):
                    cur = test
                else:
                    c.drawString(x_margin, y, cur)
                    y -= line_height
                    cur = w
                    if y < 60:
                        c.showPage()
                        c.setFont("Helvetica", 10)
                        y = height - 50
            if cur:
                c.drawString(x_margin, y, cur)
                y -= line_height
            if y < 60:
                c.showPage()
                c.setFont("Helvetica", 10)
                y = height - 50

        c.save()

        return send_file(tmp_path, as_attachment=True)
    finally:
        # optional: schedule cleanup (do not remove immediately, send_file may still stream)
        # to keep things safe for now we won't delete the file immediately here.
        pass


if __name__ == "__main__":
 app.run(debug=True)
 # add to aap.py (below your /process route)
@app.route('/auto_insert', methods=['POST'])
def auto_insert():
    # accepts form or json input
    resume = request.form.get('resume') or (request.get_json(silent=True) or {}).get('resume', '')
    job = request.form.get('job_description') or (request.get_json(silent=True) or {}).get('job', '')
    # compute missing keywords
    missing = extract_missing_keywords(resume, job) if job else []
    # produce auto-inserted text
    auto_text = insert_keywords_into_resume(resume, missing, section_preference='skills')
    return jsonify({"auto_inserted_resume": auto_text})
    