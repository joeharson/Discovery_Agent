import os
import pandas as pd
import fitz  # PyMuPDF

class DocumentProcessor:
    @staticmethod
    def process_file(file_path: str) -> str:
        """Processes mixed document formats locally without external APIs."""
        ext = os.path.splitext(file_path)[1].lower()
        
        try:
            if ext == '.pdf':
                doc = fitz.open(file_path)
                return "\n".join([page.get_text("text") for page in doc])
            
            elif ext in ['.txt', '.md', '.markdown']:
                with open(file_path, 'r', encoding='utf-8') as f:
                    return f.read()
            
            elif ext in ['.csv']:
                df = pd.read_csv(file_path)
                return df.to_string()
            
            elif ext in ['.xlsx', '.xls']:
                df = pd.read_excel(file_path)
                return df.to_string()
            
            elif ext in ['.png', '.jpg', '.jpeg', '.webp']:
                return f"[IMAGE_DATA]: {file_path}"
            
            else:
                return f"Unsupported file type: {ext}"
                
        except Exception as e:
            return f"[ERROR PARSING DOCUMENT]: {str(e)}"