# SBTI Data Chatbot - GenAI Case Study

A GenAI-powered chatbot that answers natural language questions about Science Based Targets initiative (SBTI) company data using Large Language Models and automated data analysis.

## 📋 Project Overview

This project implements an intelligent chatbot system that:
- Accepts natural language questions about SBTI target-setting data
- Routes each question into either a dataset query or a direct application answer
- Uses Google Gemini LLM to generate pandas code for data queries
- Executes queries automatically against the dataset with AST-based parsing
- Returns both structured results and grounded natural-language answers

**Built for**: Deloitte GenAI Recruiting Case Challenge  
**Technologies**: FastAPI, Streamlit, Pandas, Google Gemini API  
**Author**: Sajad Saeedinaeeni

## 💼 Business Value & Use Cases

### Value Proposition
This GenAI-powered solution democratizes data analysis by allowing **non-technical users** to extract insights from complex SBTI datasets using natural language. No SQL or programming knowledge required.

### Real-World Applications

**1. Corporate Sustainability Teams**
- Quickly analyze competitor commitments and sector trends
- Track regional progress on net-zero targets
- Generate ad-hoc reports without waiting for data analysts

**2. Investment & ESG Analysts**
- Assess company climate commitments at scale
- Compare sector performance on sustainability metrics
- Identify investment opportunities aligned with climate goals

**3. Policy Makers & Researchers**
- Understand global trends in corporate climate action
- Identify gaps in regional or sector-specific commitments
- Support evidence-based policy recommendations

**4. Management Consulting**
- Rapid client benchmarking against industry standards
- Data-driven insights for sustainability strategy
- Automated report generation for client presentations

### Key Benefits
- ⚡ **Speed**: Get answers in seconds vs. hours of manual analysis
- 🎯 **Accuracy**: Data-grounded responses (no AI hallucinations)
- 💡 **Accessibility**: Anyone can query complex data using plain language
- 🔄 **Scalability**: Same approach works with any tabular dataset
- 📊 **Transparency**: See the exact code generated for each answer

## 🏗️ Architecture

The system consists of 4 main components:

1. **Frontend** (Streamlit): User interface for asking questions
2. **Backend** (FastAPI): REST API handling requests and LLM integration
3. **Data Layer** (Pandas): In-memory DataFrame from Excel file
4. **LLM Layer** (Gemini): Code generation for structured queries

For detailed architecture, see [ARCHITECTURE.md](ARCHITECTURE.md)

## 📁 Project Structure

```
GenAI Case/
├── .github/               # Copilot instructions, prompts, skills, and agents
├── backend/
│   ├── main.py              # FastAPI application
│   ├── .env.example         # Environment template
│   └── .env                 # Environment variables (not in git)
├── frontend/
│   └── app.py               # Streamlit application
├── requirements.txt         # Shared project dependencies
├── target-dashboard.xlsx   # SBTI dataset
├── ARCHITECTURE.md         # Detailed system architecture
├── AGENTIC_ENHANCEMENTS.md # Agent-oriented roadmap and future ideas
├── BUSINESS_CASE.md        # Business framing and value proposition
├── PROJECT_SUMMARY.md      # Delivery summary
├── SUBMISSION_CHECKLIST.md # Submission-oriented validation checklist
└── README.md              # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.13 or higher
- Google Gemini API key ([Get one here](https://aistudio.google.com/apikey))
- Windows (tested), macOS, or Linux

### Installation

1. **Clone or download this repository**

2. **Create and activate virtual environment**:
```powershell
# Windows PowerShell
python -m venv .venv
.venv\Scripts\Activate.ps1

# Linux/Mac
python3 -m venv .venv
source .venv/bin/activate
```


3. **Install dependencies**:
```powershell
pip install -r requirements.txt
```

4. **Configure environment variables**:

Copy `backend/.env.example` to `backend/.env`, then set your API key:
```
GEMINI_API_KEY=your_api_key_here
```

Replace `your_api_key_here` with your actual Gemini API key.

### Running the Application

You need to run **both** the backend and frontend in separate terminals:

#### Terminal 1: Start Backend
```powershell
# Activate virtual environment first
.venv\Scripts\Activate.ps1

# Start FastAPI backend
python -m uvicorn backend.main:app --reload
```

Backend will be available at: http://127.0.0.1:8000

#### Terminal 2: Start Frontend
```powershell
# Activate virtual environment first
.venv\Scripts\Activate.ps1

# Start Streamlit frontend
streamlit run frontend/app.py
```

Frontend will open automatically in your browser at: http://localhost:8501

## 📊 Usage

### Through Web Interface (Streamlit)

1. Open http://localhost:8501 in your browser
2. Type your question in the input field (e.g., "How many companies have set a net-zero target?")
3. Click "Ask" button
4. View the natural-language answer, structured result, and generated code when applicable
5. Scroll down to see a preview of the dataset

### Example Questions

**From Case Study PDF:**
- "How many companies have set a net-zero target, and what is the distribution of these targets across different sectors and regions?"
- "Which sectors have the highest number of companies with set targets, and what are the common target types within these sectors?"
- "How do the commitment types and deadlines vary across different regions, and what might this indicate about regional approaches to CO2 reduction?"

**Additional Examples:**
- "How many companies are in the dataset?"
- "List the top 5 sectors by number of companies"
- "What is the most common commitment type?"
- "Show me companies from Germany with net-zero targets"

### Through API (Direct Backend Access)

You can also query the backend directly:

```powershell
# Get column names
Invoke-WebRequest -Uri "http://127.0.0.1:8000/columns" -UseBasicParsing

# Get data preview
Invoke-WebRequest -Uri "http://127.0.0.1:8000/preview" -UseBasicParsing

# Ask a question
Invoke-WebRequest -Uri "http://127.0.0.1:8000/ask?question=How many companies" -Method POST -UseBasicParsing
```

## 🔧 API Reference

### Endpoints

#### `GET /columns`
Returns list of all column names in the dataset.

**Response**:
```json
{
  "columns": ["Company Name", "ISIN", "LEI", "Location", "Region", "Sector", ...]
}
```

#### `GET /preview`
Returns first 10 rows of the dataset.

**Response**: Array of records (JSON objects)

#### `POST /ask`
Processes natural language question and returns answer.

**Parameters**:
- `question` (query param): Your natural language question

**Response**:
```json
{
  "answer": 1234,
  "answer_text": "There are 1,234 companies with net-zero targets in the dataset.",
  "code_executed": "df[df['Commitment Type'] == 'Net-Zero'].shape[0]",
  "response_mode": "data_query"
}
```

Possible `response_mode` values:
- `data_query`: the backend queried the dataset and returned both structured and natural-language output
- `direct_answer`: the backend answered directly from app context without querying the dataset
- `unsupported`: the request could not be answered from the dataset or current app context

## 🛠️ Technology Stack

### Backend
- **FastAPI** 0.136.1 - Modern web framework for building APIs
- **Uvicorn** 0.46.0 - ASGI server
- **Pandas** 3.0.2 - Data manipulation and analysis
- **Openpyxl** 3.1.5 - Excel file reading
- **google-generativeai** 0.8.6 - Google Gemini API client
- **python-dotenv** - Environment variable management

### Frontend
- **Streamlit** 1.57.0 - Web UI framework
- **Requests** - HTTP client for API communication

### LLM
- **Google Gemini 2.5 Flash** - Code generation and natural language understanding

## 📈 How It Works

1. **User asks a question** in natural language via the Streamlit UI
2. **Frontend sends the question** to the FastAPI backend via POST request
3. **Backend prepares context**:
  - Dataset columns
  - Sample rows
  - The user question
4. **Backend asks Gemini for a response plan**
5. **Gemini classifies the request** as one of:
  - `data_query`
  - `direct_answer`
  - `unsupported`
6. **If the mode is `data_query`**, Gemini returns executable pandas code
7. **Backend executes the generated code** using AST-based parsing with a restricted namespace
8. **If execution fails once**, the backend requests one repaired version of the code and retries
9. **Backend serializes the computed result** into JSON-friendly output
10. **Backend asks Gemini to synthesize a grounded plain-language answer** from the structured result
11. **Frontend displays** the explanation first, then the structured result and generated code if present

### Example Flow

```
User: "How many companies have net-zero targets?"
         ↓
Gemini route: data_query
         ↓
Gemini code: df[df['Commitment Type'] == 'Net-Zero'].shape[0]
         ↓
Execution: 1,234
         ↓
User sees: "There are 1,234 companies with net-zero targets in the dataset."
         ↓
Structured result: 1234
```

## 🔒 Security Notes

### Current Implementation
- API key stored in `.env` file (excluded from git)
- A `backend/.env.example` template is included for setup
- Code execution uses AST-based parsing with a restricted namespace (`df`, `pd`, `np`)
- The backend supports direct-answer flows that do not require dataset queries
- One automatic repair pass is attempted if generated code fails
- CORS enabled for localhost

### Before Production
1. ✅ Use secure secrets management (Azure Key Vault, AWS Secrets Manager)
2. ⚠️ Current AST-based execution is safer than raw `eval()`, but it should still be replaced or isolated with a stronger sandbox for production
3. ✅ Add authentication and authorization
4. ✅ Implement rate limiting
5. ✅ Add input validation and sanitization
6. ✅ Use HTTPS
7. ✅ Add logging and monitoring

## 🐛 Troubleshooting

### Backend won't start
- Make sure virtual environment is activated
- Check that all dependencies are installed: `pip install -r requirements.txt`
- Verify `.env` file exists in `backend/` directory with valid API key

### Frontend can't connect to backend
- Ensure backend is running on port 8000
- Check backend terminal for errors
- Try accessing http://127.0.0.1:8000/docs to verify backend is up

### "Quota exceeded" error
- Gemini API free tier has rate limits
- Wait a few minutes and try again
- Consider upgrading to paid tier for production use

### "Module not found" errors
- Activate virtual environment: `.venv\Scripts\Activate.ps1`
- Reinstall dependencies: `pip install -r requirements.txt`

### Question returns error
- Check backend terminal for detailed error message
- Verify dataset is loaded correctly (check `/preview` endpoint)
- Try simpler questions first to test connectivity

## 📝 Development Notes

### Testing
The system has been tested with:
- ✅ Column retrieval
- ✅ Data preview
- ✅ Question routing (`data_query`, `direct_answer`, `unsupported`)
- ✅ Question answering with LLM code generation
- ✅ AST-based code execution and result formatting
- ✅ One-pass repair retry for failed generated code
- ✅ Error handling

### Known Limitations
1. **API Rate Limits**: Free tier Gemini API has limited quota
2. **Execution Safety**: AST-based execution is improved, but production use still needs sandboxing and stricter controls
3. **LLM Dependency**: Query quality depends on model planning, code generation, and repair quality
4. **No Query History**: Each question is independent
5. **Static Data**: Data is loaded once at startup from Excel file

### Future Enhancements
- [ ] Add query history and context
- [ ] Implement data visualization (charts/graphs)
- [ ] Add export functionality (CSV, Excel)
- [ ] Support multiple datasets
- [ ] Add user authentication
- [ ] Implement caching for common queries
- [ ] Deploy to cloud platform

## 📚 Documentation

- [ARCHITECTURE.md](ARCHITECTURE.md) - Detailed system architecture and design decisions
- [AGENTIC_ENHANCEMENTS.md](AGENTIC_ENHANCEMENTS.md) - Agentic roadmap and future enhancement ideas
- [BUSINESS_CASE.md](BUSINESS_CASE.md) - Business framing, value, and use cases
- [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - Concise project summary and status
- [SUBMISSION_CHECKLIST.md](SUBMISSION_CHECKLIST.md) - Delivery and submission review checklist
- [.github/README.md](.github/README.md) - Repo-level Copilot instructions, prompts, skills, and agents
- [API Documentation](http://127.0.0.1:8000/docs) - Interactive API docs (when backend is running)

## 🤝 Case Study Context

This project was developed for the Deloitte GenAI recruiting case challenge with the following requirements:

✅ **Natural Language Question Answering**: Users can ask questions in plain English  
✅ **LLM Integration**: Uses Google Gemini for intelligent code generation  
✅ **Structured Query Generation**: LLM generates pandas code, backend executes it and returns structured output  
✅ **Lightweight Frontend**: Streamlit provides simple, clean UI  
✅ **System Architecture**: Comprehensive documentation of design and components  
✅ **Data Grounding**: All answers come directly from SBTI dataset, no hallucinations  

## 📞 Contact

**Sajad Saeedinaeeni**  
Developed for Deloitte GenAI Case Study  
May 2026

---

## 📋 Submission Checklist

Before submission:
- [ ] Remove API key from `.env` file
- [x] Include `.env.example` template
- [ ] Verify all code is clean and documented
- [ ] Test all endpoints
- [ ] Review ARCHITECTURE.md
- [ ] Package files for submission

## License

This project is for educational and recruitment purposes.
