"""
SBTI Data Chatbot - Backend API
FastAPI application that serves as the backend for a GenAI-powered chatbot
that answers questions about SBTI (Science Based Targets initiative) company data.

Author: Sajad Saeedinaeeni
Date: April 2026
For: Deloitte GenAI Recruiting Case Challenge
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import numpy as np
import os
import json
import ast
import google.generativeai as genai
from dotenv import load_dotenv

# Initialize FastAPI application
app = FastAPI()

# Configure CORS to allow frontend (Streamlit) to communicate with backend
# In production, replace "*" with specific frontend domain
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"],  # Allow all headers
)


# Load environment variables from .env file
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

# Load SBTI dataset from Excel file on application startup
# This loads the data once into memory for fast querying
data_path = os.path.join(os.path.dirname(__file__), '..', 'target-dashboard.xlsx')
df = pd.read_excel(data_path)



# Configure Google Gemini API with API key from environment
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)


def strip_markdown_fences(text: str) -> str:
    """
    Remove common markdown code fences from LLM responses.
    """
    cleaned = text.strip()

    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[1] if "\n" in cleaned else cleaned[3:]
    if cleaned.endswith("```"):
        cleaned = cleaned[:-3]

    return cleaned.strip()


def generate_response_plan(question: str, schema: list[str], sample: list[dict]):
    """
    Ask the LLM to decide whether the question needs a dataset query or a direct answer.

    Returns:
        dict: A JSON-like plan with mode, code, and/or direct answer text.
    """
    prompt = f"""You are a routing assistant for an SBTI dataset chatbot.

You must return exactly one JSON object and nothing else.

Context:
- The chatbot has access to a pandas DataFrame called df containing SBTI company data
- Available columns: {schema}
- Sample data (first 3 rows): {sample}
- The chatbot can answer app-behavior questions directly without querying data
- The chatbot should not invent facts that are not in the dataset or the provided app context

User question:
{question}

Return a JSON object with this schema:
{{
  "mode": "data_query" | "direct_answer" | "unsupported",
  "code": string or null,
  "answer_text": string or null
}}

Rules:
1. Use "data_query" when the question should be answered by querying df, including mixed questions where data should be queried first and interpretation can happen later
2. Use "direct_answer" when the question is about the application's behavior, architecture, limitations, or usage and does not require querying df
3. Use "unsupported" when the question cannot be answered from the dataset or app context
4. For "data_query", set "code" to executable Python pandas code only, with no markdown and no explanation
5. For "data_query", the last line must evaluate to the final result
6. For "data_query", if the answer cannot be derived from df, use mode "unsupported" instead of fake code
7. For "direct_answer" and "unsupported", set "code" to null and provide a concise user-facing answer in "answer_text"
8. Never include markdown fences
9. Never include extra keys
10. For ranking or grouped results, prefer dictionaries that preserve labels

Examples:
{{"mode":"data_query","code":"df['Sector'].value_counts().head(5).to_dict()","answer_text":null}}
{{"mode":"direct_answer","code":null,"answer_text":"This app generates pandas code from your question, executes it on the SBTI dataset, and then summarizes the result in plain language."}}
{{"mode":"unsupported","code":null,"answer_text":"That question cannot be answered from the available dataset or the current application context."}}
"""

    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)
    raw_plan = strip_markdown_fences(response.text)

    json_start = raw_plan.find("{")
    json_end = raw_plan.rfind("}")
    if json_start == -1 or json_end == -1:
        raise ValueError("The model did not return a valid JSON response plan.")

    plan = json.loads(raw_plan[json_start:json_end + 1])
    mode = plan.get("mode")

    if mode not in {"data_query", "direct_answer", "unsupported"}:
        raise ValueError("The model returned an unsupported response mode.")

    if mode == "data_query" and not plan.get("code"):
        raise ValueError("The model selected data_query mode without executable code.")

    return plan


def extract_executable_code(llm_output: str) -> tuple[str, list[str]]:
    """
    Clean the LLM output and extract executable Python code lines.

    Args:
        llm_output (str): Raw LLM response text

    Returns:
        tuple[str, list[str]]: Cleaned code block and executable code lines
    """
    code = strip_markdown_fences(llm_output)

    if code.startswith('python'):
        code = code[6:].strip()

    code_lines = [
        line for line in code.split('\n')
        if line.strip() and not line.strip().startswith('#')
    ]

    return code, code_lines


def repair_generated_code(question: str, original_code: str, error_message: str) -> str:
    """
    Ask the LLM for a corrected version of previously generated pandas code.
    """
    prompt = f"""You are fixing Python pandas code for an SBTI dataset chatbot.

User question:
{question}

Previously generated code:
{original_code}

Observed error:
{error_message}

Return corrected executable Python code only.

Rules:
1. Use only the preloaded variables df, pd, and np
2. Return only executable Python code, with no markdown and no explanation
3. The last expression must evaluate to the final result
4. Prefer dictionaries for grouped outputs so region or sector labels are preserved
5. Keep the code simple and vectorized
6. Do not use external knowledge or external data
"""

    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)
    return strip_markdown_fences(response.text)


def execute_generated_code(code: str):
    """
    Execute generated pandas code against the dataset.

    Args:
        code (str): Executable Python code

    Returns:
        Any: Result of the last expression
    """
    namespace = {"df": df, "pd": pd, "np": np}
    parsed = ast.parse(code, mode="exec")

    if not parsed.body:
        raise ValueError("No executable code was provided.")

    last_node = parsed.body[-1]

    if isinstance(last_node, ast.Expr):
        setup_module = ast.Module(body=parsed.body[:-1], type_ignores=[])
        if setup_module.body:
            exec(compile(setup_module, filename="<generated_code>", mode="exec"), namespace)

        expression = ast.Expression(body=last_node.value)
        return eval(compile(expression, filename="<generated_code>", mode="eval"), namespace)

    exec(compile(parsed, filename="<generated_code>", mode="exec"), namespace)
    return None


def make_json_serializable(obj):
    """
    Convert pandas and numpy objects into JSON-serializable Python objects.
    """
    if isinstance(obj, pd.DataFrame):
        safe_df = obj.astype(object).where(pd.notna(obj), None)
        return make_json_serializable(safe_df.to_dict(orient="records"))
    elif isinstance(obj, pd.Series):
        safe_series = obj.astype(object).where(pd.notna(obj), None)
        return make_json_serializable(safe_series.to_dict())
    elif isinstance(obj, dict):
        return {str(k): make_json_serializable(v) for k, v in obj.items()}
    elif isinstance(obj, (list, tuple)):
        return [make_json_serializable(item) for item in obj]
    elif isinstance(obj, (np.integer, np.floating)):
        return obj.item()
    elif isinstance(obj, np.bool_):
        return bool(obj)
    elif obj is pd.NaT or (isinstance(obj, float) and pd.isna(obj)):
        return None
    elif hasattr(obj, "isoformat"):
        return obj.isoformat()
    elif isinstance(obj, (int, float, str, bool, type(None))):
        return obj
    else:
        return str(obj)


def prepare_result_context(answer_data) -> str:
    """
    Prepare a compact JSON string for the second LLM call.
    """
    result_json = json.dumps(answer_data, ensure_ascii=False, indent=2)
    max_chars = 12000
    if len(result_json) > max_chars:
        result_json = result_json[:max_chars] + "\n...truncated for brevity..."
    return result_json


def synthesize_answer(question: str, executed_code: str, answer_data):
    """
    Ask the LLM to explain the structured result in plain language.

    The model must stay grounded in the computed result and use cautious wording
    for any interpretation.
    """
    result_context = prepare_result_context(answer_data)
    prompt = f"""You are a careful business data analyst.

You are given:
1. The user's original question
2. The pandas code that was executed successfully
3. The structured JSON result returned from that code

User question:
{question}

Executed pandas code:
{executed_code}

Structured JSON result:
{result_context}

Instructions:
1. Answer the user's question in plain English using ONLY the structured JSON result above
2. Start with the factual findings from the data
3. If the user asks for meaning, implication, or indication, provide a brief interpretation grounded in the result
4. Use cautious wording for interpretation, such as "may suggest", "could indicate", or "appears to"
5. If the result is insufficient for the interpretive part, explicitly say that the available data is not enough to support a strong conclusion
6. Do not mention information that does not appear in the JSON result
7. Keep the response concise: 4-8 sentences maximum
8. Return plain text only, no markdown, no bullet points, no JSON
"""

    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)
    return response.text.strip()

@app.get("/columns")
def get_columns():
    """
    Get list of all column names in the dataset.
    
    Returns:
        dict: Dictionary with "columns" key containing list of column names
    """
    return {"columns": df.columns.tolist()}

@app.get("/preview")
def preview():
    """
    Get preview of the dataset (first 10 rows).
    
    Returns:
        list: List of dictionaries, each representing a row in the dataset
    """
    # Replace NaN values with None for JSON compatibility
    preview_df = df.head(10).fillna("")
    return preview_df.to_dict(orient="records")


@app.post("/ask")
def ask_question(question: str):
    """
    Process natural language question using LLM and return answer.
    
    This endpoint:
    1. Takes a natural language question from the user
    2. Sends it to Google Gemini LLM with dataset context
    3. Gemini generates pandas code to answer the question
    4. Executes the code against the dataset
    5. Returns the result
    
    Args:
        question (str): Natural language question about the data
        
    Returns:
        dict: Contains "answer" (the result), "code_executed" (pandas code that was run),
              and optionally "error" if something went wrong
              
    Example:
        POST /ask?question=How many companies are in the dataset
        Response: {"answer": "1234", "code_executed": "len(df)"}
    """
    try:
        # Prepare dataset context for the LLM
        schema = df.columns.tolist()
        sample = df.head(3).to_dict(orient="records")

        plan = generate_response_plan(question, schema, sample)
        response_mode = plan["mode"]

        if response_mode != "data_query":
            return {
                "answer": None,
                "answer_text": plan.get("answer_text"),
                "code_executed": None,
                "response_mode": response_mode,
            }

        llm_output = plan["code"].strip()

        code, code_lines = extract_executable_code(llm_output)
        if not code_lines:
            raise ValueError("The model did not return executable code.")

        try:
            result = execute_generated_code(code)
        except Exception as execution_error:
            repaired_output = repair_generated_code(question, code, str(execution_error))
            repaired_code, repaired_code_lines = extract_executable_code(repaired_output)

            if not repaired_code_lines:
                raise ValueError("The model returned invalid repaired code.") from execution_error

            code = repaired_code
            code_lines = repaired_code_lines
            result = execute_generated_code(code)

        answer = make_json_serializable(result)
        executed_code = code

        try:
            answer_text = synthesize_answer(question, executed_code, answer)
        except Exception as synthesis_error:
            answer_text = (
                "The data query completed successfully, but the follow-up interpretation step "
                f"failed: {str(synthesis_error)}"
            )

        return {
            "answer": answer,
            "answer_text": answer_text,
            "code_executed": executed_code,
            "response_mode": response_mode,
        }
    
    except Exception as e:
        # Return error information for debugging
        return {
            "answer": f"Error processing question: {str(e)}", 
            "error": str(e), 
            "llm_output": llm_output if 'llm_output' in locals() else "N/A",
            "extracted_code": code if 'code' in locals() else "N/A"
        }
