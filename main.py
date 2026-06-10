import os
from dotenv import load_dotenv
from agent import DiscoveryAgent

def main():
    load_dotenv()
    
    if not os.environ.get("GROQ_API_KEY"):
        print("CRITICAL: GROQ_API_KEY not found in .env file.")
        return

    target_directory = "./sample_documents"
    os.makedirs(target_directory, exist_ok=True)
    
    agent = DiscoveryAgent()
    final_report = agent.run_discovery(target_directory)
    
    output_file = "discovery_report.json"
    with open(output_file, "w") as f:
        f.write(final_report)
        
    print(f"\nLevel 1 Extraction complete! Results saved to {output_file}")

if __name__ == "__main__":
    main()