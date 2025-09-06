@echo off
echo Installing required packages...
python -m pip install --upgrade pip
pip install streamlit matplotlib numpy typing-extensions

echo Starting Code Explainer...
streamlit run code_explainer.py 