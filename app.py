from flask import Flask, request, render_template
from services.PDFService import PDFService
from services.RAGService import RAGService
from services.EvaluatorService import EvaluatorService
from services.JobService import JobService

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("uploadCV.html")

import time
import re

@app.route("/upload", methods=["POST"])
def upload():
    file = request.files.get("pdf_file")

    if not file:
        return "No file uploaded", 400

    if not file.filename.endswith(".pdf"):
        return "Only PDF files allowed", 400

    # 🔥 generate cv_id (filename + timestamp)
    filename = file.filename.split('.')[0].lower()
    filename = re.sub(r'\W+', '_', filename)  # clean it
    timestamp = int(time.time())
    cv_id = f"{filename}_{timestamp}"

    pdf_service = PDFService()
    rag_service = RAGService()

    text = pdf_service.extract_text(file)

    rag_service.store_document(text, cv_id)

    return render_template("evaluate.html", cv_id=cv_id)



@app.route("/evaluate", methods=["GET"])
def evaluate():
    cv_id = request.args.get("cv_id")

    if not cv_id:
        return "Missing cv_id", 400

    evaluator = EvaluatorService()
    jobService = JobService()

    jobRequirementBatches = jobService.getJobRequirementBatches()
    print(jobRequirementBatches)

    result = evaluator.evaluate_question(jobRequirementBatches, cv_id)

    return f"<pre>{result}</pre>"