import ast
from typing import List, Dict, Any, Set, Tuple
import inspect
from pathlib import Path
import sys
import os
from dataclasses import dataclass, field
import matplotlib.pyplot as plt
import io
import base64
from collections import defaultdict
import re
import numpy as np
from typing_extensions import Literal
import streamlit as st

@dataclass
class CodeQualityMetrics:
    """Metrics for code quality analysis."""
    complexity: int = 0
    maintainability_index: float = 0.0
    lines_of_code: int = 0
    comment_ratio: float = 0.0
    avg_function_length: float = 0.0
    max_nesting_depth: int = 0
    naming_violations: List[str] = field(default_factory=list)
    duplicate_code_blocks: List[Tuple[str, int]] = field(default_factory=list)
    too_many_returns: List[str] = field(default_factory=list)
    too_many_instance_vars: List[str] = field(default_factory=list)
    code_smells: List[str] = field(default_factory=list)
    cyclomatic_complexity: Dict[str, int] = field(default_factory=dict)
    cognitive_complexity: Dict[str, int] = field(default_factory=dict)
    test_coverage: float = 0.0
    dependency_count: int = 0
    circular_dependencies: List[str] = field(default_factory=list)
    unused_imports: List[str] = field(default_factory=list)
    unused_variables: List[str] = field(default_factory=list)
    magic_numbers: List[str] = field(default_factory=list)
    long_methods: List[str] = field(default_factory=list)
    large_classes: List[str] = field(default_factory=list)
    duplicate_implementations: List[str] = field(default_factory=list)
    security_vulnerabilities: List[str] = field(default_factory=list)
    performance_issues: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Convert metrics to dictionary format."""
        return {
            'complexity': self.complexity,
            'maintainability_index': self.maintainability_index,
            'lines_of_code': self.lines_of_code,
            'comment_ratio': self.comment_ratio,
            'avg_function_length': self.avg_function_length,
            'max_nesting_depth': self.max_nesting_depth,
            'cyclomatic_complexity': self.cyclomatic_complexity,
            'cognitive_complexity': self.cognitive_complexity,
            'test_coverage': self.test_coverage,
            'dependency_count': self.dependency_count,
            'issues': {
                'naming_violations': self.naming_violations,
                'duplicate_code_blocks': self.duplicate_code_blocks,
                'too_many_returns': self.too_many_returns,
                'too_many_instance_vars': self.too_many_instance_vars,
                'code_smells': self.code_smells,
                'circular_dependencies': self.circular_dependencies,
                'unused_imports': self.unused_imports,
                'unused_variables': self.unused_variables,
                'magic_numbers': self.magic_numbers,
                'long_methods': self.long_methods,
                'large_classes': self.large_classes,
                'duplicate_implementations': self.duplicate_implementations,
                'security_vulnerabilities': self.security_vulnerabilities,
                'performance_issues': self.performance_issues
            }
        }

class CodeAnalyzer:
    def __init__(self, file_path: str):
        self.file_path = Path(file_path)
        if not self.file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        self.code = self._read_file()
        try:
            self.tree = ast.parse(self.code)
        except SyntaxError as e:
            print(f"Syntax error in {file_path}: {e}")
            sys.exit(1)
        self.metrics = CodeQualityMetrics()
        self.code_blocks = defaultdict(int)
    
    def _read_file(self) -> str:
        try:
            with open(self.file_path, 'r') as f:
                return f.read()
        except Exception as e:
            print(f"Error reading file {self.file_path}: {e}")
            sys.exit(1)
    
    def _get_type_annotation(self, node: ast.AST) -> str:
        """Extract type annotation from an AST node."""
        try:
            if isinstance(node, ast.Name):
                return node.id
            elif isinstance(node, ast.Subscript):
                value = self._get_type_annotation(node.value)
                slice_value = self._get_type_annotation(node.slice)
                return f"{value}[{slice_value}]"
            elif isinstance(node, ast.Constant):
                return str(node.value)
            elif isinstance(node, ast.BoolOp):
                # Handle boolean operations (and, or)
                values = [self._get_type_annotation(val) for val in node.values]
                op = " and " if isinstance(node.op, ast.And) else " or "
                return f"({op.join(values)})"
            elif isinstance(node, ast.BinOp):
                # Handle binary operations
                left = self._get_type_annotation(node.left)
                right = self._get_type_annotation(node.right)
                return f"{left} | {right}"  # Using | as a generic operator
            elif isinstance(node, ast.UnaryOp):
                # Handle unary operations
                operand = self._get_type_annotation(node.operand)
                return f"~{operand}"  # Using ~ as a generic unary operator
            elif isinstance(node, ast.List):
                # Handle list literals
                elements = [self._get_type_annotation(elt) for elt in node.elts]
                return f"[{', '.join(elements)}]"
            elif isinstance(node, ast.Tuple):
                # Handle tuple literals
                elements = [self._get_type_annotation(elt) for elt in node.elts]
                return f"({', '.join(elements)})"
            elif isinstance(node, ast.Dict):
                # Handle dictionary literals
                return "dict"
            elif isinstance(node, ast.Set):
                # Handle set literals
                return "set"
            return ast.unparse(node) if hasattr(ast, 'unparse') else "Any"
        except Exception as e:
            print(f"Warning: Could not parse type annotation: {e}")
            return "Any"
    
    def _get_function_body(self, node: ast.FunctionDef) -> str:
        """Extract the function body as a string."""
        try:
            return ast.unparse(node.body)
        except:
            return ""
    
    def analyze_classes(self) -> List[Dict[str, Any]]:
        classes = []
        for node in ast.walk(self.tree):
            if isinstance(node, ast.ClassDef):
                class_info = {
                    'name': node.name,
                    'methods': [],
                    'docstring': ast.get_docstring(node) or "No description available.",
                    'decorators': [ast.unparse(d) for d in node.decorator_list],
                    'bases': [ast.unparse(b) for b in node.bases],
                    'attributes': []
                }
                
                # Analyze class attributes
                for item in node.body:
                    if isinstance(item, ast.AnnAssign):
                        attr_name = item.target.id if isinstance(item.target, ast.Name) else str(item.target)
                        attr_type = self._get_type_annotation(item.annotation) if item.annotation else "Any"
                        class_info['attributes'].append({
                            'name': attr_name,
                            'type': attr_type,
                            'has_default': item.value is not None
                        })
                    
                    elif isinstance(item, ast.FunctionDef) or isinstance(item, ast.AsyncFunctionDef):
                        args_info = []
                        for arg in item.args.args:
                            arg_info = {'name': arg.arg}
                            if arg.annotation:
                                arg_info['type'] = self._get_type_annotation(arg.annotation)
                            args_info.append(arg_info)
                        
                        method_info = {
                            'name': item.name,
                            'args': args_info,
                            'returns': None,
                            'docstring': ast.get_docstring(item) or "No description available.",
                            'decorators': [ast.unparse(d) for d in item.decorator_list],
                            'is_async': isinstance(item, ast.AsyncFunctionDef),
                            'body': self._get_function_body(item)
                        }
                        
                        # Get return type if available
                        if item.returns:
                            method_info['returns'] = self._get_type_annotation(item.returns)
                        
                        class_info['methods'].append(method_info)
                
                classes.append(class_info)
        return classes
    
    def analyze_imports(self) -> List[str]:
        imports = []
        for node in ast.walk(self.tree):
            if isinstance(node, ast.Import):
                for name in node.names:
                    imports.append(name.name)
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ''
                for name in node.names:
                    imports.append(f"{module}.{name.name}")
        return sorted(imports)
    
    def generate_documentation(self) -> str:
        try:
            classes = self.analyze_classes()
            imports = self.analyze_imports()
            
            doc = ["# Code Analysis Documentation\n"]
            
            # Document imports
            doc.append("## Imports")
            for imp in imports:
                doc.append(f"- `{imp}`")
            doc.append("")
            
            # Document classes
            doc.append("## Classes")
            for class_info in classes:
                # Class header with decorators
                decorators = class_info['decorators']
                if decorators:
                    doc.append(f"\n{''.join(f'@{d}\n' for d in decorators)}")
                
                # Class name and inheritance
                bases = class_info['bases']
                class_def = f"### class {class_info['name']}"
                if bases:
                    class_def += f"({', '.join(bases)})"
                doc.append(class_def)
                
                # Class docstring
                doc.append(f"\n{class_info['docstring']}\n")
                
                # Class attributes
                if class_info['attributes']:
                    doc.append("\n#### Attributes:")
                    for attr in class_info['attributes']:
                        doc.append(f"\n- `{attr['name']}: {attr['type']}`" + 
                                 (" (with default value)" if attr['has_default'] else ""))
                
                # Methods
                doc.append("\n#### Methods:")
                for method in class_info['methods']:
                    # Method decorators
                    if method['decorators']:
                        doc.append(f"\n{''.join(f'@{d}\n' for d in method['decorators'])}")
                    
                    # Method name
                    doc.append(f"\n##### {'async ' if method['is_async'] else ''}{method['name']}")
                    
                    # Method docstring
                    doc.append(f"\n{method['docstring']}\n")
                    
                    # Method signature
                    args_str = ', '.join(
                        f"{arg['name']}: {arg.get('type', 'Any')}"
                        for arg in method['args']
                    )
                    return_str = f" -> {method['returns']}" if method['returns'] else ""
                    
                    # Add async prefix if needed
                    def_str = "async def" if method['is_async'] else "def"
                    doc.append(f"```python\n{def_str} {method['name']}({args_str}){return_str}\n```")
                    
                    # Add example usage if it's a public method
                    if not method['name'].startswith('_'):
                        doc.append("\nExample usage:")
                        if method['is_async']:
                            doc.append("```python\n"
                                     f"async with {class_info['name'].lower()} as {class_info['name'].lower()}:\n"
                                     f"    result = await {class_info['name'].lower()}.{method['name']}(...)\n"
                                     "```")
                        else:
                            doc.append("```python\n"
                                     f"{class_info['name'].lower()} = {class_info['name']}()\n"
                                     f"result = {class_info['name'].lower()}.{method['name']}(...)\n"
                                     "```")
            
            return "\n".join(doc)
        except Exception as e:
            print(f"Error generating documentation: {e}")
            sys.exit(1)

    def _calculate_metrics(self, node: ast.AST) -> None:
        """Calculate various code quality metrics."""
        # Calculate cyclomatic complexity
        self.metrics.cyclomatic_complexity = self._calculate_cyclomatic_complexity(node)
        
        # Calculate cognitive complexity
        self.metrics.cognitive_complexity = self._calculate_cognitive_complexity(node)
        
        # Calculate test coverage
        self.metrics.test_coverage = self._calculate_test_coverage()
        
        # Calculate dependency metrics
        self.metrics.dependency_count = len(self.imports)
        self.metrics.circular_dependencies = self._find_circular_dependencies()
        
        # Find unused imports and variables
        self.metrics.unused_imports = self._find_unused_imports()
        self.metrics.unused_variables = self._find_unused_variables()
        
        # Find magic numbers
        self.metrics.magic_numbers = self._find_magic_numbers(node)
        
        # Find long methods and large classes
        self.metrics.long_methods = self._find_long_methods(node)
        self.metrics.large_classes = self._find_large_classes(node)
        
        # Find duplicate implementations
        self.metrics.duplicate_implementations = self._find_duplicate_implementations(node)
        
        # Check for security vulnerabilities
        self.metrics.security_vulnerabilities = self._check_security_vulnerabilities(node)
        
        # Check for performance issues
        self.metrics.performance_issues = self._check_performance_issues(node)
        
        # Update overall complexity
        self.metrics.complexity = max(
            max(self.metrics.cyclomatic_complexity.values(), default=0),
            max(self.metrics.cognitive_complexity.values(), default=0)
        )
        
        # Calculate maintainability index
        self.metrics.maintainability_index = self._calculate_maintainability_index()
        
        # Calculate lines of code and comment ratio
        self.metrics.lines_of_code = len(self.code.splitlines())
        comments = len([line for line in self.code.splitlines() if line.strip().startswith('#')])
        self.metrics.comment_ratio = comments / self.metrics.lines_of_code if self.metrics.lines_of_code > 0 else 0
        
        # Calculate average function length
        functions = [n for n in ast.walk(node) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        if functions:
            total_lines = sum(len(ast.unparse(f).splitlines()) for f in functions)
            self.metrics.avg_function_length = total_lines / len(functions)
        
        # Calculate maximum nesting depth
        self.metrics.max_nesting_depth = self._calculate_max_nesting_depth(node)
        
        # Check for code smells
        self._check_code_smells(node)
        
        # Check naming conventions
        self._check_naming_conventions(node)
        
        # Detect duplicate code blocks
        self._detect_duplicate_code(node)

    def _calculate_cyclomatic_complexity(self, node: ast.AST) -> Dict[str, int]:
        """Calculate cyclomatic complexity."""
        complexity = {}
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.AsyncFor,
                                ast.ExceptHandler, ast.With, ast.AsyncWith,
                                ast.Assert, ast.BoolOp)):
                complexity[child.lineno] = complexity.get(child.lineno, 0) + 1
            elif isinstance(child, ast.FunctionDef):
                returns = sum(1 for n in ast.walk(child) if isinstance(n, ast.Return))
                if returns > 1:
                    self.metrics.too_many_returns.append(child.name)
        return complexity

    def _calculate_cognitive_complexity(self, node: ast.AST) -> Dict[str, int]:
        """Calculate cognitive complexity."""
        cognitive_complexity = {}
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.AsyncFor,
                                ast.ExceptHandler, ast.With, ast.AsyncWith,
                                ast.Assert, ast.BoolOp)):
                cognitive_complexity[child.lineno] = cognitive_complexity.get(child.lineno, 0) + 1
            elif isinstance(child, ast.FunctionDef):
                returns = sum(1 for n in ast.walk(child) if isinstance(n, ast.Return))
                if returns > 1:
                    self.metrics.too_many_returns.append(child.name)
        return cognitive_complexity

    def _calculate_test_coverage(self) -> float:
        """Calculate test coverage."""
        # Implementation of test coverage calculation
        return 0.0  # Placeholder, actual implementation needed

    def _find_circular_dependencies(self) -> List[str]:
        """Find circular dependencies."""
        # Implementation of finding circular dependencies
        return []  # Placeholder, actual implementation needed

    def _find_unused_imports(self) -> List[str]:
        """Find unused imports."""
        # Implementation of finding unused imports
        return []  # Placeholder, actual implementation needed

    def _find_unused_variables(self) -> List[str]:
        """Find unused variables."""
        # Implementation of finding unused variables
        return []  # Placeholder, actual implementation needed

    def _find_magic_numbers(self, node: ast.AST) -> List[str]:
        """Find magic numbers."""
        # Implementation of finding magic numbers
        return []  # Placeholder, actual implementation needed

    def _find_long_methods(self, node: ast.AST) -> List[str]:
        """Find long methods."""
        # Implementation of finding long methods
        return []  # Placeholder, actual implementation needed

    def _find_large_classes(self, node: ast.AST) -> List[str]:
        """Find large classes."""
        # Implementation of finding large classes
        return []  # Placeholder, actual implementation needed

    def _find_duplicate_implementations(self, node: ast.AST) -> List[str]:
        """Find duplicate implementations."""
        # Implementation of finding duplicate implementations
        return []  # Placeholder, actual implementation needed

    def _check_security_vulnerabilities(self, node: ast.AST) -> List[str]:
        """Check for security vulnerabilities."""
        # Implementation of checking for security vulnerabilities
        return []  # Placeholder, actual implementation needed

    def _check_performance_issues(self, node: ast.AST) -> List[str]:
        """Check for performance issues."""
        # Implementation of checking for performance issues
        return []  # Placeholder, actual implementation needed

    def _calculate_maintainability_index(self) -> float:
        """Calculate maintainability index using the standard formula."""
        loc = len(self.code.splitlines())
        volume = len(self.code) * (len(set(self.code.split())))
        complexity = self.metrics.complexity
        
        # Standard maintainability index formula
        mi = 171 - 5.2 * np.log(volume) - 0.23 * complexity - 16.2 * np.log(loc)
        return max(0, min(100, mi))

    def _calculate_max_nesting_depth(self, node: ast.AST) -> int:
        """Calculate maximum nesting depth in the code."""
        max_depth = 0
        current_depth = 0
        
        for node in ast.walk(node):
            if isinstance(node, (ast.If, ast.For, ast.While, ast.With)):
                current_depth += 1
                max_depth = max(max_depth, current_depth)
            elif isinstance(node, ast.FunctionDef):
                current_depth = 0
        
        return max_depth

    def _check_code_smells(self, node: ast.AST) -> None:
        """Detect various code smells."""
        for node in ast.walk(node):
            if isinstance(node, ast.ClassDef):
                # Check for too many instance variables
                instance_vars = len([n for n in node.body if isinstance(n, ast.AnnAssign)])
                if instance_vars > 10:
                    self.metrics.too_many_instance_vars.append(node.name)
                    self.metrics.code_smells.append({
                        'type': 'too_many_instance_vars',
                        'class': node.name,
                        'count': instance_vars
                    })
            
            elif isinstance(node, ast.FunctionDef):
                # Check for long parameter list
                if len(node.args.args) > 5:
                    self.metrics.code_smells.append({
                        'type': 'long_parameter_list',
                        'function': node.name,
                        'count': len(node.args.args)
                    })

    def _check_naming_conventions(self, node: ast.AST) -> None:
        """Check Python naming conventions."""
        patterns = {
            'class': r'^[A-Z][a-zA-Z0-9]*$',
            'function': r'^[a-z_][a-z0-9_]*$',
            'variable': r'^[a-z_][a-z0-9_]*$',
            'constant': r'^[A-Z_][A-Z0-9_]*$'
        }
        
        for node in ast.walk(node):
            if isinstance(node, ast.ClassDef):
                if not re.match(patterns['class'], node.name):
                    self.metrics.naming_violations.append({
                        'type': 'class',
                        'name': node.name,
                        'suggestion': f"Class names should use CapWords convention"
                    })
            
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if not re.match(patterns['function'], node.name):
                    self.metrics.naming_violations.append({
                        'type': 'function',
                        'name': node.name,
                        'suggestion': f"Function names should be lowercase with underscores"
                    })

    def _detect_duplicate_code(self, node: ast.AST) -> None:
        """Detect potential duplicate code blocks."""
        for node in ast.walk(node):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                body = ast.unparse(node)
                self.code_blocks[body] += 1
        
        for block, count in self.code_blocks.items():
            if count > 1 and len(block.splitlines()) > 3:
                self.metrics.duplicate_code_blocks.append({
                    'code': block,
                    'occurrences': count
                })

    def _generate_visualizations(self) -> Dict[str, str]:
        """Generate visualizations for code metrics."""
        visualizations = {}
        
        # Complexity distribution
        plt.figure(figsize=(10, 6))
        plt.hist([self.metrics.complexity], bins=20)
        plt.title('Code Complexity Distribution')
        plt.xlabel('Cyclomatic Complexity')
        plt.ylabel('Frequency')
        visualizations['complexity'] = self._save_plot_to_base64()
        
        # Maintainability index trend
        plt.figure(figsize=(10, 6))
        plt.plot([self.metrics.maintainability_index], marker='o')
        plt.title('Maintainability Index')
        plt.ylabel('Index Value')
        plt.axhline(y=20, color='r', linestyle='--', label='Poor')
        plt.axhline(y=40, color='y', linestyle='--', label='Fair')
        plt.axhline(y=60, color='g', linestyle='--', label='Good')
        plt.legend()
        visualizations['maintainability'] = self._save_plot_to_base64()
        
        return visualizations

    def _save_plot_to_base64(self) -> str:
        """Save matplotlib plot to base64 string."""
        buf = io.BytesIO()
        plt.savefig(buf, format='png')
        plt.close()
        buf.seek(0)
        return base64.b64encode(buf.getvalue()).decode('utf-8')

    def _generate_suggestions(self) -> List[str]:
        """Generate improvement suggestions based on analysis."""
        suggestions = []
        
        # Complexity suggestions
        if self.metrics.complexity > 10:
            suggestions.append(f"High cyclomatic complexity ({self.metrics.complexity}). Consider breaking down complex functions.")
        
        # Maintainability suggestions
        if self.metrics.maintainability_index < 20:
            suggestions.append("Very low maintainability index. Code needs significant refactoring.")
        elif self.metrics.maintainability_index < 40:
            suggestions.append("Low maintainability index. Consider improving code structure and documentation.")
        
        # Naming convention suggestions
        for violation in self.metrics.naming_violations:
            suggestions.append(f"Naming convention violation: {violation['name']} - {violation['suggestion']}")
        
        # Duplicate code suggestions
        if self.metrics.duplicate_code_blocks:
            suggestions.append(f"Found {len(self.metrics.duplicate_code_blocks)} duplicate code blocks. Consider refactoring into shared functions.")
        
        # Code smell suggestions
        for smell in self.metrics.code_smells:
            if smell['type'] == 'too_many_instance_vars':
                suggestions.append(f"Class {smell['class']} has too many instance variables ({smell['count']}). Consider breaking it down.")
            elif smell['type'] == 'long_parameter_list':
                suggestions.append(f"Function {smell['function']} has too many parameters ({smell['count']}). Consider using a parameter object.")
        
        return suggestions

    def analyze_file(self, file_path: str) -> Dict[str, Any]:
        """Analyze a Python file and return documentation and metrics.
        
        Args:
            file_path (str): Path to the Python file to analyze
            
        Returns:
            Dict[str, Any]: Analysis results including documentation, metrics, and suggestions
            
        Raises:
            FileNotFoundError: If the file doesn't exist
            SyntaxError: If the file contains syntax errors
            ValueError: If the file is empty or not a Python file
        """
        try:
            # Check if file exists and is readable
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            if not os.access(file_path, os.R_OK):
                raise PermissionError(f"No read permission for file: {file_path}")
            
            # Check if file is empty
            if os.path.getsize(file_path) == 0:
                raise ValueError(f"File is empty: {file_path}")
            
            # Check if file has .py extension
            if not file_path.endswith('.py'):
                raise ValueError(f"File must have .py extension: {file_path}")
            
            # Initialize analyzer
            analyzer = CodeAnalyzer(file_path)
            
            # Generate documentation
            documentation = analyzer.generate_documentation()
            
            # Calculate metrics
            analyzer._calculate_metrics(analyzer.tree)
            
            # Generate visualizations
            visualizations = analyzer._generate_visualizations()
            
            # Generate suggestions
            suggestions = analyzer._generate_suggestions()
            
            return {
                'documentation': documentation,
                'metrics': {
                    'complexity': analyzer.metrics.complexity,
                    'maintainability_index': analyzer.metrics.maintainability_index,
                    'lines_of_code': analyzer.metrics.lines_of_code,
                    'comment_ratio': analyzer.metrics.comment_ratio,
                    'avg_function_length': analyzer.metrics.avg_function_length,
                    'max_nesting_depth': analyzer.metrics.max_nesting_depth
                },
                'issues': {
                    'naming_violations': analyzer.metrics.naming_violations,
                    'duplicate_code_blocks': analyzer.metrics.duplicate_code_blocks,
                    'too_many_returns': analyzer.metrics.too_many_returns,
                    'too_many_instance_vars': analyzer.metrics.too_many_instance_vars,
                    'code_smells': analyzer.metrics.code_smells
                },
                'visualizations': visualizations,
                'suggestions': suggestions
            }
            
        except SyntaxError as e:
            raise SyntaxError(f"Syntax error in {file_path}: {str(e)}")
        except Exception as e:
            raise Exception(f"Error analyzing {file_path}: {str(e)}")

def main():
    st.title("Code Analysis Dashboard")
    
    # File uploader
    uploaded_file = st.file_uploader("Choose a Python file", type="py")
    
    if uploaded_file is not None:
        try:
            # Read the file content
            file_content = uploaded_file.getvalue().decode("utf-8")
            
            # Save to temporary file
            temp_file = "temp_analysis.py"
            with open(temp_file, "w") as f:
                f.write(file_content)
            
            # Initialize analyzer
            analyzer = CodeAnalyzer(temp_file)
            
            # Generate documentation
            documentation = analyzer.generate_documentation()
            
            # Calculate metrics
            analyzer._calculate_metrics(analyzer.tree)
            
            # Generate visualizations
            visualizations = analyzer._generate_visualizations()
            
            # Generate suggestions
            suggestions = analyzer._generate_suggestions()
            
            # Display results
            st.header("Documentation")
            st.markdown(documentation)
            
            st.header("Metrics")
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Complexity", analyzer.metrics.complexity)
                st.metric("Maintainability Index", f"{analyzer.metrics.maintainability_index:.2f}")
            with col2:
                st.metric("Lines of Code", analyzer.metrics.lines_of_code)
                st.metric("Comment Ratio", f"{analyzer.metrics.comment_ratio:.2%}")
            
            st.header("Visualizations")
            for name, img_data in visualizations.items():
                st.image(f"data:image/png;base64,{img_data}")
            
            st.header("Suggestions")
            for suggestion in suggestions:
                st.warning(suggestion)
            
            # Clean up
            os.remove(temp_file)
            
        except Exception as e:
            st.error(f"Error analyzing file: {str(e)}")

if __name__ == "__main__":
    main() 