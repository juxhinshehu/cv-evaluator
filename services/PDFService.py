from PyPDF2 import PdfReader

class PDFService:
    def extract_text(self, file):
        reader = PdfReader(file)

        text = ""

        for page in reader.pages:
            text += page.extract_text() or ""

        return text
