# Discovery Agent

An AI-powered document analysis tool that automatically discovers and extracts system information, entities, and business processes from enterprise documents using Groq's LLaMA models.

## Features

- **Multi-Document Processing**: Analyzes emails, wikis, CSVs, chat exports, and markdown files
- **Vision & Text Analysis**: Handles both text content and image-based documents
- **System Discovery**: Automatically identifies IT systems, authentication methods, and criticality levels
- **Entity Extraction**: Recognizes key business entities and their relationships
- **Business Process Mapping**: Identifies important business processes mentioned in documents
- **Confidence Scoring**: Provides confidence metrics for extracted information
- **JSON Report Generation**: Outputs structured discovery reports for further analysis

## Project Structure

```
.
├── main.py                          # Entry point for the discovery agent
├── agent.py                         # Core DiscoveryAgent class
├── models.py                        # Pydantic models for data validation
├── processor.py                     # DocumentProcessor for file handling
├── debug_api.py                     # Debug utilities
├── requirements.txt                 # Python dependencies
├── .env                             # Environment variables (GROQ_API_KEY)
├── .gitignore                       # Git ignore rules
├── discovery_report.json            # Generated discovery report
└── sample_documents/                # Sample documents for processing
    ├── engineering_email_thread.txt
    ├── hr_onboarding_process.md
    ├── it_infrastructure_wiki.md
    ├── procurement_export_q3.csv
    └── sales_ops_chat_export.txt
```

## Setup & Installation

### Prerequisites
- Python 3.8 or higher
- Groq API key

### Installation Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Discovery_Agent
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/Scripts/activate  # On Windows
   # or
   source venv/bin/activate      # On macOS/Linux
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   Create a `.env` file in the project root:
   ```
   GROQ_API_KEY=your_api_key_here
   ```

## Usage

Run the discovery agent to analyze documents in the `sample_documents` directory:

```bash
python main.py
```

### Output

The agent generates `discovery_report.json` containing:
- **systems**: Extracted IT systems with metadata
  - name, category, authentication method
  - key entities, business processes
  - criticality level (High/Medium/Low)
  - confidence score
- **internal_reasoning**: Agent's logical explanation for findings
- **source_document**: Reference to the source document

### Example Report Structure

```json
{
  "internal_reasoning": "...",
  "systems": [
    {
      "name": "System Name",
      "category": "System Category",
      "auth_method": "SSO",
      "key_entities": ["Entity1", "Entity2"],
      "business_processes": ["Process1"],
      "criticality": "High",
      "confidence_score": 95,
      "flagged_for_review": false,
      "uncertainty_note": "",
      "source_document": "filename.txt"
    }
  ]
}
```

## Dependencies

- **google-generativeai** - Google AI integration
- **pydantic** - Data validation using Python type annotations
- **pandas** - Data processing and CSV handling
- **python-dotenv** - Environment variable management
- **PyMuPDF** - PDF document processing
- **Pillow** - Image processing
- **groq** - Groq API client

## Configuration

### Models Used

- **Text Processing**: `llama-3.3-70b-versatile`
- **Vision Processing**: `llama-3.2-11b-vision-preview`

Both models are provided by Groq for high-performance inference.

## API Key Setup

1. Get your Groq API key from [console.groq.com](https://console.groq.com)
2. Add it to your `.env` file:
   ```
   GROQ_API_KEY=gsk_xxxxx
   ```

## Development

### Adding New Document Types

Modify `processor.py` to support additional file formats:

```python
# Add support for new file types
```

### Customizing Extraction Logic

Edit the JSON schema in `agent.py` to modify what information is extracted from documents.

## Troubleshooting

- **GROQ_API_KEY not found**: Ensure `.env` file exists with the API key
- **Document not processed**: Check file format is supported (txt, md, csv, pdf, jpg, png)
- **Low confidence scores**: Review the `uncertainty_note` field for extraction confidence

## License

This project is part of the AIVAR Round 2 assessment.

## Support

For issues or questions, please refer to the project documentation or contact the development team.
