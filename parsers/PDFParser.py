from PyPDF2 import PdfReader
from parsers.DocumentParser import DocumentParser


class PDFParser(DocumentParser):
    def extract_text(self, file):
        reader = PdfReader(file)

        text = ""
        
        for page in reader.pages:
            text += page.extract_text() or ""

        return text