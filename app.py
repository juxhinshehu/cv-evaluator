from flask import Flask, request, render_template
from services.PDFService import PDFService
from services.RAGService import RAGService
from services.EvaluatorService import EvaluatorService
from services.JobService import JobService
from services.FileService import FileService
from parsers.ParserFactory import ParserFactory

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("uploadCV.html")

@app.route("/upload", methods=["POST"])
def upload():
    file = request.files.get("file")

    if not file:
        return "No file uploaded", 400

    try:
        parser = ParserFactory.get_parser(file.filename)
    except ValueError:
        return "Unsupported file type", 400

    file_service = FileService()
    rag_service = RAGService()

    text = parser.extract_text(file)
    cv_id = file_service.generate_cv_id(file)  # renamed method (see note)
    rag_service.store_document(text, cv_id)

    return render_template("evaluate.html", cv_id=cv_id)


@app.route("/evaluate", methods=["GET"])
def evaluate():
    cv_id = request.args.get("cv_id")

    if not cv_id:
        return "Missing cv_id", 400

    evaluator = EvaluatorService()
    job_service = JobService()

    job_requirement_batches = job_service.get_job_requirement_batches()
    print(job_requirement_batches)

    result = evaluator.evaluate_question(job_requirement_batches, cv_id)

    return f"<pre>{result}</pre>"