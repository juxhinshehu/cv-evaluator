import os
from parsers.PDFParser import PDFParser
from parsers.DocxParser import DocxParser


class ParserFactory:
    _parsers = {
        ".pdf": PDFParser,
        ".docx": DocxParser,
    }

    @classmethod
    def get_parser(cls, filename):
        ext = os.path.splitext(filename)[1].lower()

        parser_class = cls._parsers.get(ext)

        if not parser_class:
            raise ValueError(f"Unsupported file type: {ext}")

        return parser_class()