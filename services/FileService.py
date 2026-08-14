import time
import re

class FileService:
    def generate_cv_id(self, file):
        filename = file.filename.split('.')[0].lower()
        filename = re.sub(r'\W+', '_', filename)
        timestamp = int(time.time())
        return f"{filename}_{timestamp}"