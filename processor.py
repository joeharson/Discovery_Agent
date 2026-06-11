import os
import pandas as pd
import fitz  # PyMuPDF
import logging

logger = logging.getLogger(__name__)

# Llama 3.3 70B has a context window of ~8k-32k tokens depending on the endpoint.
# We limit to roughly 25,000 characters (~6,000 tokens) to be safe.
MAX_CHARACTERS = 25000 

class DocumentProcessor:
    @staticmethod
    def process_file(file_path: str) -> str:
        ext = os.path.splitext(file_path)[1].lower()
        extracted_text = ""
        
        try:
            if ext == '.pdf':
                doc = fitz.open(file_path)
                extracted_text = "\n".join([page.get_text("text") for page in doc])
            
            elif ext in ['.txt', '.md', '.markdown']:
                with open(file_path, 'r', encoding='utf-8') as f:
                    extracted_text = f.read()
            
            elif ext in ['.csv']:
                df = pd.read_csv(file_path)
                extracted_text = df.to_string()
            
            elif ext in ['.xlsx', '.xls']:
                df = pd.read_excel(file_path)
                extracted_text = df.to_string()
            
            elif ext in ['.png', '.jpg', '.jpeg', '.webp']:
                return f"[IMAGE_DATA]: {file_path}"
            
            else:
                return f"[ERROR]: Unsupported file type: {ext}"
                
            # EDGE CASE FIX: Prevent Context Window Overflow
            if len(extracted_text) > MAX_CHARACTERS:
                logger.warning(f"Document {os.path.basename(file_path)} exceeds safe token limits. Truncating.")
                extracted_text = extracted_text[:MAX_CHARACTERS] + "\n...[CONTENT TRUNCATED FOR PROCESSING LIMITS]..."
                
            return extracted_text
                
        except Exception as e:
            return f"[ERROR PARSING DOCUMENT]: {str(e)}"