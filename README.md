
# Smart Charter Party (CP) Generator

A production-ready FastAPI backend for intelligent charter party document processing using Google Gemini AI.

## Features

- **Document Upload & Conversion**: Accepts Word/PDF uploads with high-fidelity PDF→DOCX conversion
- **AI-Powered Analysis**: Uses Google Gemini to map fixture recap terms to charter party clauses
- **Intelligent Merging**: Handles insert/modify/delete operations with user approval workflow
- **Dual Output Generation**: Creates both clean final documents and redline versions
- **Multi-Format Export**: Generates both DOCX and PDF outputs
- **Robust Error Handling**: Comprehensive logging and fallback mechanisms

## Tech Stack

- **Framework**: FastAPI with Uvicorn
- **AI**: Google Gemini (google-generativeai)
- **Document Processing**: python-docx, PyMuPDF, pdf2docx, docx2pdf
- **PDF Generation**: ReportLab (fallback)
- **Validation**: Pydantic
- **Reliability**: Tenacity for retries

## Setup

### 1. Environment Setup

```bash
# Create virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

Create a `.env` file in the root directory:

```env
GOOGLE_API_KEY=your_google_gemini_api_key_here
```

### 3. Run the Application

```bash
# Development mode
uvicorn app.main:app --reload --host 0.0.0.0 --port 5000

# Production mode
uvicorn app.main:app --host 0.0.0.0 --port 5000
```

The API will be available at `http://localhost:5000`

## API Documentation

Once running, visit:
- Interactive API docs: `http://localhost:5000/docs`
- Alternative docs: `http://localhost:5000/redoc`

## API Endpoints

### 1. Upload Documents

```bash
curl -X POST "http://localhost:5000/api/upload" \
  -F "base_cp=@base_charter_party.pdf" \
  -F "recap=@fixture_recap.docx"
```

**Response:**
```json
{
  "session_id": "uuid-string",
  "base_cp_clauses": [...],
  "recap_text": "extracted text..."
}
```

### 2. Map Changes

```bash
curl -X POST "http://localhost:5000/api/map_changes" \
  -H "Content-Type: application/json" \
  -d '{"session_id": "your-session-id"}'
```

**Response:**
```json
{
  "mapped_changes": [
    {
      "recap_term": "Freight rate",
      "target_clause_number": "5.1",
      "target_clause_heading": "Freight",
      "change_type": "modify",
      "proposed_text": "Updated freight clause...",
      "temp_id": "uuid"
    }
  ]
}
```

### 3. Generate Summary

```bash
curl -X POST "http://localhost:5000/api/summarize" \
  -H "Content-Type: application/json" \
  -d '{"session_id": "your-session-id"}'
```

**Response:**
```json
{
  "change_log": "• Modified freight terms\n• Added new demurrage clause",
  "final_summary": "• Freight: USD 45/MT\n• Laycan: 15-20 Dec 2024"
}
```

### 4. Export Final Documents

```bash
curl -X POST "http://localhost:5000/api/export" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "your-session-id",
    "user_decisions": [
      {"temp_id": "change-uuid", "action": "accept"},
      {"temp_id": "change-uuid-2", "action": "reject"}
    ]
  }'
```

**Response:**
```json
{
  "clean_docx_url": "/api/download/session-id/clean_final_cp.docx",
  "clean_pdf_url": "/api/download/session-id/clean_final_cp.pdf",
  "redline_docx_url": "/api/download/session-id/redline_cp.docx",
  "redline_pdf_url": "/api/download/session-id/redline_cp.pdf"
}
```

### 5. Health Check

```bash
curl -X GET "http://localhost:5000/health"
```

## Project Structure

```
app/
├── main.py                 # FastAPI application entry point
├── models.py              # Pydantic data models
├── config.py              # Configuration settings
├── routers/               # API route handlers
│   ├── upload.py         # File upload endpoint
│   ├── map_changes.py    # AI mapping endpoint  
│   ├── summarize.py      # Summary generation
│   └── export.py         # Document export
├── services/             # Business logic services
│   ├── parser.py         # Document text extraction
│   ├── converters.py     # PDF/DOCX conversion
│   ├── ai_client.py      # Google Gemini integration
│   ├── merger.py         # Contract merging logic
│   └── exporter.py       # Document generation
└── utils/                # Utility functions
    ├── clause_splitter.py # Contract clause parsing
    ├── fileio.py         # File operations
    └── logging.py        # Logging configuration
```

## Document Processing Pipeline

1. **Upload**: Files uploaded and converted to DOCX if needed
2. **Parse**: Extract and structure clauses from base charter party
3. **Map**: AI analyzes fixture recap and maps terms to clauses
4. **Review**: User approves/rejects proposed changes
5. **Export**: Generate clean and redline versions in DOCX/PDF

## Conversion Methods

### PDF → DOCX (in order of preference)
1. `pdf2docx` with layout preservation
2. LibreOffice headless conversion
3. Text extraction fallback with basic DOCX creation

### DOCX → PDF (in order of preference)
1. `docx2pdf` native conversion
2. LibreOffice headless conversion  
3. ReportLab text-based PDF generation

## Error Handling

- Comprehensive logging with rotation
- Graceful fallbacks for conversion failures
- Tenacity retries for AI API calls
- Meaningful HTTP error responses
- Session-based error tracking

## AI Integration

The system uses Google Gemini for:

- **Change Mapping**: Analyzing fixture recaps and mapping terms to contract clauses
- **Summarization**: Generating change logs and business summaries

Key features:
- Retry logic with exponential backoff
- JSON schema validation
- Error recovery and fallbacks

## Security Notes

- File uploads are validated and isolated per session
- Path traversal protection in file operations
- Input sanitization for AI prompts
- Session-based temporary file storage

## Deployment

For production deployment on Replit or similar platforms:

1. Set environment variables
2. Ensure proper port binding (0.0.0.0:5000)
3. Configure logging directory permissions
4. Set up file storage persistence

## Contributing

1. Follow existing code structure and patterns
2. Add comprehensive docstrings and type hints
3. Include error handling and logging
4. Test with various document formats
5. Update README for new features

## License

[Add your license information here]
