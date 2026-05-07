"""
SBTI Data Chatbot - Frontend Interface
Streamlit application that provides a user-friendly web interface
for asking natural language questions about SBTI company data.

Author: Sajad Saeedinaeeni
Date: April 2026
For: Deloitte GenAI Recruiting Case Challenge
"""

import streamlit as st
import requests

# Backend API URL (FastAPI server)
API_URL = "http://127.0.0.1:8000"

# Page configuration
st.title("SBTI GenAI Chatbot & Report Generator")
st.write("Ask natural language questions about Science Based Targets initiative company data")

# Question input section
st.header("Ask a question about the data")
st.write("Examples: 'How many companies have set a net-zero target?', 'Which sectors have the most companies?'")

question = st.text_input("Your question:", placeholder="Type your question here...")

# Ask button - sends question to backend and displays answer
if st.button("Ask") and question:
    with st.spinner("Processing your question..."):
        try:
            # Send POST request to backend /ask endpoint
            response = requests.post(f"{API_URL}/ask", params={"question": question})
            
            if response.ok:
                data = response.json()
                answer = data.get("answer")
                
                # Display the answer
                st.success("Answer:")
                if "answer_text" in data and data["answer_text"]:
                    st.write(data["answer_text"])
                else:
                    st.info("No natural-language explanation was returned.")

                if answer is not None:
                    st.subheader("Structured result")

                    # Format answer based on type
                    if isinstance(answer, dict):
                        # Display dict/JSON in formatted way
                        st.json(answer)
                    elif isinstance(answer, list) and len(answer) > 0 and isinstance(answer[0], dict):
                        # Display list of dicts as table
                        st.dataframe(answer)
                    else:
                        # Display simple text
                        st.write(answer)
                else:
                    st.info("No structured dataset result was needed for this question.")
                
                # Show the code that was executed (for transparency)
                if data.get("code_executed"):
                    with st.expander("View generated code"):
                        st.code(data["code_executed"], language="python")
                
                # Show any errors if present
                if "error" in data:
                    st.warning(f"Note: {data['error']}")
            else:
                st.error("Error from backend API. Make sure the backend is running.")
        except requests.exceptions.ConnectionError:
            st.error("Cannot connect to backend. Make sure the FastAPI server is running on http://127.0.0.1:8000")
        except Exception as e:
            st.error(f"Unexpected error: {str(e)}")

# Data preview section
st.header("Preview Data")
st.write("View a sample of the dataset to understand available information")

if st.button("Show Data Preview"):
    with st.spinner("Loading data preview..."):
        try:
            # Get data preview from backend
            response = requests.get(f"{API_URL}/preview")
            
            if response.ok:
                # Display data in interactive table
                st.dataframe(response.json())
            else:
                st.error("Error loading data preview.")
        except requests.exceptions.ConnectionError:
            st.error("Cannot connect to backend. Make sure the FastAPI server is running on http://127.0.0.1:8000")
        except Exception as e:
            st.error(f"Unexpected error: {str(e)}")

# Footer with instructions
st.markdown("---")
st.markdown("""
### How to use:
1. **Ask a question** in natural language in the text box above
2. Click **Ask** to get an answer
3. View the **generated code** to see how the answer was computed
4. Check **Data Preview** to see what data is available

### Technical Details:
- Backend uses Google Gemini LLM to generate pandas code
- Code is executed automatically against the SBTI dataset
- All answers are grounded in the actual data (no hallucinations)
""")
