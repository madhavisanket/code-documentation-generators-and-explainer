# Code Explainer

A powerful code analysis tool that provides detailed explanations and visualizations of your code.

## Features

- Multi-language support (Python, JavaScript, Java, C++, C, Ruby, PHP, Go)
- Detailed code metrics and analysis
- Visualizations of code complexity and structure
- Code style and best practices checking
- Security and performance issue detection
- Comprehensive improvement suggestions

## Requirements

- Python 3.8 or higher
- Windows 10 or higher
- 4GB RAM minimum
- 500MB free disk space

## Installation & Usage

1. Make sure you have Python 3.8 or higher installed
2. Download all the files from this repository
3. Double-click `run_code_explainer.bat` to start the application
   - This will automatically install required packages
   - The application will open in your default web browser
4. In the application:
   - Select your programming language from the dropdown
   - Paste your code into the editor
   - Click "Analyze Code" to generate the analysis
   - Review the detailed report with metrics, visualizations, and suggestions

## Manual Installation

If you prefer to install manually:

1. Open a terminal in the project directory
2. Create a virtual environment (optional but recommended):
   ```
   python -m venv venv
   venv\Scripts\activate
   ```
3. Install the requirements:
   ```
   pip install streamlit matplotlib numpy typing-extensions
   ```
4. Run the application:
   ```
   streamlit run code_explainer.py
   ```

## License

MIT License 