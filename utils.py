import re
import logging

logger = logging.getLogger(__name__)

def clean_json_string(raw_string: str) -> str:
    """Strips markdown formatting from LLM outputs to guarantee valid JSON parsing."""
    raw_string = raw_string.strip()
    
    # Remove ```json and ``` wrapping
    if raw_string.startswith("```"):
        # Find the first opening brace or bracket
        match = re.search(r'[\{\[]', raw_string)
        if match:
            raw_string = raw_string[match.start():]
        # Remove trailing backticks
        raw_string = re.sub(r'```$', '', raw_string).strip()
        
    return raw_string