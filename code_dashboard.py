import streamlit as st
import ast
from explain_code import CodeAnalyzer, CodeQualityMetrics, CodeQualityAnalyzer, CodeMetrics
import matplotlib.pyplot as plt
import io
import base64
from pygments import highlight
from pygments.lexers import get_lexer_by_name, guess_lexer
from pygments.formatters import HtmlFormatter
import re
import javalang
import esprima
import antlr4
from antlr4 import *
from antlr4.tree.Trees import Trees
import subprocess
import tempfile
import os
from libclang import cindex
import kotlin_parser
import cpp_parser
import ruby_parser
import php_parser

def create_metrics_chart(metrics):
    """Create a bar chart for code metrics."""
    fig, ax = plt.subplots(figsize=(10, 5))
    metrics_data = {
        'Complexity': metrics.complexity,
        'Lines of Code': metrics.lines_of_code,
        'Comment Ratio (%)': metrics.comment_ratio,
        'Maintainability': metrics.maintainability_index
    }
    
    ax.bar(metrics_data.keys(), metrics_data.values())
    plt.xticks(rotation=45)
    plt.title('Code Metrics Overview')
    
    # Convert plot to base64 string
    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight')
    buf.seek(0)
    plt.close()
    return base64.b64encode(buf.getvalue()).decode()

def detect_language(code: str) -> str:
    """Detect the programming language of the code."""
    try:
        # Try to guess the language
        lexer = guess_lexer(code)
        return lexer.name.lower()
    except:
        # Default to Python if detection fails
        return "python"

def highlight_code(code: str, language: str) -> str:
    """Apply syntax highlighting to the code."""
    try:
        lexer = get_lexer_by_name(language)
        formatter = HtmlFormatter(style='monokai', noclasses=True)
        return highlight(code, lexer, formatter)
    except:
        # Return plain text if highlighting fails
        return code

class LanguageAnalyzer:
    """Base class for language-specific analyzers."""
    
    @staticmethod
    def analyze(code: str) -> tuple[CodeQualityMetrics, str]:
        """Analyze code and return metrics and explanation."""
        raise NotImplementedError

class PythonAnalyzer(LanguageAnalyzer):
    @staticmethod
    def analyze(code: str) -> tuple[CodeQualityMetrics, str]:
        try:
            tree = ast.parse(code)
            analyzer = CodeAnalyzer()
            analyzer.visit(tree)
            
            metrics = CodeQualityMetrics()
            metrics.lines_of_code = len(code.splitlines())
            metrics.comment_lines = len([l for l in code.splitlines() if l.strip().startswith('#')])
            metrics.docstring_lines = analyzer.count_docstrings(tree)
            
            if metrics.lines_of_code > 0:
                metrics.comment_ratio = ((metrics.comment_lines + metrics.docstring_lines) / metrics.lines_of_code) * 100
                
            complexity = CodeMetrics.calculate_complexity(tree)
            metrics.complexity = complexity
            metrics.maintainability_index = CodeQualityAnalyzer.calculate_maintainability_index(
                complexity,
                metrics.lines_of_code,
                metrics.comment_ratio / 100
            )
            
            explanation = []
            if analyzer.imports:
                explanation.append("📦 Imports:")
                for imp in analyzer.imports:
                    explanation.append(f"  - {imp}")
            
            if analyzer.classes:
                explanation.append("\n🔷 Classes:")
                for cls in analyzer.classes:
                    explanation.append(f"\nClass: {cls['name']}")
                    if cls['docstring']:
                        explanation.append(f"Description: {cls['docstring'].strip()}")
                    if cls['bases']:
                        explanation.append(f"Inherits from: {', '.join(cls['bases'])}")
                    if cls['methods']:
                        explanation.append("Methods:")
                        for method in cls['methods']:
                            method_sig = f"  - {method['name']}({', '.join(method.get('args', []))})"
                            if method.get('is_async'):
                                method_sig += " [async]"
                            explanation.append(method_sig)
                            if method.get('docstring'):
                                explanation.append(f"    {method['docstring'].strip()}")
            
            if analyzer.functions:
                explanation.append("\n🔸 Functions:")
                for func in analyzer.functions:
                    func_sig = f"\nFunction: {func['name']}({', '.join(func.get('args', []))})"
                    if func.get('is_async'):
                        func_sig += " [async]"
                    explanation.append(func_sig)
                    if func.get('docstring'):
                        explanation.append(f"Description: {func['docstring'].strip()}")
            
            quality_analyzer = CodeQualityAnalyzer()
            suggestions = []
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    suggestions.extend(quality_analyzer.analyze_class(node))
                elif isinstance(node, ast.FunctionDef):
                    suggestions.extend(quality_analyzer.analyze_function(node))
            
            if suggestions:
                explanation.append("\n💡 Suggestions for improvement:")
                for suggestion in suggestions:
                    explanation.append(f"  - {suggestion}")
            
            return metrics, '\n'.join(explanation)
            
        except Exception as e:
            return None, f"❌ Error analyzing Python code: {str(e)}"

class JavaScriptAnalyzer(LanguageAnalyzer):
    @staticmethod
    def analyze(code: str) -> tuple[CodeQualityMetrics, str]:
        try:
            # Check if the code contains JSX/HTML
            is_jsx = '<' in code and '>' in code
            
            # Parse options based on code type
            parse_options = {
                'loc': True,
                'range': True,
                'jsx': is_jsx,  # Enable JSX parsing if needed
                'tolerant': True  # Be more forgiving with syntax errors
            }
            
            try:
                # First try parsing as a script
                tree = esprima.parseScript(code, parse_options)
            except:
                try:
                    # If that fails, try parsing as a module
                    tree = esprima.parseModule(code, parse_options)
                except Exception as e:
                    return None, f"❌ Error parsing JavaScript code: {str(e)}\n\nPlease ensure your code is valid JavaScript or JSX."
            
            metrics = CodeQualityMetrics()
            
            # Basic metrics
            lines = code.splitlines()
            metrics.lines_of_code = len(lines)
            
            # Count different types of comments
            comment_lines = 0
            for line in lines:
                stripped = line.strip()
                if stripped.startswith('//') or stripped.startswith('/*'):
                    comment_lines += 1
                elif '/*' in line and '*/' in line:
                    comment_lines += 1
            
            metrics.comment_lines = comment_lines
            
            if metrics.lines_of_code > 0:
                metrics.comment_ratio = (metrics.comment_lines / metrics.lines_of_code) * 100
            
            # Analyze structure
            explanation = []
            functions = []
            classes = []
            components = []  # For React/JSX components
            
            def analyze_node(node):
                if not hasattr(node, 'type'):
                    return
                
                node_type = node.type
                
                # Handle different types of functions
                if node_type in ['FunctionDeclaration', 'FunctionExpression', 'ArrowFunctionExpression']:
                    func_name = None
                    if hasattr(node, 'id') and node.id:
                        func_name = node.id.name
                    elif hasattr(node, 'key') and node.key and hasattr(node.key, 'name'):
                        func_name = node.key.name
                    
                    if func_name:
                        functions.append(func_name)
                        explanation.append(f"\nFunction: {func_name}")
                        if hasattr(node, 'params') and node.params:
                            params = []
                            for param in node.params:
                                if hasattr(param, 'name'):
                                    params.append(param.name)
                                elif hasattr(param, 'left') and hasattr(param.left, 'name'):  # For destructured params
                                    params.append(param.left.name)
                            if params:
                                explanation.append(f"Parameters: {', '.join(params)}")
                
                # Handle classes and components
                elif node_type == 'ClassDeclaration':
                    if hasattr(node, 'id') and node.id:
                        class_name = node.id.name
                        classes.append(class_name)
                        explanation.append(f"\nClass: {class_name}")
                        if hasattr(node, 'superClass') and node.superClass:
                            if hasattr(node.superClass, 'name'):
                                explanation.append(f"Extends: {node.superClass.name}")
                
                # Handle JSX/React components
                elif node_type == 'JSXElement':
                    if hasattr(node, 'openingElement') and hasattr(node.openingElement, 'name'):
                        component_name = node.openingElement.name.name
                        if component_name[0].isupper():  # React component convention
                            components.append(component_name)
                            explanation.append(f"\nComponent: {component_name}")
                
                # Handle method definitions
                elif node_type == 'MethodDefinition':
                    if hasattr(node, 'key') and node.key:
                        method_name = node.key.name if hasattr(node.key, 'name') else str(node.key)
                        explanation.append(f"\nMethod: {method_name}")
                        if hasattr(node, 'value') and hasattr(node.value, 'params'):
                            params = []
                            for param in node.value.params:
                                if hasattr(param, 'name'):
                                    params.append(param.name)
                            if params:
                                explanation.append(f"Parameters: {', '.join(params)}")
            
            def traverse(node):
                if not isinstance(node, dict) and not hasattr(node, '__dict__'):
                    return
                
                analyze_node(node)
                
                # Handle different node types
                if isinstance(node, dict):
                    for key, value in node.items():
                        if isinstance(value, (dict, list)):
                            traverse(value)
                else:
                    for attr in dir(node):
                        if not attr.startswith('_'):
                            value = getattr(node, attr)
                            if isinstance(value, (dict, list)):
                                traverse(value)
                            elif hasattr(value, '__dict__'):
                                traverse(value)
            
            # Start traversal from the program body
            if hasattr(tree, 'body'):
                for node in tree.body:
                    traverse(node)
            
            metrics.function_count = len(functions)
            metrics.class_count = len(classes)
            
            # Calculate complexity (simplified)
            metrics.complexity = len(functions) + len(classes) + len(components)
            metrics.maintainability_index = max(0, 100 - (metrics.complexity * 2))
            
            # Add summary
            if explanation:
                explanation.insert(0, "📝 Code Structure Analysis:")
                if is_jsx:
                    explanation.insert(1, "🔷 JSX/React Code Detected")
                explanation.append(f"\n📊 Summary:")
                explanation.append(f"- Total Functions: {metrics.function_count}")
                explanation.append(f"- Total Classes: {metrics.class_count}")
                if components:
                    explanation.append(f"- Total Components: {len(components)}")
                explanation.append(f"- Lines of Code: {metrics.lines_of_code}")
                explanation.append(f"- Comment Ratio: {metrics.comment_ratio:.1f}%")
            
            return metrics, '\n'.join(explanation)
            
        except Exception as e:
            return None, f"❌ Error analyzing JavaScript code: {str(e)}\n\nPlease ensure your code is valid JavaScript or JSX and try again."

class JavaAnalyzer(LanguageAnalyzer):
    @staticmethod
    def analyze(code: str) -> tuple[CodeQualityMetrics, str]:
        try:
            tree = javalang.parse.parse(code)
            metrics = CodeQualityMetrics()
            
            # Basic metrics
            lines = code.splitlines()
            metrics.lines_of_code = len(lines)
            metrics.comment_lines = len([l for l in lines if re.match(r'^\s*//', l) or re.match(r'^\s*/\*', l)])
            
            if metrics.lines_of_code > 0:
                metrics.comment_ratio = (metrics.comment_lines / metrics.lines_of_code) * 100
            
            # Analyze structure
            explanation = []
            methods = []
            classes = []
            
            for path, node in tree:
                if isinstance(node, javalang.tree.ClassDeclaration):
                    classes.append(node.name)
                    explanation.append(f"\nClass: {node.name}")
                    if node.extends:
                        explanation.append(f"Extends: {node.extends.name}")
                    if node.implements:
                        explanation.append(f"Implements: {', '.join(i.name for i in node.implements)}")
                elif isinstance(node, javalang.tree.MethodDeclaration):
                    methods.append(node.name)
                    explanation.append(f"\nMethod: {node.name}")
                    if node.parameters:
                        explanation.append(f"Parameters: {', '.join(p.type.name + ' ' + p.name for p in node.parameters)}")
                    if node.return_type:
                        explanation.append(f"Returns: {node.return_type.name}")
            
            metrics.function_count = len(methods)
            metrics.class_count = len(classes)
            
            # Calculate complexity (simplified)
            metrics.complexity = len(methods) + len(classes)
            metrics.maintainability_index = 100 - (metrics.complexity * 2)
            
            return metrics, '\n'.join(explanation)
            
        except Exception as e:
            return None, f"❌ Error analyzing Java code: {str(e)}"

class CAnalyzer(LanguageAnalyzer):
    @staticmethod
    def analyze(code: str) -> tuple[CodeQualityMetrics, str]:
        try:
            metrics = CodeQualityMetrics()
            explanation = []
            
            # Basic metrics
            lines = code.splitlines()
            metrics.lines_of_code = len(lines)
            
            # Count comments
            metrics.comment_lines = len([l for l in lines if re.match(r'^\s*//', l) or re.match(r'^\s*/\*', l)])
            
            if metrics.lines_of_code > 0:
                metrics.comment_ratio = (metrics.comment_lines / metrics.lines_of_code) * 100
            
            # Find functions using regex
            function_pattern = r'\b\w+\s+\w+\s*\([^)]*\)\s*{'
            functions = re.finditer(function_pattern, code)
            function_list = []
            
            for match in functions:
                func = match.group().strip().split('(')[0].strip()
                if func not in function_list:
                    function_list.append(func)
                    explanation.append(f"\nFunction: {func}")
            
            # Find structs using regex
            struct_pattern = r'struct\s+(\w+)\s*{'
            structs = re.finditer(struct_pattern, code)
            struct_list = []
            
            for match in structs:
                struct_name = match.group(1)
                if struct_name not in struct_list:
                    struct_list.append(struct_name)
                    explanation.append(f"\nStruct: {struct_name}")
            
            # Find includes
            include_pattern = r'#include\s*[<"]([^>"]+)[>"]'
            includes = re.finditer(include_pattern, code)
            include_list = []
            
            for match in includes:
                include = match.group(1)
                include_list.append(include)
            
            if include_list:
                explanation.insert(0, "\nIncludes:")
                for inc in include_list:
                    explanation.append(f"  - {inc}")
            
            metrics.function_count = len(function_list)
            metrics.class_count = len(struct_list)  # Using class_count for structs
            
            # Calculate complexity (simplified)
            metrics.complexity = len(function_list) + len(struct_list)
            metrics.maintainability_index = max(0, 100 - (metrics.complexity * 2))
            
            # Add summary
            if explanation:
                explanation.insert(0, "📝 C Code Analysis:")
                explanation.append(f"\n📊 Summary:")
                explanation.append(f"- Total Functions: {metrics.function_count}")
                explanation.append(f"- Total Structs: {metrics.class_count}")
                explanation.append(f"- Lines of Code: {metrics.lines_of_code}")
                explanation.append(f"- Comment Ratio: {metrics.comment_ratio:.1f}%")
            
            return metrics, '\n'.join(explanation)
            
        except Exception as e:
            return None, f"❌ Error analyzing C code: {str(e)}"

class KotlinAnalyzer(LanguageAnalyzer):
    @staticmethod
    def analyze(code: str) -> tuple[CodeQualityMetrics, str]:
        try:
            tree = kotlin_parser.parse_kotlin_code(code)
            metrics = CodeQualityMetrics()
            explanation = []
            functions = []
            classes = []
            
            # Basic metrics
            lines = code.splitlines()
            metrics.lines_of_code = len(lines)
            metrics.comment_lines = len([l for l in lines if re.match(r'^\s*//', l) or re.match(r'^\s*/\*', l)])
            
            if metrics.lines_of_code > 0:
                metrics.comment_ratio = (metrics.comment_lines / metrics.lines_of_code) * 100
            
            # Analyze the AST
            for node in tree.children:
                if node.type == 'function':
                    functions.append(node.name)
                    explanation.append(f"\nFunction: {node.name}")
                    if node.parameters:
                        explanation.append(f"Parameters: {', '.join(node.parameters)}")
                    if node.return_type:
                        explanation.append(f"Returns: {node.return_type}")
                
                elif node.type == 'class':
                    classes.append(node.name)
                    explanation.append(f"\nClass: {node.name}")
                    if node.super_types:
                        explanation.append(f"Extends: {', '.join(node.super_types)}")
            
            metrics.function_count = len(functions)
            metrics.class_count = len(classes)
            
            # Calculate complexity
            metrics.complexity = len(functions) + len(classes)
            metrics.maintainability_index = max(0, 100 - (metrics.complexity * 2))
            
            # Add summary
            if explanation:
                explanation.insert(0, "📝 Kotlin Code Analysis:")
                explanation.append(f"\n📊 Summary:")
                explanation.append(f"- Total Functions: {metrics.function_count}")
                explanation.append(f"- Total Classes: {metrics.class_count}")
                explanation.append(f"- Lines of Code: {metrics.lines_of_code}")
                explanation.append(f"- Comment Ratio: {metrics.comment_ratio:.1f}%")
            
            return metrics, '\n'.join(explanation)
            
        except Exception as e:
            return None, f"❌ Error analyzing Kotlin code: {str(e)}"

class CppAnalyzer(LanguageAnalyzer):
    @staticmethod
    def analyze(code: str) -> tuple[CodeQualityMetrics, str]:
        try:
            tree = cpp_parser.parse_cpp_code(code)
            metrics = CodeQualityMetrics()
            explanation = []
            functions = []
            classes = []
            
            # Basic metrics
            lines = code.splitlines()
            metrics.lines_of_code = len(lines)
            metrics.comment_lines = len([l for l in lines if re.match(r'^\s*//', l) or re.match(r'^\s*/\*', l)])
            
            if metrics.lines_of_code > 0:
                metrics.comment_ratio = (metrics.comment_lines / metrics.lines_of_code) * 100
            
            # Analyze the AST
            for node in tree.children:
                if node.type == 'function':
                    functions.append(node.name)
                    explanation.append(f"\nFunction: {node.name}")
                    if node.parameters:
                        explanation.append(f"Parameters: {', '.join(node.parameters)}")
                    if node.return_type:
                        explanation.append(f"Returns: {node.return_type}")
                
                elif node.type == 'class':
                    classes.append(node.name)
                    explanation.append(f"\nClass: {node.name}")
                    if node.base_classes:
                        explanation.append(f"Base Classes: {', '.join(node.base_classes)}")
            
            metrics.function_count = len(functions)
            metrics.class_count = len(classes)
            
            # Calculate complexity
            metrics.complexity = len(functions) + len(classes)
            metrics.maintainability_index = max(0, 100 - (metrics.complexity * 2))
            
            # Add summary
            if explanation:
                explanation.insert(0, "📝 C++ Code Analysis:")
                explanation.append(f"\n📊 Summary:")
                explanation.append(f"- Total Functions: {metrics.function_count}")
                explanation.append(f"- Total Classes: {metrics.class_count}")
                explanation.append(f"- Lines of Code: {metrics.lines_of_code}")
                explanation.append(f"- Comment Ratio: {metrics.comment_ratio:.1f}%")
            
            return metrics, '\n'.join(explanation)
            
        except Exception as e:
            return None, f"❌ Error analyzing C++ code: {str(e)}"

class RubyAnalyzer(LanguageAnalyzer):
    @staticmethod
    def analyze(code: str) -> tuple[CodeQualityMetrics, str]:
        try:
            tree = ruby_parser.parse_ruby_code(code)
            metrics = CodeQualityMetrics()
            explanation = []
            methods = []
            classes = []
            
            # Basic metrics
            lines = code.splitlines()
            metrics.lines_of_code = len(lines)
            metrics.comment_lines = len([l for l in lines if l.strip().startswith('#')])
            
            if metrics.lines_of_code > 0:
                metrics.comment_ratio = (metrics.comment_lines / metrics.lines_of_code) * 100
            
            # Analyze the AST
            for node in tree.children:
                if node.type == 'def':
                    methods.append(node.name)
                    explanation.append(f"\nMethod: {node.name}")
                    if node.parameters:
                        explanation.append(f"Parameters: {', '.join(node.parameters)}")
                
                elif node.type == 'class':
                    classes.append(node.name)
                    explanation.append(f"\nClass: {node.name}")
                    if node.superclass:
                        explanation.append(f"Superclass: {node.superclass}")
            
            metrics.function_count = len(methods)
            metrics.class_count = len(classes)
            
            # Calculate complexity
            metrics.complexity = len(methods) + len(classes)
            metrics.maintainability_index = max(0, 100 - (metrics.complexity * 2))
            
            # Add summary
            if explanation:
                explanation.insert(0, "📝 Ruby Code Analysis:")
                explanation.append(f"\n📊 Summary:")
                explanation.append(f"- Total Methods: {metrics.function_count}")
                explanation.append(f"- Total Classes: {metrics.class_count}")
                explanation.append(f"- Lines of Code: {metrics.lines_of_code}")
                explanation.append(f"- Comment Ratio: {metrics.comment_ratio:.1f}%")
            
            return metrics, '\n'.join(explanation)
            
        except Exception as e:
            return None, f"❌ Error analyzing Ruby code: {str(e)}"

class PHPAnalyzer(LanguageAnalyzer):
    @staticmethod
    def analyze(code: str) -> tuple[CodeQualityMetrics, str]:
        try:
            tree = php_parser.parse_php_code(code)
            metrics = CodeQualityMetrics()
            explanation = []
            functions = []
            classes = []
            
            # Basic metrics
            lines = code.splitlines()
            metrics.lines_of_code = len(lines)
            metrics.comment_lines = len([l for l in lines if re.match(r'^\s*//', l) or re.match(r'^\s*/\*', l)])
            
            if metrics.lines_of_code > 0:
                metrics.comment_ratio = (metrics.comment_lines / metrics.lines_of_code) * 100
            
            # Analyze the AST
            for node in tree.children:
                if node.type == 'function':
                    functions.append(node.name)
                    explanation.append(f"\nFunction: {node.name}")
                    if node.parameters:
                        explanation.append(f"Parameters: {', '.join(node.parameters)}")
                    if node.return_type:
                        explanation.append(f"Returns: {node.return_type}")
                
                elif node.type == 'class':
                    classes.append(node.name)
                    explanation.append(f"\nClass: {node.name}")
                    if node.extends:
                        explanation.append(f"Extends: {node.extends}")
                    if node.implements:
                        explanation.append(f"Implements: {', '.join(node.implements)}")
            
            metrics.function_count = len(functions)
            metrics.class_count = len(classes)
            
            # Calculate complexity
            metrics.complexity = len(functions) + len(classes)
            metrics.maintainability_index = max(0, 100 - (metrics.complexity * 2))
            
            # Add summary
            if explanation:
                explanation.insert(0, "📝 PHP Code Analysis:")
                explanation.append(f"\n📊 Summary:")
                explanation.append(f"- Total Functions: {metrics.function_count}")
                explanation.append(f"- Total Classes: {metrics.class_count}")
                explanation.append(f"- Lines of Code: {metrics.lines_of_code}")
                explanation.append(f"- Comment Ratio: {metrics.comment_ratio:.1f}%")
            
            return metrics, '\n'.join(explanation)
            
        except Exception as e:
            return None, f"❌ Error analyzing PHP code: {str(e)}"

def analyze_code(code: str, language: str) -> tuple[CodeQualityMetrics, str]:
    """Analyze code based on the selected language."""
    analyzers = {
        'python': PythonAnalyzer,
        'javascript': JavaScriptAnalyzer,
        'java': JavaAnalyzer,
        'c': CAnalyzer,
        'kotlin': KotlinAnalyzer,
        'cpp': CppAnalyzer,
        'ruby': RubyAnalyzer,
        'php': PHPAnalyzer
    }
    
    if language in analyzers:
        return analyzers[language].analyze(code)
    else:
        # Basic analysis for unsupported languages
        metrics = CodeQualityMetrics()
        lines = code.splitlines()
        metrics.lines_of_code = len(lines)
        metrics.comment_lines = len([l for l in lines if re.match(r'^\s*//', l) or re.match(r'^\s*/\*', l)])
        
        if metrics.lines_of_code > 0:
            metrics.comment_ratio = (metrics.comment_lines / metrics.lines_of_code) * 100
        
        return metrics, "⚠️ Basic analysis only. Detailed analysis is available for Python, JavaScript, Java, C, Kotlin, C++, Ruby, and PHP."

def main():
    st.set_page_config(
        page_title="Code Analyzer Dashboard",
        page_icon="🔍",
        layout="wide"
    )
    
    st.title("🔍 Code Analyzer Dashboard")
    st.markdown("""
    Enter your code below to get an analysis and explanation.
    The dashboard supports multiple programming languages with detailed analysis.
    """)
    
    # Language selection
    language = st.selectbox(
        "Select Programming Language:",
        ["python", "javascript", "java", "c", "cpp", "ruby", "php", "go", "rust", "swift", "kotlin"],
        index=0,
        help="Select the programming language of your code"
    )
    
    # Code input
    code = st.text_area(
        "Enter your code:",
        height=300,
        placeholder=f"# Enter your {language} code here...",
        help=f"Paste your {language} code here for analysis"
    )
    
    if code:
        st.markdown("---")
        
        # Display code with syntax highlighting
        st.subheader("📝 Your Code")
        st.markdown(f'<div style="background-color: #272822; padding: 10px; border-radius: 5px;">{highlight_code(code, language)}</div>', unsafe_allow_html=True)
        
        # Analyze code
        metrics, explanation = analyze_code(code, language)
        
        if metrics:
            # Create two columns for metrics and visualization
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("📊 Code Metrics")
                st.metric("Lines of Code", metrics.lines_of_code)
                st.metric("Comment Ratio", f"{metrics.comment_ratio:.1f}%")
                if metrics.complexity > 0:
                    st.metric("Complexity", f"{metrics.complexity:.1f}")
                if metrics.maintainability_index > 0:
                    st.metric("Maintainability Index", f"{metrics.maintainability_index:.1f}/100")
                if metrics.function_count > 0:
                    st.metric("Functions/Methods", metrics.function_count)
                if metrics.class_count > 0:
                    st.metric("Classes", metrics.class_count)
            
            with col2:
                st.subheader("📈 Metrics Visualization")
                chart = create_metrics_chart(metrics)
                st.image(f"data:image/png;base64,{chart}", use_column_width=True)
        
        # Show code explanation
        st.markdown("---")
        st.subheader("📝 Code Explanation")
        st.markdown(explanation)

if __name__ == "__main__":
    main() 