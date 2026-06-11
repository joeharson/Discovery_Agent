import os
import json
import time
import base64
import logging
from groq import Groq
from pydantic import ValidationError
from models import ExtractionResult
from processor import DocumentProcessor
from utils import clean_json_string

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DiscoveryAgent:
    def __init__(self):
        # Relies on GROQ_API_KEY in your .env file
        self.client = Groq()
        self.text_model = "llama-3.3-70b-versatile"
        self.vision_model = "llama-3.2-11b-vision-preview"
        
        self.json_schema = """
        {
          "internal_reasoning": "Explain logic here BEFORE listing systems.",
          "systems": [
            {
              "name": "System Name",
              "category": "System Category",
              "auth_method": "SSO, OAuth, Unknown",
              "key_entities": ["Entity1", "Entity2"],
              "business_processes": ["Process1"],
              "criticality": "High, Medium, Low, or Unknown",
              "confidence_score": 95,
              "flagged_for_review": false,
              "uncertainty_note": "Explain inference if confidence < 70",
              "source_document": "filename.txt"
            }
          ]
        }
        """
        
        self.system_prompt = f"""
        You are an elite Enterprise Discovery Agent. Extract a structured inventory of software systems from the text.
        
        CRITICAL RULES:
        1. ZERO HALLUCINATIONS: Do not invent systems absent from the source documents.
        2. CONFIDENCE SCORING: 
           - 95-100: System and details are explicitly stated.
           - 70-90: System must be inferred from context.
           - Below 70: Mentioned in passing; highly uncertain.
        3. UNCERTAINTY: If confidence < 70, set `flagged_for_review` to true and provide an `uncertainty_note`.
        4. OUTPUT FORMAT: Strictly output valid JSON matching this exact schema:
        {self.json_schema}
        """

    def _encode_image(self, image_path: str) -> str:
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')

    def analyze_document(self, file_path: str) -> dict:
        file_name = os.path.basename(file_path)
        content = DocumentProcessor.process_file(file_path)
        
        if content.startswith("[ERROR PARSING DOCUMENT]"):
            logger.error(f"Skipping {file_name} due to local parsing error: {content}")
            return {"systems": []}
            
        is_image = content.startswith("[IMAGE_DATA]:")
        messages = [{"role": "system", "content": self.system_prompt}]
        
        if is_image:
            image_path = content.split(":", 1)[1].strip()
            base64_image = self._encode_image(image_path)
            messages.append({
                "role": "user",
                "content": [
                    {"type": "text", "text": f"Extract systems from this image. Source Document Name: {file_name}"},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}
                ]
            })
            active_model = self.vision_model
            logger.info(f"Routing {file_name} to Vision Model.")
        else:
            messages.append({
                "role": "user",
                "content": f"Source Document Name: {file_name}\n\nDocument Content:\n{content}"
            })
            active_model = self.text_model
            logger.info(f"Routing {file_name} to Text Model.")

        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=active_model,
                    messages=messages,
                    temperature=0.1,
                    response_format={"type": "json_object"} 
                )
                
                raw_json = response.choices[0].message.content
                raw_json = clean_json_string(raw_json)

                
                # Strict Validation
                try:
                    validated_data = ExtractionResult.model_validate_json(raw_json)
                    logger.info(f"Success on {file_name}. Found {len(validated_data.systems)} systems.")
                    return validated_data.model_dump()
                except ValidationError as ve:
                    logger.warning(f"Validation failed on {file_name}, attempt {attempt + 1}. Retrying...")
                    continue 
                
            except Exception as e:
                if "429" in str(e) or "rate limit" in str(e).lower():
                    sleep_time = (attempt + 1) * 5 
                    logger.warning(f"Rate limited on {file_name}. Retrying in {sleep_time}s...")
                    time.sleep(sleep_time)
                else:
                    logger.error(f"API Error on {file_name}: {str(e)}")
                    return {"systems": []}
                    
        return {"systems": []}

    def run_discovery(self, directory_path: str) -> str:
        all_systems = []
        
        if not os.path.exists(directory_path):
            return json.dumps({"error": "Directory not found"})

        files = sorted([f for f in os.listdir(directory_path) if os.path.isfile(os.path.join(directory_path, f))])
        
        for filename in files:
            file_path = os.path.join(directory_path, filename)
            time.sleep(2) # Pacing to protect free tier
            
            result_dict = self.analyze_document(file_path)
            all_systems.extend(result_dict.get("systems", []))

        return json.dumps({"discovered_systems": all_systems}, indent=4)