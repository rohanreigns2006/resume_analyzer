import os

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

from analyzer import analyze

load_dotenv()

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".doc", ".txt"}


@app.route("/")
def index():
    return render_template("index.html", ai_enabled=bool(os.getenv("OPENAI_API_KEY")))


@app.route("/api/analyze", methods=["POST"])
def analyze_resume_endpoint():
    if "resume" not in request.files:
        return jsonify({"error": "No resume file uploaded."}), 400

    file = request.files["resume"]
    if not file.filename:
        return jsonify({"error": "No file selected."}), 400

    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return jsonify({"error": f"Unsupported file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"}), 400

    job_description = request.form.get("job_description", "")

    try:
        result = analyze(file.read(), file.filename, job_description)
        return jsonify(result)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception:
        return jsonify({"error": "Failed to analyze resume. Please try again."}), 500


@app.errorhandler(413)
def too_large(_e):
    return jsonify({"error": "File too large. Maximum size is 10 MB."}), 413


if __name__ == "__main__":
    app.run(debug=True, port=5000)
