import os
import logging
from dotenv import load_dotenv

# Import our agents
from agent import DiscoveryAgent
from mapper import MappingAgent

# Setup master logger
logging.basicConfig(level=logging.INFO, format='%(asctime)s - [PIPELINE] - %(message)s')
logger = logging.getLogger(__name__)

def run_full_pipeline():
    load_dotenv()
    
    if not os.environ.get("GROQ_API_KEY"):
        logger.error("CRITICAL: GROQ_API_KEY not found in .env file.")
        return

    target_directory = "./sample_documents"
    inventory_file = "discovery_report.json"
    goals_file = "automation_goals.json"
    gap_analysis_file = "gap_analysis_report.json"

    # --- Pre-flight Checks ---
    if not os.path.exists(target_directory) or not os.listdir(target_directory):
        logger.error(f"CRITICAL: No documents found in {target_directory}.")
        return
        
    if not os.path.exists(goals_file):
        logger.error(f"CRITICAL: {goals_file} is missing. Level 2 cannot run.")
        return

    # --- PHASE 1: SYSTEM DISCOVERY ---
    logger.info("=== STARTING PHASE 1: DISCOVERY ===")
    discovery_agent = DiscoveryAgent()
    discovery_report = discovery_agent.run_discovery(target_directory)
    
    # Save Phase 1 Output
    with open(inventory_file, "w") as f:
        f.write(discovery_report)
    logger.info(f"Phase 1 Complete. Inventory saved to {inventory_file}")

    # --- Safety Gate ---
    # Fails clearly if Level 1 didn't extract anything
    if '"discovered_systems": []' in discovery_report or "error" in discovery_report:
        logger.error("CRITICAL: Level 1 failed to extract any systems. Aborting Level 2 to prevent cascasing failure.")
        return

    # --- PHASE 2: GAP ANALYSIS ---
    logger.info("=== STARTING PHASE 2: USE CASE MAPPING ===")
    mapping_agent = MappingAgent()
    gap_report = mapping_agent.generate_mapping_report(inventory_file, goals_file)
    
    # Save Phase 2 Output
    with open(gap_analysis_file, "w") as f:
        f.write(gap_report)
    logger.info(f"Phase 2 Complete. Gap Analysis saved to {gap_analysis_file}")
    
    logger.info("=== PIPELINE EXECUTED SUCCESSFULLY ===")

if __name__ == "__main__":
    run_full_pipeline()