import streamlit as st
import ast
import re
from typing import List, Dict, Any
import inspect
import os
from datetime import datetime
from collections import defaultdict
import matplotlib.pyplot as plt
import numpy as np
import base64
from io import BytesIO
import markdown
import json
import docutils.core
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from login import login_page

class DocumentationGenerator:
    def __init__(self, analysis: Dict[str, Any], language: str):
        self.analysis = analysis
        self.language = language
        self.doc_formats = {
            'markdown': self._generate_markdown_doc,
            'html': self._generate_html_doc,
            'json': self._generate_json_doc,
            'rst': self._generate_rst_doc,
            'pdf': self._generate_pdf_doc
        }
        self.templates = {
            'standard': self._standard_template,
            'detailed': self._detailed_template,
            'minimal': self._minimal_template
        }
    
    def generate_documentation(self, format_type: str = 'markdown', template: str = 'standard') -> str:
        """Generate documentation in the specified format using the chosen template."""
        if format_type not in self.doc_formats:
            raise ValueError(f"Unsupported format: {format_type}")
        if template not in self.templates:
            raise ValueError(f"Unsupported template: {template}")
        return self.doc_formats[format_type](template)
    
    def _standard_template(self) -> Dict[str, Any]:
        """Standard documentation template."""
        return {
            'sections': [
                'overview',
                'metrics',
                'dependencies',
                'classes',
                'functions',
                'code_quality'
            ]
        }
    
    def _detailed_template(self) -> Dict[str, Any]:
        """Detailed documentation template with additional sections."""
        return {
            'sections': [
                'overview',
                'metrics',
                'dependencies',
                'classes',
                'functions',
                'code_quality',
                'examples',
                'error_handling',
                'performance',
                'testing'
            ]
        }
    
    def _minimal_template(self) -> Dict[str, Any]:
        """Minimal documentation template."""
        return {
            'sections': [
                'overview',
                'metrics',
                'functions'
            ]
        }
    
    def _generate_markdown_doc(self, template: str) -> str:
        """Generate markdown documentation."""
        doc = []
        template_sections = self.templates[template]()['sections']
        
        if 'overview' in template_sections:
            doc.append("# Code Documentation")
            doc.append(f"\nGenerated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            doc.append(f"\nLanguage: {self.language}")
        
        if 'metrics' in template_sections:
            doc.append("\n## Code Metrics")
            metrics = self.analysis['metrics']
            doc.append(f"- **Lines of Code**: {metrics['lines_of_code']}")
            doc.append(f"- **Comment Ratio**: {metrics['comment_ratio']:.1f}%")
            doc.append(f"- **Function Count**: {len(self.analysis['functions'])}")
            doc.append(f"- **Class Count**: {len(self.analysis['classes'])}")
            doc.append(f"- **Maintainability Index**: {metrics['maintainability_index']:.1f}")
        
        if 'dependencies' in template_sections and self.analysis['imports']:
            doc.append("\n## Dependencies")
            for imp in self.analysis['imports']:
                doc.append(f"- `{imp}`")
        
        if 'classes' in template_sections and self.analysis['classes']:
            doc.append("\n## Classes")
            for cls in self.analysis['classes']:
                doc.append(f"\n### {cls['name']}")
                if 'docstring' in cls:
                    doc.append(f"\n{cls['docstring']}")
                if 'inheritance' in cls and cls['inheritance']:
                    doc.append(f"\nInherits from: {', '.join(cls['inheritance'])}")
                if 'methods' in cls:
                    doc.append("\n#### Methods")
                    for method in cls['methods']:
                        doc.append(f"- `{method}`")
        
        if 'functions' in template_sections and self.analysis['functions']:
            doc.append("\n## Functions")
            for func in self.analysis['functions']:
                doc.append(f"\n### `{func['name']}`")
                if 'docstring' in func:
                    doc.append(f"\n{func['docstring']}")
                if 'args' in func:
                    doc.append("\n#### Parameters")
                    for arg in func['args']:
                        doc.append(f"- `{arg}`")
                doc.append(f"\n**Complexity**: {func['complexity']}")
                doc.append(f"**Lines**: {func['lines']}")
        
        if 'code_quality' in template_sections:
            doc.append("\n## Code Quality")
            metrics = self.analysis['metrics']
            
            if metrics['code_smells']:
                doc.append("\n### Code Smells")
                for smell in metrics['code_smells']:
                    doc.append(f"- {smell}")
            
            if metrics['best_practices']:
                doc.append("\n### Best Practices")
                for category, issues in metrics['best_practices'].items():
                    if issues:
                        doc.append(f"\n#### {category.replace('_', ' ').title()}")
                        for issue in issues:
                            doc.append(f"- {issue}")
        
        if 'examples' in template_sections:
            doc.append("\n## Code Examples")
            doc.append("\n### Function Usage")
            for func in self.analysis['functions']:
                doc.append(f"\n#### {func['name']}")
                doc.append("```python")
                doc.append(f"# Example usage of {func['name']}")
                if 'args' in func:
                    args = ', '.join(func['args'])
                    doc.append(f"result = {func['name']}({args})")
                doc.append("```")
        
        if 'error_handling' in template_sections:
            doc.append("\n## Error Handling")
            doc.append("\n### Common Exceptions")
            doc.append("The code handles the following exceptions:")
            doc.append("- ValueError: When input parameters are invalid")
            doc.append("- TypeError: When type mismatches occur")
            doc.append("- RuntimeError: For unexpected runtime conditions")
        
        if 'performance' in template_sections:
            doc.append("\n## Performance Considerations")
            doc.append("\n### Time Complexity")
            doc.append("The following functions have notable time complexity:")
            for func in self.analysis['functions']:
                if func['complexity'] > 5:
                    doc.append(f"- {func['name']}: O(n) complexity")
        
        if 'testing' in template_sections:
            doc.append("\n## Testing Guidelines")
            doc.append("\n### Unit Tests")
            doc.append("Each function should have corresponding unit tests:")
            for func in self.analysis['functions']:
                doc.append(f"\n#### Testing {func['name']}")
                doc.append("```python")
                doc.append(f"def test_{func['name']}():")
                doc.append("    # Test cases here")
                doc.append("    pass")
                doc.append("```")
        
        return "\n".join(doc)
    
    def _generate_html_doc(self, template: str) -> str:
        """Generate HTML documentation."""
        markdown_content = self._generate_markdown_doc(template)
        return markdown.markdown(markdown_content)
    
    def _generate_json_doc(self, template: str) -> str:
        """Generate JSON documentation."""
        return json.dumps(self.analysis, indent=2)
    
    def _generate_rst_doc(self, template: str) -> str:
        """Generate RST documentation."""
        doc = []
        template_sections = self.templates[template]()['sections']
        
        if 'overview' in template_sections:
            doc.append("Code Documentation")
            doc.append("=================")
            doc.append(f"\nGenerated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            doc.append(f"\nLanguage: {self.language}")
        
        if 'metrics' in template_sections:
            doc.append("\nCode Metrics")
            doc.append("------------")
            metrics = self.analysis['metrics']
            doc.append(f"- Lines of Code: {metrics['lines_of_code']}")
            doc.append(f"- Comment Ratio: {metrics['comment_ratio']:.1f}%")
            doc.append(f"- Function Count: {len(self.analysis['functions'])}")
            doc.append(f"- Class Count: {len(self.analysis['classes'])}")
            doc.append(f"- Maintainability Index: {metrics['maintainability_index']:.1f}")
        
        if 'functions' in template_sections and self.analysis['functions']:
            doc.append("\nFunctions")
            doc.append("---------")
            for func in self.analysis['functions']:
                doc.append(f"\n{func['name']}")
                doc.append("~" * len(func['name']))
                if 'docstring' in func:
                    doc.append(f"\n{func['docstring']}")
                if 'args' in func:
                    doc.append("\nParameters")
                    doc.append("^^^^^^^^^^")
                    for arg in func['args']:
                        doc.append(f"- {arg}")
                doc.append(f"\nComplexity: {func['complexity']}")
                doc.append(f"Lines: {func['lines']}")
        
        return "\n".join(doc)
    
    def _generate_pdf_doc(self, template: str) -> str:
        """Generate PDF documentation from markdown content."""
        # First generate markdown content
        markdown_content = self._generate_markdown_doc(template)
        
        # Create a BytesIO buffer for the PDF
        buffer = BytesIO()
        
        # Create the PDF document
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []
        
        # Add title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30
        )
        story.append(Paragraph("Code Documentation", title_style))
        
        # Add generation info
        story.append(Paragraph(
            f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            styles['Normal']
        ))
        story.append(Paragraph(f"Language: {self.language}", styles['Normal']))
        story.append(Spacer(1, 12))
        
        # Process markdown content
        for line in markdown_content.split('\n'):
            if line.strip():
                if line.startswith('#'):
                    # Handle headings
                    level = len(line.split()[0])
                    style = styles[f'Heading{level}']
                    text = line.lstrip('#').strip()
                    story.append(Paragraph(text, style))
                elif line.startswith('- '):
                    # Handle bullet points
                    story.append(Paragraph(line, styles['Normal']))
                elif line.startswith('```'):
                    # Handle code blocks
                    story.append(Paragraph(line, styles['Code']))
                else:
                    # Handle regular text
                    story.append(Paragraph(line, styles['Normal']))
                story.append(Spacer(1, 6))
        
        # Build the PDF
        doc.build(story)
        
        # Get the PDF data
        pdf_data = buffer.getvalue()
        buffer.close()
        
        # Return the PDF data as a base64 string
        return base64.b64encode(pdf_data).decode('utf-8')

class CodeAnalyzer:
    def __init__(self, code: str, language: str):
        self.code = code
        self.language = language
        self.analysis = {
            'functions': [],
            'classes': [],
            'imports': [],
            'variables': [],
            'comments': [],
            'complexity': 0,
            'metrics': {
                'lines_of_code': 0,
                'comment_ratio': 0,
                'function_count': 0,
                'class_count': 0,
                'average_complexity': 0,
                'duplicate_code': [],
                'naming_violations': [],
                'maintainability_index': 0,
                'code_smells': [],
                'security_issues': [],
                'performance_issues': [],
                'test_coverage': 0,
                'dependency_analysis': {
                    'direct_dependencies': [],
                    'transitive_dependencies': [],
                    'unused_imports': []
                },
                'code_style': {
                    'indentation_issues': [],
                    'line_length_issues': [],
                    'whitespace_issues': []
                },
                'best_practices': {
                    'missing_docstrings': [],
                    'inconsistent_returns': [],
                    'unused_variables': [],
                    'magic_numbers': []
                }
            },
            'visualizations': {},
            'suggestions': []
        }
    
    def analyze_code(self) -> Dict[str, Any]:
        """Analyze code based on language."""
        try:
            # Initialize default values for all required keys
            self.analysis = {
                'functions': [],
                'classes': [],
                'imports': [],
                'variables': [],
                'comments': [],
                'complexity': 0,
                'metrics': {
                    'lines_of_code': 0,
                    'comment_ratio': 0,
                    'function_count': 0,
                    'class_count': 0,
                    'average_complexity': 0,
                    'duplicate_code': [],
                    'naming_violations': [],
                    'maintainability_index': 0,
                    'code_smells': [],
                    'security_issues': [],
                    'performance_issues': [],
                    'test_coverage': 0,
                    'dependency_analysis': {
                        'direct_dependencies': [],
                        'transitive_dependencies': [],
                        'unused_imports': []
                    },
                    'code_style': {
                        'indentation_issues': [],
                        'line_length_issues': [],
                        'whitespace_issues': []
                    },
                    'best_practices': {
                        'missing_docstrings': [],
                        'inconsistent_returns': [],
                        'unused_variables': [],
                        'magic_numbers': []
                    }
                },
                'visualizations': {},
                'suggestions': []
            }
            
            # Calculate basic metrics
            self._calculate_basic_metrics()
            
            # Language-specific analysis
            lang = self.language.lower()
            if lang == 'python':
                return self.analyze_python()
            elif lang == 'javascript':
                return self.analyze_javascript()
            elif lang == 'java':
                return self.analyze_java()
            elif lang in ['cpp', 'c++']:
                return self.analyze_cpp()
            elif lang == 'ruby':
                return self.analyze_ruby()
            elif lang == 'php':
                return self.analyze_php()
            elif lang == 'go':
                return self.analyze_go()
            else:
                return {'error': f'Unsupported language: {self.language}'}
        except Exception as e:
            print(f"Error in analyze_code: {str(e)}")
            return {'error': str(e)}
    
    def _calculate_basic_metrics(self):
        """Calculate basic code metrics."""
        lines = self.code.split('\n')
        self.analysis['metrics']['lines_of_code'] = len(lines)
        
        # Count comments
        comment_lines = sum(1 for line in lines if line.strip().startswith(('#', '//', '/*', '*', '*/')))
        self.analysis['metrics']['comment_ratio'] = (comment_lines / len(lines)) * 100 if lines else 0
        
        # Calculate maintainability index
        self._calculate_maintainability_index()
        
        # Check for code smells
        self._detect_code_smells()
        
        # Check for security issues
        self._check_security_issues()
        
        # Check for performance issues
        self._check_performance_issues()
        
        # Analyze dependencies
        self._analyze_dependencies()
        
        # Check for duplicate code
        self._detect_duplicate_code()
        
        # Check naming conventions
        self._check_naming_conventions()
    
    def _calculate_maintainability_index(self):
        """Calculate maintainability index using Halstead metrics."""
        try:
            if self.language == 'python':
                tree = ast.parse(self.code)
                operators = defaultdict(int)
                operands = defaultdict(int)
                
                for node in ast.walk(tree):
                    if isinstance(node, (ast.BinOp, ast.UnaryOp, ast.Compare, ast.BoolOp)):
                        operators[type(node).__name__] += 1
                    elif isinstance(node, ast.Name):
                        operands[node.id] += 1
                    elif isinstance(node, ast.Constant):
                        operands[str(node.value)] += 1
                
                n1 = len(operators)  # Number of distinct operators
                n2 = len(operands)   # Number of distinct operands
                N1 = sum(operators.values())  # Total number of operators
                N2 = sum(operands.values())   # Total number of operands
                
                # Calculate Halstead metrics
                vocabulary = n1 + n2
                length = N1 + N2
                volume = length * (vocabulary and (vocabulary.bit_length() or 1))
                
                # Calculate maintainability index (simplified version)
                self.analysis['metrics']['maintainability_index'] = max(0, min(100, 
                    171 - 5.2 * (volume ** 0.5) - 0.23 * self.analysis['metrics']['average_complexity'] - 
                    16.2 * (self.analysis['metrics']['lines_of_code'] ** 0.5)))
        except Exception as e:
            self.analysis['metrics']['maintainability_index'] = 0
    
    def _detect_code_smells(self):
        """Detect common code smells."""
        if self.language == 'python':
            try:
                tree = ast.parse(self.code)
                
                # Check for long functions
                for node in ast.walk(tree):
                    if isinstance(node, ast.FunctionDef):
                        if len(node.body) > 20:  # More than 20 lines
                            self.analysis['metrics']['code_smells'].append(
                                f"Long function detected: {node.name} ({len(node.body)} lines)"
                            )
                
                # Check for too many parameters
                for node in ast.walk(tree):
                    if isinstance(node, ast.FunctionDef):
                        if len(node.args.args) > 5:  # More than 5 parameters
                            self.analysis['metrics']['code_smells'].append(
                                f"Too many parameters in function: {node.name} ({len(node.args.args)} parameters)"
                            )
                
                # Check for nested loops
                for node in ast.walk(tree):
                    if isinstance(node, (ast.For, ast.While)):
                        for child in ast.walk(node):
                            if isinstance(child, (ast.For, ast.While)) and child != node:
                                self.analysis['metrics']['code_smells'].append(
                                    "Nested loops detected, consider refactoring"
                                )
                
                # Check for magic numbers
                for node in ast.walk(tree):
                    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
                        if node.value not in (0, 1, -1):  # Common values
                            self.analysis['metrics']['code_smells'].append(
                                f"Magic number detected: {node.value}"
                            )
            except Exception as e:
                pass
    
    def _check_security_issues(self):
        """Check for common security issues."""
        if self.language == 'python':
            try:
                # Check for eval usage
                if 'eval(' in self.code:
                    self.analysis['metrics']['security_issues'].append(
                        "Use of eval() detected - potential security risk"
                    )
                
                # Check for exec usage
                if 'exec(' in self.code:
                    self.analysis['metrics']['security_issues'].append(
                        "Use of exec() detected - potential security risk"
                    )
                
                # Check for hardcoded credentials
                credential_patterns = [
                    r'password\s*=\s*[\'"][^\'"]+[\'"]',
                    r'api_key\s*=\s*[\'"][^\'"]+[\'"]',
                    r'secret\s*=\s*[\'"][^\'"]+[\'"]'
                ]
                for pattern in credential_patterns:
                    if re.search(pattern, self.code):
                        self.analysis['metrics']['security_issues'].append(
                            "Hardcoded credentials detected - potential security risk"
                        )
            except Exception as e:
                pass
    
    def _check_performance_issues(self):
        """Check for common performance issues."""
        if self.language == 'python':
            try:
                # Check for string concatenation in loops
                if re.search(r'for\s+.*\s+in\s+.*:\s*.*\s*\+=\s*[\'"]', self.code):
                    self.analysis['metrics']['performance_issues'].append(
                        "String concatenation in loop detected - consider using join()"
                    )
                
                # Check for list comprehension vs map/filter
                if re.search(r'list\(map\(.*\)\)', self.code):
                    self.analysis['metrics']['performance_issues'].append(
                        "Using list(map()) detected - consider using list comprehension"
                    )
                
                # Check for unnecessary list creation
                if re.search(r'list\(range\(.*\)\)', self.code):
                    self.analysis['metrics']['performance_issues'].append(
                        "Unnecessary list creation detected - consider using range() directly"
                    )
            except Exception as e:
                pass
    
    def _analyze_dependencies(self):
        """Analyze code dependencies."""
        if self.language == 'python':
            try:
                tree = ast.parse(self.code)
                imports = set()
                used_names = set()
                
                # Collect imports
                for node in ast.walk(tree):
                    if isinstance(node, ast.Import):
                        for name in node.names:
                            imports.add(name.name)
                    elif isinstance(node, ast.ImportFrom):
                        imports.add(node.module)
                
                # Collect used names
                for node in ast.walk(tree):
                    if isinstance(node, ast.Name):
                        used_names.add(node.id)
                
                # Find unused imports
                self.analysis['metrics']['dependency_analysis']['unused_imports'] = [
                    imp for imp in imports if imp not in used_names
                ]
                
                # Find direct dependencies
                self.analysis['metrics']['dependency_analysis']['direct_dependencies'] = list(imports)
            except Exception as e:
                pass
    
    def _detect_duplicate_code(self):
        """Detect duplicate code blocks."""
        lines = self.code.split('\n')
        block_size = 5  # Minimum size of duplicate block
        blocks = {}
        
        for i in range(len(lines) - block_size + 1):
            block = '\n'.join(lines[i:i + block_size])
            if block in blocks:
                blocks[block].append(i)
            else:
                blocks[block] = [i]
        
        for block, positions in blocks.items():
            if len(positions) > 1:
                self.analysis['metrics']['duplicate_code'].append({
                    'block': block,
                    'positions': positions
                })
    
    def _check_naming_conventions(self):
        """Check for naming convention violations."""
        if self.language == 'python':
            # Check for snake_case in Python
            for line in self.code.split('\n'):
                if 'def ' in line or 'class ' in line:
                    name = line.split('(')[0].split()[-1]
                    if not re.match(r'^[a-z][a-z0-9_]*$', name):
                        self.analysis['metrics']['naming_violations'].append(
                            f"Function/class '{name}' should use snake_case"
                        )
        elif self.language in ['java', 'javascript', 'cpp', 'c']:
            # Check for camelCase in Java/JavaScript/C/C++
            for line in self.code.split('\n'):
                if 'function ' in line or 'class ' in line:
                    name = line.split('(')[0].split()[-1]
                    if not re.match(r'^[a-z][a-zA-Z0-9]*$', name):
                        self.analysis['metrics']['naming_violations'].append(
                            f"Function/class '{name}' should use camelCase"
                        )
    
    def analyze_python(self) -> Dict[str, Any]:
        """Analyze Python code using AST."""
        try:
            tree = ast.parse(self.code)
            
            # Analyze imports
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for name in node.names:
                        self.analysis['imports'].append(name.name)
                elif isinstance(node, ast.ImportFrom):
                    self.analysis['imports'].append(f"from {node.module} import {', '.join(n.name for n in node.names)}")
            
            # Analyze functions and classes
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    try:
                        # Count the number of lines in the function
                        start_line = node.lineno
                        end_line = max(child.lineno for child in ast.walk(node) if hasattr(child, 'lineno'))
                        lines = end_line - start_line + 1
                        
                        func_info = {
                            'name': node.name,
                            'args': [arg.arg for arg in node.args.args],
                            'docstring': ast.get_docstring(node) or "No docstring",
                            'complexity': self._calculate_complexity(node),
                            'lines': lines,
                            'parameters': len(node.args.args),
                            'returns': any(isinstance(n, ast.Return) for n in ast.walk(node))
                        }
                        self.analysis['functions'].append(func_info)
                    except Exception as e:
                        print(f"Error analyzing function {node.name}: {str(e)}")
                        print(f"Function node: {ast.dump(node)}")
                        raise
                
                elif isinstance(node, ast.ClassDef):
                    try:
                        methods = [n for n in node.body if isinstance(n, ast.FunctionDef)]
                        class_info = {
                            'name': node.name,
                            'methods': [m.name for m in methods],
                            'docstring': ast.get_docstring(node) or "No docstring",
                            'inheritance': [base.id for base in node.bases if isinstance(base, ast.Name)],
                            'method_count': len(methods),
                            'complexity': sum(self._calculate_complexity(m) for m in methods)
                        }
                        self.analysis['classes'].append(class_info)
                    except Exception as e:
                        print(f"Error analyzing class {node.name}: {str(e)}")
                        print(f"Class node: {ast.dump(node)}")
                        raise
            
            # Analyze variables
            for node in ast.walk(tree):
                if isinstance(node, ast.Assign):
                    for target in node.targets:
                        if isinstance(target, ast.Name):
                            self.analysis['variables'].append(target.id)
            
            # Count comments
            self.analysis['comments'] = [line for line in self.code.split('\n') if line.strip().startswith('#')]
            
            # Calculate overall complexity
            self.analysis['complexity'] = sum(func['complexity'] for func in self.analysis['functions'])
            
            # Update metrics
            self.analysis['metrics']['function_count'] = len(self.analysis['functions'])
            self.analysis['metrics']['class_count'] = len(self.analysis['classes'])
            self.analysis['metrics']['average_complexity'] = (
                self.analysis['complexity'] / len(self.analysis['functions'])
                if self.analysis['functions'] else 0
            )
            
            return self.analysis
            
        except Exception as e:
            print(f"Error in analyze_python: {str(e)}")
            print(f"Code being analyzed: {self.code[:200]}...")  # Print first 200 chars of code
            return {'error': str(e)}
    
    def analyze_javascript(self) -> Dict[str, Any]:
        """Analyze JavaScript code using regex patterns."""
        try:
            # Enhanced function detection
            function_patterns = [
                r'function\s+(\w+)\s*\(([^)]*)\)',
                r'const\s+(\w+)\s*=\s*\(([^)]*)\)\s*=>',
                r'let\s+(\w+)\s*=\s*\(([^)]*)\)\s*=>',
                r'(\w+)\s*:\s*function\s*\(([^)]*)\)'
            ]
            
            for pattern in function_patterns:
                for match in re.finditer(pattern, self.code):
                    self.analysis['functions'].append({
                        'name': match.group(1),
                        'args': [arg.strip() for arg in match.group(2).split(',') if arg.strip()],
                        'complexity': self._calculate_js_complexity(match.group(0))
                    })
            
            # Enhanced class detection
            class_patterns = [
                r'class\s+(\w+)',
                r'const\s+(\w+)\s*=\s*class',
                r'let\s+(\w+)\s*=\s*class'
            ]
            
            for pattern in class_patterns:
                for match in re.finditer(pattern, self.code):
                    self.analysis['classes'].append({
                        'name': match.group(1)
                    })
            
            # Enhanced variable detection
            var_patterns = [
                r'(?:var|let|const)\s+(\w+)',
                r'this\.(\w+)\s*=',
                r'\.(\w+)\s*='
            ]
            
            for pattern in var_patterns:
                for match in re.finditer(pattern, self.code):
                    self.analysis['variables'].append(match.group(1))
            
            # Enhanced import detection
            import_patterns = [
                r'import\s+(?:{[^}]*}|[^;]+)\s+from\s+[\'"]([^\'"]+)[\'"]',
                r'require\s*\(\s*[\'"]([^\'"]+)[\'"]\s*\)'
            ]
            
            for pattern in import_patterns:
                for match in re.finditer(pattern, self.code):
                    self.analysis['imports'].append(match.group(0))
            
            return self.analysis
        except Exception as e:
            return {'error': str(e)}
    
    def analyze_java(self) -> Dict[str, Any]:
        """Analyze Java code using regex patterns."""
        try:
            # Enhanced method detection
            method_patterns = [
                r'(?:public|private|protected)?\s+(?:static)?\s+(?:[\w<>]+\s+)?(\w+)\s*\(([^)]*)\)',
                r'@Override\s+(?:public|private|protected)?\s+(?:[\w<>]+\s+)?(\w+)\s*\(([^)]*)\)'
            ]
            
            for pattern in method_patterns:
                for match in re.finditer(pattern, self.code):
                    try:
                        # Count lines in the method
                        method_start = self.code.find(match.group(0))
                        method_end = self.code.find('}', method_start)
                        if method_end == -1:
                            method_end = len(self.code)
                        method_code = self.code[method_start:method_end]
                        lines = len(method_code.split('\n'))
                        
                        # Get return type if available
                        return_type = "void"  # Default return type
                        if match.group(0).strip().startswith(('public', 'private', 'protected')):
                            parts = match.group(0).split()
                            for i, part in enumerate(parts):
                                if part in ['public', 'private', 'protected', 'static']:
                                    continue
                                if i < len(parts) - 1 and parts[i+1] == match.group(1):
                                    return_type = part
                                    break
                        
                        # Get method arguments
                        args = []
                        if match.group(2).strip():
                            args = [arg.strip() for arg in match.group(2).split(',') if arg.strip()]
                        
                        method_info = {
                            'name': match.group(1),
                            'args': args,
                            'complexity': self._calculate_java_complexity(match.group(0)),
                            'lines': lines,
                            'parameters': len(args),
                            'returns': True,  # Java methods always return something
                            'return_type': return_type,
                            'docstring': f"Java method returning {return_type}"
                        }
                        
                        self.analysis['functions'].append(method_info)
                    except Exception as e:
                        print(f"Error processing method {match.group(1)}: {str(e)}")
                        continue
            
            # Enhanced class detection
            class_patterns = [
                r'class\s+(\w+)',
                r'interface\s+(\w+)',
                r'enum\s+(\w+)'
            ]
            
            for pattern in class_patterns:
                for match in re.finditer(pattern, self.code):
                    try:
                        class_start = self.code.find(match.group(0))
                        class_end = self.code.find('}', class_start)
                        if class_end == -1:
                            class_end = len(self.code)
                        class_code = self.code[class_start:class_end]
                        methods = len(re.findall(r'(?:public|private|protected)?\s+(?:static)?\s+(?:[\w<>]+\s+)?\w+\s*\([^)]*\)', class_code))
                        
                        class_info = {
                            'name': match.group(1),
                            'methods': methods,
                            'type': 'class' if 'class' in match.group(0) else 'interface' if 'interface' in match.group(0) else 'enum'
                        }
                        
                        self.analysis['classes'].append(class_info)
                    except Exception as e:
                        print(f"Error processing class {match.group(1)}: {str(e)}")
                        continue
            
            # Enhanced variable detection
            var_patterns = [
                r'(?:public|private|protected)?\s+(?:static)?\s+(?:final)?\s+[\w<>]+\s+(\w+)',
                r'this\.(\w+)\s*=',
                r'\.(\w+)\s*='
            ]
            
            for pattern in var_patterns:
                for match in re.finditer(pattern, self.code):
                    try:
                        self.analysis['variables'].append(match.group(1))
                    except Exception as e:
                        print(f"Error processing variable: {str(e)}")
                        continue
            
            # Enhanced import detection
            import_patterns = [
                r'import\s+([^;]+);',
                r'package\s+([^;]+);'
            ]
            
            for pattern in import_patterns:
                for match in re.finditer(pattern, self.code):
                    try:
                        self.analysis['imports'].append(match.group(1))
                    except Exception as e:
                        print(f"Error processing import: {str(e)}")
                        continue
            
            # Update metrics
            self.analysis['metrics']['function_count'] = len(self.analysis['functions'])
            self.analysis['metrics']['class_count'] = len(self.analysis['classes'])
            if self.analysis['functions']:
                self.analysis['metrics']['average_complexity'] = (
                    sum(func.get('complexity', 0) for func in self.analysis['functions']) / len(self.analysis['functions'])
                )
            else:
                self.analysis['metrics']['average_complexity'] = 0
            
            return self.analysis
        except Exception as e:
            print(f"Error in analyze_java: {str(e)}")
            return {'error': str(e)}
    
    def analyze_cpp(self) -> Dict[str, Any]:
        """Analyze C/C++ code using regex patterns."""
        try:
            # Find functions
            function_pattern = r'(?:[\w:]+\s+)+(\w+)\s*\(([^)]*)\)\s*{([^{}]*)}'
            for match in re.finditer(function_pattern, self.code):
                try:
                    function_body = match.group(3)
                    lines = len(function_body.split('\n'))
                    args = [arg.strip() for arg in match.group(2).split(',') if arg.strip()]
                    self.analysis['functions'].append({
                        'name': match.group(1),
                        'args': args,
                        'complexity': self._calculate_cpp_complexity(match.group(0)),
                        'lines': lines,
                        'parameters': len(args),
                        'returns': True  # Default to True for C++ functions
                    })
                except Exception as e:
                    st.warning(f"Error analyzing function {match.group(1)}: {str(e)}")
                    continue
            
            # Find classes/structs
            class_pattern = r'(?:class|struct)\s+(\w+)'
            for match in re.finditer(class_pattern, self.code):
                try:
                    self.analysis['classes'].append({
                        'name': match.group(1),
                        'methods': [],  # Initialize empty methods list
                        'inheritance': []  # Initialize empty inheritance list
                    })
                except Exception as e:
                    st.warning(f"Error analyzing class {match.group(1)}: {str(e)}")
                    continue
            
            # Find variables
            var_pattern = r'(?:[\w:]+\s+)+(\w+)\s*(?:=|;)'
            for match in re.finditer(var_pattern, self.code):
                try:
                    self.analysis['variables'].append(match.group(1))
                except Exception as e:
                    st.warning(f"Error analyzing variable: {str(e)}")
                    continue
            
            # Find includes
            include_pattern = r'#include\s+[<"]([^>"]+)[>"]'
            for match in re.finditer(include_pattern, self.code):
                try:
                    self.analysis['imports'].append(match.group(0))
                except Exception as e:
                    st.warning(f"Error analyzing include: {str(e)}")
                    continue
            
            return self.analysis
        except Exception as e:
            return {'error': str(e)}
    
    def analyze_ruby(self) -> Dict[str, Any]:
        """Analyze Ruby code using regex patterns."""
        try:
            # Find methods
            method_pattern = r'def\s+(\w+)\s*(?:\(([^)]*)\))?'
            for match in re.finditer(method_pattern, self.code):
                self.analysis['functions'].append({
                    'name': match.group(1),
                    'args': [arg.strip() for arg in match.group(2).split(',')] if match.group(2) else [],
                    'complexity': self._calculate_ruby_complexity(match.group(0))
                })
            
            # Find classes
            class_pattern = r'class\s+(\w+)'
            for match in re.finditer(class_pattern, self.code):
                self.analysis['classes'].append({
                    'name': match.group(1)
                })
            
            # Find variables
            var_pattern = r'(?:@|@@)?(\w+)\s*='
            for match in re.finditer(var_pattern, self.code):
                self.analysis['variables'].append(match.group(1))
            
            # Find requires
            require_pattern = r'require\s+[\'"]([^\'"]+)[\'"]'
            for match in re.finditer(require_pattern, self.code):
                self.analysis['imports'].append(match.group(0))
            
            return self.analysis
        except Exception as e:
            return {'error': str(e)}
    
    def analyze_php(self) -> Dict[str, Any]:
        """Analyze PHP code using regex patterns."""
        try:
            # Find functions
            function_pattern = r'function\s+(\w+)\s*\(([^)]*)\)'
            for match in re.finditer(function_pattern, self.code):
                self.analysis['functions'].append({
                    'name': match.group(1),
                    'args': [arg.strip() for arg in match.group(2).split(',') if arg.strip()],
                    'complexity': self._calculate_php_complexity(match.group(0))
                })
            
            # Find classes
            class_pattern = r'class\s+(\w+)'
            for match in re.finditer(class_pattern, self.code):
                self.analysis['classes'].append({
                    'name': match.group(1)
                })
            
            # Find variables
            var_pattern = r'\$(\w+)\s*='
            for match in re.finditer(var_pattern, self.code):
                self.analysis['variables'].append(match.group(1))
            
            # Find includes
            include_pattern = r'(?:require|include)(?:_once)?\s+[\'"]([^\'"]+)[\'"]'
            for match in re.finditer(include_pattern, self.code):
                self.analysis['imports'].append(match.group(0))
            
            return self.analysis
        except Exception as e:
            return {'error': str(e)}
    
    def analyze_go(self) -> Dict[str, Any]:
        """Analyze Go code using regex patterns."""
        try:
            # Find functions
            function_pattern = r'func\s+(?:\(\w+\s+\*\w+\)\s+)?(\w+)\s*\(([^)]*)\)'
            for match in re.finditer(function_pattern, self.code):
                self.analysis['functions'].append({
                    'name': match.group(1),
                    'args': [arg.strip() for arg in match.group(2).split(',') if arg.strip()],
                    'complexity': self._calculate_go_complexity(match.group(0))
                })
            
            # Find structs
            struct_pattern = r'type\s+(\w+)\s+struct'
            for match in re.finditer(struct_pattern, self.code):
                self.analysis['classes'].append({
                    'name': match.group(1)
                })
            
            # Find variables
            var_pattern = r'(?:var|const)\s+(\w+)\s*='
            for match in re.finditer(var_pattern, self.code):
                self.analysis['variables'].append(match.group(1))
            
            # Find imports
            import_pattern = r'import\s+\(([^)]+)\)'
            for match in re.finditer(import_pattern, self.code):
                imports = [imp.strip().strip('"') for imp in match.group(1).split('\n') if imp.strip()]
                self.analysis['imports'].extend(imports)
            
            return self.analysis
        except Exception as e:
            return {'error': str(e)}
    
    def _calculate_complexity(self, node: ast.AST) -> int:
        """Calculate cyclomatic complexity for Python."""
        complexity = 1
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.AsyncFor,
                                ast.ExceptHandler, ast.With, ast.AsyncWith)):
                complexity += 1
            elif isinstance(child, ast.BoolOp):
                complexity += len(child.values) - 1
        return complexity
    
    def _calculate_js_complexity(self, code: str) -> int:
        """Calculate cyclomatic complexity for JavaScript."""
        complexity = 1
        patterns = [
            r'if\s*\(',
            r'while\s*\(',
            r'for\s*\(',
            r'case\s+',
            r'catch\s*\(',
            r'&&|\|\|'
        ]
        for pattern in patterns:
            complexity += len(re.findall(pattern, code))
        return complexity
    
    def _calculate_java_complexity(self, code: str) -> int:
        """Calculate cyclomatic complexity for Java."""
        complexity = 1
        patterns = [
            r'if\s*\(',
            r'while\s*\(',
            r'for\s*\(',
            r'switch\s*\(',
            r'case\s+',
            r'catch\s*\(',
            r'&&|\|\|'
        ]
        for pattern in patterns:
            complexity += len(re.findall(pattern, code))
        return complexity
    
    def _calculate_cpp_complexity(self, code: str) -> int:
        """Calculate cyclomatic complexity for C/C++."""
        complexity = 1
        patterns = [
            r'if\s*\(',
            r'while\s*\(',
            r'for\s*\(',
            r'switch\s*\(',
            r'case\s+',
            r'catch\s*\(',
            r'&&|\|\|'
        ]
        for pattern in patterns:
            complexity += len(re.findall(pattern, code))
        return complexity
    
    def _calculate_ruby_complexity(self, code: str) -> int:
        """Calculate cyclomatic complexity for Ruby."""
        complexity = 1
        patterns = [
            r'if\s+',
            r'unless\s+',
            r'while\s+',
            r'until\s+',
            r'for\s+',
            r'case\s+',
            r'when\s+',
            r'rescue\s+',
            r'&&|\|\|'
        ]
        for pattern in patterns:
            complexity += len(re.findall(pattern, code))
        return complexity
    
    def _calculate_php_complexity(self, code: str) -> int:
        """Calculate cyclomatic complexity for PHP."""
        complexity = 1
        patterns = [
            r'if\s*\(',
            r'elseif\s*\(',
            r'while\s*\(',
            r'for\s*\(',
            r'foreach\s*\(',
            r'switch\s*\(',
            r'case\s+',
            r'catch\s*\(',
            r'&&|\|\|'
        ]
        for pattern in patterns:
            complexity += len(re.findall(pattern, code))
        return complexity
    
    def _calculate_go_complexity(self, code: str) -> int:
        """Calculate cyclomatic complexity for Go."""
        complexity = 1
        patterns = [
            r'if\s+',
            r'for\s+',
            r'switch\s+',
            r'case\s+',
            r'&&|\|\|'
        ]
        for pattern in patterns:
            complexity += len(re.findall(pattern, code))
        return complexity
    
    def _generate_visualizations(self):
        """Generate visualizations for code metrics."""
        try:
            # Complexity distribution
            complexities = [func['complexity'] for func in self.analysis['functions']]
            if complexities:
                plt.figure(figsize=(10, 6))
                plt.hist(complexities, bins=10, alpha=0.7)
                plt.title('Function Complexity Distribution')
                plt.xlabel('Complexity')
                plt.ylabel('Number of Functions')
                self._save_plot('complexity_distribution')
            
            # Maintainability trend
            if self.analysis['metrics']['maintainability_index'] > 0:
                plt.figure(figsize=(10, 6))
                plt.bar(['Maintainability'], [self.analysis['metrics']['maintainability_index']])
                plt.ylim(0, 100)
                plt.title('Code Maintainability Index')
                self._save_plot('maintainability_index')
            
            # Code metrics pie chart
            metrics = {
                'Functions': self.analysis['metrics']['function_count'],
                'Classes': self.analysis['metrics']['class_count'],
                'Variables': len(self.analysis['variables']),
                'Imports': len(self.analysis['imports'])
            }
            plt.figure(figsize=(10, 6))
            plt.pie(metrics.values(), labels=metrics.keys(), autopct='%1.1f%%')
            plt.title('Code Structure Distribution')
            self._save_plot('code_structure')
            
        except Exception as e:
            st.error(f"Error generating visualizations: {str(e)}")
    
    def _save_plot(self, name: str):
        """Save plot to base64 string."""
        buf = BytesIO()
        plt.savefig(buf, format='png')
        buf.seek(0)
        self.analysis['visualizations'][name] = base64.b64encode(buf.getvalue()).decode('utf-8')
        plt.close()
    
    def _check_code_style(self):
        """Check code style issues."""
        lines = self.code.split('\n')
        
        # Check indentation
        for i, line in enumerate(lines):
            if line.strip() and not line.startswith(' ' * 4 * (line.count(':') - line.count('elif'))):
                self.analysis['metrics']['code_style']['indentation_issues'].append(
                    f"Line {i+1}: Incorrect indentation"
                )
        
        # Check line length
        for i, line in enumerate(lines):
            if len(line) > 79:  # PEP 8 standard
                self.analysis['metrics']['code_style']['line_length_issues'].append(
                    f"Line {i+1}: Line too long ({len(line)} characters)"
                )
        
        # Check whitespace
        for i, line in enumerate(lines):
            if line.endswith(' '):
                self.analysis['metrics']['code_style']['whitespace_issues'].append(
                    f"Line {i+1}: Trailing whitespace"
                )
    
    def _check_best_practices(self):
        """Check for best practices violations."""
        if self.language == 'python':
            try:
                tree = ast.parse(self.code)
                
                # Check for missing docstrings
                for node in ast.walk(tree):
                    if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.Module)):
                        if not ast.get_docstring(node):
                            self.analysis['metrics']['best_practices']['missing_docstrings'].append(
                                f"{node.__class__.__name__} '{node.name}' missing docstring"
                            )
                
                # Check for inconsistent returns
                for node in ast.walk(tree):
                    if isinstance(node, ast.FunctionDef):
                        returns = [n for n in ast.walk(node) if isinstance(n, ast.Return)]
                        if returns and not all(r.value is not None for r in returns):
                            self.analysis['metrics']['best_practices']['inconsistent_returns'].append(
                                f"Function '{node.name}' has inconsistent return statements"
                            )
                
                # Check for unused variables
                for node in ast.walk(tree):
                    if isinstance(node, ast.Assign):
                        for target in node.targets:
                            if isinstance(target, ast.Name):
                                if not any(isinstance(n, ast.Name) and n.id == target.id 
                                        for n in ast.walk(node.parent) if n != target):
                                    self.analysis['metrics']['best_practices']['unused_variables'].append(
                                        f"Unused variable '{target.id}'"
                                    )
                
                # Check for magic numbers
                for node in ast.walk(tree):
                    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
                        if node.value not in (0, 1, -1) and not any(
                            isinstance(n, ast.ClassDef) and n.name == 'Enum' 
                            for n in ast.walk(node.parent)
                        ):
                            self.analysis['metrics']['best_practices']['magic_numbers'].append(
                                f"Magic number detected: {node.value}"
                            )
            except Exception as e:
                pass
    
    def generate_explanation(self) -> str:
        """Generate a detailed human-readable explanation of the code."""
        try:
            analysis = self.analyze_code()
            if 'error' in analysis:
                print(f"Error in analysis: {analysis['error']}")
                return f"Error analyzing code: {analysis['error']}"
            
            # Generate visualizations
            self._generate_visualizations()
            
            explanation = []
            
            # Add timestamp and overview
            explanation.append(f"### Analysis Report ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')})")
            explanation.append("")
            
            # Code Purpose and Overview
            explanation.append("#### Code Purpose")
            explanation.append("This section explains the main goal and functionality of the code.")
            if self.analysis.get('functions'):
                main_function = self.analysis['functions'][0]  # Assume first function is main
                explanation.append(f"- Main function: `{main_function.get('name', 'unknown')}`")
                if main_function.get('docstring'):
                    explanation.append(f"- Purpose: {main_function['docstring']}")
            explanation.append("")
            
            # Important Functions/Methods
            explanation.append("#### Key Functions and Methods")
            if self.analysis.get('functions'):
                for func in self.analysis['functions']:
                    try:
                        explanation.append(f"##### `{func.get('name', 'unknown')}`")
                        if func.get('docstring'):
                            explanation.append(f"- Description: {func['docstring']}")
                        if func.get('args'):
                            explanation.append(f"- Parameters: {', '.join(func['args'])}")
                        explanation.append(f"- Complexity: {func.get('complexity', 0)} (Cyclomatic complexity)")
                        explanation.append(f"- Lines: {func.get('lines', 0)} lines of code")
                        
                        # Add performance considerations
                        if func.get('complexity', 0) > 10:
                            explanation.append("- ⚠️ High complexity detected. Consider refactoring into smaller functions.")
                        if func.get('lines', 0) > 50:
                            explanation.append("- ⚠️ Long function detected. Consider breaking it down into smaller, more focused functions.")
                        explanation.append("")
                    except Exception as e:
                        print(f"Error processing function {func.get('name', 'unknown')}: {str(e)}")
                        print(f"Function data: {func}")
                        continue
            else:
                explanation.append("No functions detected in the code.")
            explanation.append("")
            
            # Step-by-Step Explanation
            explanation.append("#### How It Works")
            explanation.append("This section breaks down the code execution flow:")
            if self.analysis.get('functions'):
                for func in self.analysis['functions']:
                    explanation.append(f"##### Function: `{func.get('name', 'unknown')}`")
                    if func.get('docstring'):
                        explanation.append(f"1. {func['docstring']}")
                    if func.get('args'):
                        explanation.append(f"2. Takes input parameters: {', '.join(func['args'])}")
                    explanation.append(f"3. Executes {func.get('lines', 0)} lines of code")
                    explanation.append(f"4. Returns: {'Yes' if func.get('returns', False) else 'No'}")
                    explanation.append("")
            else:
                explanation.append("No functions detected to explain step-by-step.")
            explanation.append("")
            
            # Performance Analysis
            explanation.append("#### Performance Analysis")
            metrics = self.analysis.get('metrics', {})
            
            # Time Complexity Analysis
            explanation.append("##### Time Complexity")
            if self.analysis.get('functions'):
                for func in self.analysis['functions']:
                    complexity = func.get('complexity', 0)
                    if complexity <= 5:
                        explanation.append(f"- `{func.get('name', 'unknown')}`: O(1) - Constant time")
                    elif complexity <= 10:
                        explanation.append(f"- `{func.get('name', 'unknown')}`: O(n) - Linear time")
                    elif complexity <= 20:
                        explanation.append(f"- `{func.get('name', 'unknown')}`: O(n²) - Quadratic time")
                    else:
                        explanation.append(f"- `{func.get('name', 'unknown')}`: O(n³) or worse - High complexity")
            
            # Memory Usage Analysis
            explanation.append("\n##### Memory Usage")
            if self.analysis.get('variables'):
                explanation.append("Variables detected:")
                for var in self.analysis['variables']:
                    explanation.append(f"- `{var}`")
            
            # Performance Issues
            if metrics.get('performance_issues'):
                explanation.append("\n##### Performance Issues")
                for issue in metrics['performance_issues']:
                    explanation.append(f"- ⚠️ {issue}")
            
            # Optimization Suggestions
            explanation.append("\n##### Optimization Suggestions")
            if self.language == 'python':
                explanation.append("- Use `numpy` for numerical computations")
                explanation.append("- Consider using `cython` for performance-critical sections")
                explanation.append("- Use `functools.lru_cache` for expensive function calls")
            elif self.language == 'javascript':
                explanation.append("- Use Web Workers for CPU-intensive tasks")
                explanation.append("- Implement proper event debouncing")
                explanation.append("- Use requestAnimationFrame for animations")
            elif self.language in ['cpp', 'c']:
                explanation.append("- Use compiler optimizations (-O2, -O3)")
                explanation.append("- Consider SIMD instructions for vector operations")
                explanation.append("- Use appropriate data structures (std::vector, std::unordered_map)")
            
            explanation.append("")
            
            # Input and Output Examples
            explanation.append("#### Input and Output Examples")
            if self.analysis.get('functions'):
                for func in self.analysis['functions']:
                    explanation.append(f"##### Function: `{func.get('name', 'unknown')}`")
                    if func.get('args'):
                        example_inputs = []
                        for arg in func['args']:
                            if 'text' in arg.lower() or 'str' in arg.lower():
                                example_inputs.append(f"{arg}='example'")
                            elif 'num' in arg.lower() or 'count' in arg.lower():
                                example_inputs.append(f"{arg}=42")
                            elif 'list' in arg.lower() or 'array' in arg.lower():
                                example_inputs.append(f"{arg}=[1, 2, 3]")
                            else:
                                example_inputs.append(f"{arg}=value")
                        
                        explanation.append(f"- Input: `{func.get('name', 'unknown')}({', '.join(example_inputs)})`")
                        explanation.append("- Expected Output: [Describe expected output]")
                        
                        # Add edge cases
                        explanation.append("\nEdge Cases:")
                        if 'text' in str(func.get('args', [])).lower():
                            explanation.append("- Empty string: `''`")
                            explanation.append("- Special characters: `'!@#$%^&*'`")
                            explanation.append("- Unicode characters: `'你好'`")
                        if 'num' in str(func.get('args', [])).lower():
                            explanation.append("- Zero: `0`")
                            explanation.append("- Negative numbers: `-1`")
                            explanation.append("- Large numbers: `999999`")
                        if 'list' in str(func.get('args', [])).lower():
                            explanation.append("- Empty list: `[]`")
                            explanation.append("- Single element: `[1]`")
                            explanation.append("- Duplicate elements: `[1, 1, 1]`")
                    explanation.append("")
            else:
                explanation.append("No functions detected to show input/output examples.")
            explanation.append("")
            
            return "\n".join(explanation)
        except Exception as e:
            print(f"Error in generate_explanation: {str(e)}")
            return f"Error generating explanation: {str(e)}"

    def generate_documentation(self, format_type: str = 'markdown', template: str = 'standard') -> str:
        """Generate documentation from the analysis results."""
        doc_generator = DocumentationGenerator(self.analysis, self.language)
        return doc_generator.generate_documentation(format_type, template)

def main():
    """Main function to run the Streamlit app."""
    try:
        # Check login status
        if not login_page():
            return
        
        st.title("Code Analyzer")
        
        # Add logout button in the sidebar
        with st.sidebar:
            st.write(f"Logged in as: {st.session_state.username}")
            if st.button("Logout", key="main_logout"):
                st.session_state.logged_in = False
                st.session_state.username = None
                st.rerun()
        
        # Initialize session state
        if 'documentation' not in st.session_state:
            st.session_state.documentation = None
        if 'doc_format' not in st.session_state:
            st.session_state.doc_format = 'markdown'
        if 'error_message' not in st.session_state:
            st.session_state.error_message = None
        if 'warning_message' not in st.session_state:
            st.session_state.warning_message = None
        
        # Create a form for the main interface
        with st.form("main_form"):
            # Language selection
            language = st.selectbox(
                "Select Programming Language",
                options=["Python", "JavaScript", "Java", "C++", "C", "Ruby", "PHP", "Go"],
                key="language_select"
            )
            
            # Code editor
            code = st.text_area(
                "Enter your code here",
                height=300,
                key="code_editor"
            )
            
            # Documentation format selection
            doc_format = st.selectbox(
                "Documentation Format",
                options=["markdown", "html", "json", "rst", "pdf"],
                index=0,
                key="doc_format_select"
            )
            
            # Template selection
            template = st.selectbox(
                "Documentation Template",
                options=["standard", "detailed", "minimal"],
                index=0,
                key="template_select"
            )
            
            # Submit button for the form
            submitted = st.form_submit_button("Analyze Code")
            
            if submitted:
                if code.strip():
                    try:
                        # Validate code length
                        if len(code) > 10000:
                            st.session_state.warning_message = "⚠️ Warning: Large code input detected. Analysis may take longer."
                        
                        # Convert language to lowercase and handle special cases
                        lang = language.lower()
                        if lang == "c++":
                            lang = "cpp"
                        
                        analyzer = CodeAnalyzer(code, lang)
                        explanation = analyzer.generate_explanation()
                        
                        # Clear any previous errors
                        st.session_state.error_message = None
                        
                        # Display explanation with better formatting
                        st.markdown("## Code Analysis Results")
                        st.markdown(explanation, unsafe_allow_html=True)
                        
                        try:
                            # Generate and store documentation
                            st.session_state.documentation = analyzer.generate_documentation(doc_format, template)
                            st.session_state.doc_format = doc_format
                            
                            # Display documentation with improved preview
                            st.markdown("## Generated Documentation")
                            if doc_format == 'html':
                                st.markdown("### HTML Preview")
                                st.markdown(st.session_state.documentation, unsafe_allow_html=True)
                            elif doc_format == 'json':
                                st.markdown("### JSON Preview")
                                try:
                                    json_data = json.loads(st.session_state.documentation)
                                    st.json(json_data)
                                except json.JSONDecodeError:
                                    st.error("Invalid JSON format generated")
                                    st.code(st.session_state.documentation, language="json")
                            elif doc_format == 'pdf':
                                st.markdown("### PDF Preview")
                                try:
                                    st.markdown(f"<iframe src='data:application/pdf;base64,{st.session_state.documentation}' width='100%' height='600px'></iframe>", unsafe_allow_html=True)
                                except Exception as e:
                                    st.error(f"Error displaying PDF preview: {str(e)}")
                            else:
                                st.markdown("### Preview")
                                st.markdown(st.session_state.documentation)
                                
                        except Exception as e:
                            st.session_state.error_message = f"Error generating documentation: {str(e)}"
                            st.error(st.session_state.error_message)
                            
                    except SyntaxError as e:
                        st.session_state.error_message = f"Syntax Error: {str(e)}"
                        st.error(st.session_state.error_message)
                    except ImportError as e:
                        st.session_state.error_message = f"Import Error: {str(e)}"
                        st.error(st.session_state.error_message)
                    except Exception as e:
                        st.session_state.error_message = f"Error analyzing code: {str(e)}"
                        st.error(st.session_state.error_message)
                else:
                    st.warning("Please enter some code first.")
        
        # Display any warnings
        if st.session_state.warning_message:
            st.warning(st.session_state.warning_message)
        
        # Download buttons (outside the form)
        if st.session_state.documentation:
            st.markdown("### Download Documentation")
            try:
                if st.session_state.doc_format == 'pdf':
                    st.download_button(
                        label="Download PDF Documentation",
                        data=base64.b64decode(st.session_state.documentation),
                        file_name="code_documentation.pdf",
                        mime="application/pdf",
                        key="pdf_download"
                    )
                else:
                    file_extension = {
                        'markdown': '.md',
                        'html': '.html',
                        'json': '.json',
                        'rst': '.rst'
                    }[st.session_state.doc_format]
                    
                    st.download_button(
                        label="Download Documentation",
                        data=st.session_state.documentation,
                        file_name=f"code_documentation{file_extension}",
                        mime={
                            'markdown': 'text/markdown',
                            'html': 'text/html',
                            'json': 'application/json',
                            'rst': 'text/plain'
                        }[st.session_state.doc_format],
                        key=f"{st.session_state.doc_format}_download"
                    )
            except Exception as e:
                st.error(f"Error preparing download: {str(e)}")
        
        # Additional buttons outside the form
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Clear", key="clear_button"):
                st.session_state.code_editor = ""
                st.session_state.documentation = None
                st.session_state.error_message = None
                st.session_state.warning_message = None
        with col2:
            if st.button("Help", key="help_button"):
                st.markdown("""
                ### How to Use
                1. Select your programming language
                2. Paste your code in the editor
                3. Choose documentation format:
                   - Markdown: Human-readable text format
                   - HTML: Web-friendly format
                   - JSON: Machine-readable format
                   - RST: ReStructuredText format
                   - PDF: Printable documentation
                4. Select documentation template:
                   - Standard: Basic documentation
                   - Detailed: Comprehensive documentation
                   - Minimal: Essential documentation
                5. Click 'Analyze Code' to generate analysis and documentation
                6. Use 'Download Documentation' to save the generated docs
                
                ### Troubleshooting
                - If you encounter syntax errors, check your code for typos
                - For large files, the analysis might take longer
                - If the preview doesn't load, try downloading the file instead
                - Make sure your code is properly formatted
                """)
    except Exception as e:
        st.error(f"An unexpected error occurred: {str(e)}")
        st.error("Please try refreshing the page or contact support if the issue persists.")

if __name__ == "__main__":
    main() 