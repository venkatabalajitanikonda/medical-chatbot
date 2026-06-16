import os
from pypdf import PdfReader
from docx import Document

class DocumentParser:
    def extract_text_from_pdf(self, file_path: str) -> str:
        try:
            reader = PdfReader(file_path)
            text = ""
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
            return text
        except Exception as e:
            raise Exception(f"Failed to parse PDF: {str(e)}")

    def extract_text_from_docx(self, file_path: str) -> str:
        try:
            doc = Document(file_path)
            text_list = []
            for para in doc.paragraphs:
                if para.text.strip():
                    text_list.append(para.text)
            
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            text_list.append(cell.text)
                            
            return "\n".join(text_list)
        except Exception as e:
            raise Exception(f"Failed to parse Word Document: {str(e)}")

    def extract_text_from_txt(self, file_path: str) -> str:
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        except Exception as e:
            raise Exception(f"Failed to parse text file: {str(e)}")

    def parse(self, file_path: str) -> str:
        ext = os.path.splitext(file_path)[1].lower()
        if ext == ".pdf":
            return self.extract_text_from_pdf(file_path)
        elif ext in [".docx", ".doc"]:
            return self.extract_text_from_docx(file_path)
        elif ext in [".txt", ".md", ".json", ".csv"]:
            return self.extract_text_from_txt(file_path)
        else:
            raise ValueError(f"Unsupported file type: {ext}")

document_parser = DocumentParser()
