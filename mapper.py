import os
import json
import time
import logging
from groq import Groq
from pydantic import ValidationError
from mapper_models import Level2Report
from utils import clean_json_string

# Setup Production Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - [LEVEL 2 MAPPER] - %(message)s')
logger = logging.getLogger(__name__)

class MappingAgent:
    def __init__(self):
        self.client = Groq()
        self.model = "llama-3.3-70b-versatile"
        
        self.json_schema = """
        {
          "internal_reasoning": "Chain-of-thought explaining how integrations were mapped and prioritized.",
          "mapped_use_cases": [
            {
              "use_case_id": "UC-001",
              "systems_involved": ["System A", "System B"],
              "data_flows": [
                {
                  "source_system": "System A",
                  "destination_system": "System B",
                  "entity_type": "Data Entity",
                  "trigger_event": "Event Description"
                }
              ]
            }
          ],
          "prioritized_integration_gaps": [
            {
              "integration_name": "System A -> System B",
              "status": "Missing",
              "estimated_effort": "Medium (Weeks)",
              "business_impact_score": 85,
              "downstream_use_cases_blocked": 1,
              "priority_ranking": "Critical"
            }
          ],
          "dependency_mapping": [
            {
              "statement": "Integration System A -> System B must exist before use case UC-001 can be automated",
              "blocking_integration": "System A -> System B",
              "blocked_use_case": "UC-001"
            }
          ]
        }
        """
        
        self.system_prompt = f"""
        You are an elite Enterprise Systems Architect. 
        Your task is to map automation goals to an existing system inventory and perform a meticulous Gap Analysis.
        
        CRITICAL RULES (AIVAR ACCEPTANCE CRITERIA):
        1. USE CASE MAPPING: Accurately map all required systems based on the goals. Do not miss dependencies.
        2. DATA FLOWS: For every workflow, trace the exact source, destination, entity, and trigger.
        3. INTEGRATION GAPS: Define every connection required. If the inventory does not explicitly say an integration exists, mark it as "Missing".
        4. EFFORT ESTIMATION: Estimate missing integrations as Low (Webhooks/Standard API), Medium (Complex mapping), or High (Custom auth/legacy).
        5. PRIORITIZATION METRIC: Calculate a `business_impact_score` (1-100) using this logic:
           - Criticality multiplier (Critical=4, High=3, Medium=2, Low=1)
           - Volume (Frequency per month)
           - `downstream_use_cases_blocked` (Count how many use cases depend on this specific integration).
           Rank highest scores as 'Critical' priority.
        
        STRICT JSON FORMATTING:
        - DO NOT wrap your response in a parent key like 'gap_analysis_report'.
        - The root of your JSON object MUST exactly match this structure:
        {self.json_schema}
        """

    def generate_mapping_report(self, inventory_path: str, goals_path: str) -> str:
        logger.info("Loading Level 1 System Inventory and Automation Goals...")
        
        try:
            with open(inventory_path, 'r') as f:
                inventory_data = json.load(f)
            with open(goals_path, 'r') as f:
                goals_data = json.load(f)
        except Exception as e:
            logger.error(f"Failed to load input files. Ensure {inventory_path} and {goals_path} exist. Error: {e}")
            return '{"error": "Failed to load files"}'

        payload = f"""
        Analyze the following data and generate the Level 2 Mapping Report.
        
        --- SYSTEM INVENTORY (From Level 1) ---
        {json.dumps(inventory_data, indent=2)}
        
        --- STRATEGIC AUTOMATION GOALS ---
        {json.dumps(goals_data, indent=2)}
        """

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": payload}
        ]

        logger.info("Analyzing data flows, calculating business impact, and mapping dependencies...")
        
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=0.1, 
                    response_format={"type": "json_object"}
                )
                
                raw_json = response.choices[0].message.content
                raw_json = clean_json_string(raw_json)

                try:
                    validated_data = Level2Report.model_validate_json(raw_json)
                    logger.info(f"Success! Identified {len(validated_data.prioritized_integration_gaps)} integration gaps.")
                    return json.dumps(validated_data.model_dump(), indent=4)
                except ValidationError as ve:
                    logger.warning(f"Pydantic validation failed on attempt {attempt + 1}. Retrying...\nError: {ve}")
                    continue
                    
            except Exception as e:
                if "429" in str(e) or "rate limit" in str(e).lower():
                    sleep_time = (attempt + 1) * 5
                    logger.warning(f"Rate limited by Groq API. Retrying in {sleep_time}s...")
                    time.sleep(sleep_time)
                else:
                    logger.error(f"API Error during mapping: {str(e)}")
                    return '{"error": "API Failure"}'
                    
        logger.error("Failed to generate a valid mapping report after maximum retries.")
        return '{"error": "Validation Failure"}'

if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    
    if not os.environ.get("GROQ_API_KEY"):
        logger.error("CRITICAL: GROQ_API_KEY not found in .env file.")
        exit()

    inventory_file = "discovery_report.json"
    goals_file = "automation_goals.json"
    
    if not os.path.exists(inventory_file):
        logger.error(f"CRITICAL: {inventory_file} missing. You must run Level 1 first.")
        exit()
        
    agent = MappingAgent()
    final_report = agent.generate_mapping_report(inventory_file, goals_file)
    
    output_file = "gap_analysis_report.json"
    with open(output_file, "w") as f:
        f.write(final_report)
        
    logger.info(f"Level 2 Complete! Aivar-compliant Gap Analysis saved to {output_file}")