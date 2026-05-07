# System Architecture

## Overview
This is a GenAI-powered chatbot system that answers natural language questions about SBTI (Science Based Targets initiative) company data. The system uses Large Language Models (LLMs) to classify the user's intent, generate structured pandas queries when needed, execute them against the dataset, and synthesize grounded plain-language answers from the computed results.

## Architecture Diagram

```
┌─────────────────┐
│   User Browser  │
│   (Frontend)    │
└────────┬────────┘
         │ HTTP Requests
         │ (Port 8501)
         ▼
┌─────────────────────────┐
│   Streamlit Frontend    │
│  - User Interface       │
│  - Question Input       │
│  - Data Preview         │
└────────┬────────────────┘
         │ REST API Calls
         │ (HTTP Port 8000)
         ▼
┌─────────────────────────┐
│   FastAPI Backend       │
│  - /columns endpoint    │
│  - /preview endpoint    │
│  - /ask endpoint        │
│  - Question Routing     │
│  - Code Execution       │
│  - Answer Synthesis     │
└────────┬────────────────┘
         │
         ├──────────────────┐
         │                  │
         ▼                  ▼
┌──────────────┐   ┌───────────────────┐
│ Data Layer   │   │   LLM Layer       │
│ (pandas)     │   │  (Gemini API)     │
│              │   │                   │
│ - Excel File │   │ - Code Generation │
│ - DataFrame  │   │ - Intent Routing  │
│ - JSON Output│   │ - Code Repair     │
└──────────────┘   │ - Answer Synthesis│
                   └───────────────────┘
```

## Component Details

### 1. Frontend (Streamlit)
**Technology**: Streamlit 1.57.0
**Port**: 8501
**Responsibilities**:
- Provide user-friendly web interface
- Accept natural language questions from users
- Display query results in readable format
- Show data preview for context
- Handle communication with backend API

**Key Features**:
- Simple question input field
- "Ask" button to submit queries
- Data preview section showing first 10 rows
- Response display area

**Files**:
- `frontend/app.py` - Main Streamlit application
- `requirements.txt` - Shared Python dependencies for frontend and backend

### 2. Backend (FastAPI)
**Technology**: FastAPI 0.136.1 with Uvicorn 0.46.0
**Port**: 8000
**Responsibilities**:
- Load and manage SBTI dataset
- Expose REST API endpoints
- Route questions into data-query vs direct-answer paths
- Integrate with Gemini LLM for code generation and answer synthesis
- Execute pandas queries and serialize results safely
- Retry one automatic code repair pass if generated code fails
- Return structured and natural-language responses

**API Endpoints**:

#### GET `/columns`
Returns list of all columns in the dataset.

**Response**:
```json
{
  "columns": ["Company Name", "ISIN", "LEI", "Location", ...]
}
```

#### GET `/preview`
Returns first 10 rows of the dataset as JSON.

**Response**:
```json
[
  {"Company Name": "Example Corp", "Sector": "Technology", ...},
  ...
]
```

#### POST `/ask?question=<question>`
Processes natural language question and returns answer.

**Parameters**:
- `question` (query parameter): User's natural language question

**Process**:
1. Receives question from user
2. Sends question + data schema to Gemini LLM for response planning
3. LLM classifies the request as `data_query`, `direct_answer`, or `unsupported`
4. If `data_query`, LLM generates pandas code to answer the question
5. Backend executes code against the DataFrame
6. If execution fails, backend requests one repaired version of the code and retries
7. Backend serializes the result to JSON-compatible output
8. Backend sends question + code + JSON result to the LLM for grounded answer synthesis
9. Returns result to user

**Response**:
```json
{
  "answer": 42,
  "answer_text": "There are 42 unique companies in the dataset.",
  "code_executed": "df['Company Name'].nunique()",
  "response_mode": "data_query"
}
```

**Files**:
- `backend/main.py` - FastAPI application with all endpoints
- `backend/.env` - Environment variables (API keys)
- `requirements.txt` - Shared Python dependencies for frontend and backend

### 3. Data Layer
**Technology**: Pandas 3.0.2 + Openpyxl 3.1.5
**Data Source**: `target-dashboard.xlsx`

**Responsibilities**:
- Load Excel data into pandas DataFrame
- Provide in-memory data storage
- Execute pandas queries efficiently
- Format results for API responses

**Data Schema** (example columns):
- Company Name
- ISIN
- LEI
- Location
- Region
- Sector
- Organization Type
- Action
- Commitment Type
- Commitment Deadline
- Status
- And more...

### 4. LLM Layer (Gemini API)
**Technology**: Google Gemini 2.5 Flash
**API**: google-generativeai 0.8.6

**Responsibilities**:
- Interpret natural language questions
- Classify questions into query, direct-answer, or unsupported paths
- Generate executable pandas code when querying is required
- Repair failing generated code once when possible
- Synthesize grounded plain-language answers from structured JSON results
- Understand data context and schema

**How It Works**:
1. Backend sends prompt to Gemini with:
  - Dataset column names
  - Sample data (first 3 rows)
  - User's question
2. Gemini first decides whether the question needs a dataset query or a direct text answer
3. For `data_query` questions, Gemini generates appropriate pandas code (e.g., `df['Sector'].value_counts()`)
4. Backend extracts and executes the code using parsed Python execution logic
5. If the code fails, Gemini is asked once to repair it
6. Backend converts the result into JSON-serializable output
7. Gemini receives the original question, executed code, and structured result to generate a grounded natural-language answer
8. Backend returns both the structured result and the synthesized explanation

**Example Flow**:
```
User: "How many companies have set a net-zero target?"
↓
Gemini routes request: data_query
↓
Gemini generates: df[df['Commitment Type'] == 'Net-Zero'].shape[0]
↓
Backend executes code
↓
Structured result: 1,234
↓
Gemini synthesizes: "There are 1,234 companies with net-zero targets in the dataset."
```

## Data Flow

### Question Answering Flow
1. **User Input**: User types question in Streamlit UI
2. **Frontend → Backend**: Streamlit sends POST request to `/ask` endpoint
3. **Context Preparation**: Backend prepares data schema and sample
4. **Routing Request**: Backend sends question + context to Gemini API
5. **Intent Classification**: Gemini returns `data_query`, `direct_answer`, or `unsupported`
6. **Direct Path**: For `direct_answer` or `unsupported`, backend returns text without querying the dataset
7. **Code Generation**: For `data_query`, Gemini returns pandas code
8. **Code Execution**: Backend parses and executes the generated code
9. **Repair Retry**: If execution fails, backend asks Gemini for one corrected version and retries once
10. **Result Formatting**: Backend formats result (DataFrame/Series/value to JSON)
11. **Grounded Synthesis**: Backend sends the JSON result back to Gemini to produce `answer_text`
12. **Backend → Frontend**: Backend returns JSON response including `answer`, `answer_text`, and `response_mode`
13. **Display**: Streamlit displays the explanation, structured result, and executed code if present

### Error Handling
- API errors are caught and returned with error messages
- Code execution errors trigger one automatic repair attempt before failing
- Code execution errors show both error and model output for debugging if recovery fails
- Quota exceeded errors are handled gracefully
- Questions that do not require dataset access can return text-only responses with no structured result
- Invalid responses are surfaced for analysis

## Security Considerations

### Current Implementation
- **API Key**: Stored in `.env` file (should be removed before submission)
- **Code Execution**: Uses parsed Python execution with restricted namespace (`df`, `pd`, `np`) and evaluates the final expression when present
- **CORS**: Enabled for localhost frontend access

### Production Recommendations
1. Use environment variables from secure vault
2. Implement input sanitization
3. Replace model-generated code execution with a safer sandboxed execution strategy
4. Add authentication/authorization
5. Implement rate limiting
6. Add request validation
7. Use HTTPS in production

## Deployment Architecture

### Development (Current)
```
Local Machine:
- Backend: http://127.0.0.1:8000
- Frontend: http://localhost:8501
- Data: Local Excel file
```

### Production (Recommended)
```
Cloud Platform (e.g., Azure, AWS, GCP):
- Frontend: Streamlit Cloud or Container Service
- Backend: Container Service (Azure App Service, AWS ECS, Google Cloud Run)
- Data: Cloud Storage (Azure Blob, S3) or Database (PostgreSQL, MongoDB)
- LLM: Gemini API (with production API key)
- Secrets: Key Vault / Secrets Manager
```

## Performance Considerations

### Current Capabilities
- **Response Time**: 2-5 seconds per question (depends on LLM API latency)
- **Dataset Size**: Handles medium datasets efficiently (tested with 10k+ rows)
- **Concurrent Users**: Limited by FastAPI/Uvicorn configuration

### Optimization Opportunities
1. **Caching**: Cache common queries and LLM responses
2. **Database**: Move from Excel to PostgreSQL for larger datasets
3. **Async Processing**: Implement async/await for LLM calls
4. **Load Balancing**: Deploy multiple backend instances
5. **CDN**: Serve frontend assets via CDN

## Technology Stack Summary

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| Frontend | Streamlit | 1.57.0 | Web UI framework |
| Backend | FastAPI | 0.136.1 | REST API framework |
| Server | Uvicorn | 0.46.0 | ASGI server |
| Data Processing | Pandas | 3.0.2 | DataFrame operations |
| Excel Reading | Openpyxl | 3.1.5 | Excel file parsing |
| LLM | Google Gemini | 2.5 Flash | Code generation |
| LLM SDK | google-generativeai | 0.8.6 | Routing, code generation, repair, synthesis |
| Environment | Python | 3.13 | Runtime |
| Config | python-dotenv | - | Environment variables |
| HTTP Client | Requests | - | Frontend-Backend comm |

## Future Enhancements

1. **Multi-turn Conversations**: Remember context across questions
2. **Visualization**: Generate charts/graphs for answers
3. **Export**: Allow downloading results as CSV/Excel
4. **Authentication**: Add user login and access control
5. **Advanced Queries**: Support JOIN operations across multiple datasets
6. **Query History**: Save and recall previous questions
7. **Feedback Loop**: Allow users to rate answers for model improvement
8. **Real-time Data**: Connect to live data sources instead of static Excel files
