import streamlit as st
import openai
from dotenv import load_dotenv
import os
import json

# Load environment variables
load_dotenv()

# Set OpenAI API key
openai.api_key = os.getenv("OPENAI_API_KEY")

# Supported languages
SUPPORTED_LANGUAGES = {
    "Python": "python",
    "JavaScript": "javascript",
    "Java": "java",
    "C++": "cpp",
    "C": "c",
    "C#": "csharp",
    "Ruby": "ruby",
    "PHP": "php",
    "Kotlin": "kotlin",
    "Go": "go",
    "Rust": "rust",
    "Swift": "swift",
    "TypeScript": "typescript"
}

def explain_code(code: str, language: str) -> str:
    """Generate explanation for the given code using OpenAI."""
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": f"You are a helpful code explainer. Explain the following {language} code in detail."},
                {"role": "user", "content": code}
            ],
            temperature=0.7,
            max_tokens=1000
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error generating explanation: {str(e)}"

def main():
    st.title("Code Editor & Explainer")
    
    # Language selection
    language = st.selectbox(
        "Select Programming Language",
        options=list(SUPPORTED_LANGUAGES.keys())
    )
    
    # Code editor
    code = st.text_area(
        "Enter your code here",
        height=300,
        key="code_editor"
    )
    
    # Buttons for actions
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Explain Code"):
            if code.strip():
                with st.spinner("Generating explanation..."):
                    explanation = explain_code(code, language)
                    st.markdown("### Code Explanation")
                    st.markdown(explanation)
            else:
                st.warning("Please enter some code first.")
    
    with col2:
        if st.button("Clear"):
            st.session_state.code_editor = ""

if __name__ == "__main__":
    main() 