import ast
import os
from pathlib import Path
import sys
from typing import List, Dict, Any, Set, Tuple
import glob
from collections import defaultdict
import re
from dataclasses import dataclass, field
import matplotlib.pyplot as plt
import numpy as np
from io import BytesIO
import base64
import math

@dataclass
class CodeQualityMetrics:
    """Metrics for code quality analysis."""
    complexity: int = 0
    lines_of_code: int = 0
    comment_ratio: float = 0.0
    docstring_ratio: float = 0.0
    max_line_length: int = 0
    avg_line_length: float = 0.0
    function_count: int = 0
    class_count: int = 0
    duplicate_code_blocks: int = 0
    naming_violations: int = 0
    cyclomatic_complexity: int = 0
    maintainability_index: float = 0.0
    high_complexity_functions: List[str] = field(default_factory=list)
    naming_violation_details: List[str] = field(default_factory=list)
    duplicate_block_details: List[str] = field(default_factory=list)

    def __post_init__(self):
        """Initialize any computed fields."""
        if self.complexity == 0:
            self.complexity = self.cyclomatic_complexity

class CodeMetrics:
    """Calculate various code metrics."""
    
    @staticmethod
    def calculate_complexity(node) -> int:
        """Calculate cyclomatic complexity for an AST node.
        
        The complexity is calculated as:
        1 (base) + number of branches + number of boolean operators
        
        Args:
            node: The AST node to analyze
            
        Returns:
            int: The cyclomatic complexity score
        """
        complexity = 1  # Base complexity
        
        for child in ast.walk(node):
            # Count control flow branches
            if isinstance(child, (ast.If, ast.While, ast.For, ast.ExceptHandler)):
                complexity += 1
                
                # Add complexity for boolean operations in conditions
                if isinstance(child, (ast.If, ast.While)):
                    test = child.test
                    if isinstance(test, ast.BoolOp):
                        # Each boolean operator adds 1 to complexity
                        # len(values) - 1 gives us the number of operators
                        complexity += len(test.values) - 1
                        
            elif isinstance(child, ast.Return):
                complexity += 1  # Multiple return statements increase complexity
        
        return complexity
    
    @staticmethod
    def calculate_loc_metrics(code: str) -> Dict[str, int]:
        """Calculate lines of code metrics.
        
        Returns:
            Dict with metrics:
            - total_lines: Total lines in file
            - code_lines: Lines containing code
            - comment_lines: Lines containing comments
            - blank_lines: Empty lines
            - docstring_lines: Lines in docstrings
        """
        lines = code.split('\n')
        metrics = {
            'total_lines': len(lines),
            'code_lines': 0,
            'comment_lines': 0,
            'blank_lines': 0,
            'docstring_lines': 0
        }
        
        in_docstring = False
        docstring_quotes = 0
        
        for line in lines:
            stripped = line.strip()
            if not stripped:
                metrics['blank_lines'] += 1
            elif stripped.startswith('#'):
                metrics['comment_lines'] += 1
            elif '"""' in stripped or "'''" in stripped:
                metrics['docstring_lines'] += 1
                docstring_quotes += stripped.count('"""') + stripped.count("'''")
                in_docstring = docstring_quotes % 2 == 1
            elif in_docstring:
                metrics['docstring_lines'] += 1
            else:
                metrics['code_lines'] += 1
        
        return metrics
    
    @staticmethod
    def calculate_maintainability_metrics(node, code: str) -> Dict[str, Any]:
        """Calculate maintainability metrics.
        
        Returns:
            Dict with metrics:
            - max_line_length: Length of longest line
            - avg_line_length: Average line length
            - max_function_length: Most lines in a function
            - avg_function_length: Average function length
            - max_class_length: Most lines in a class
            - nested_depth: Maximum nesting depth
        """
        lines = code.split('\n')
        metrics = {
            'max_line_length': max(len(line) for line in lines),
            'avg_line_length': sum(len(line) for line in lines) / len(lines),
            'max_function_length': 0,
            'function_lengths': [],
            'max_class_length': 0,
            'class_lengths': [],
            'nested_depth': 0
        }
        
        for node in ast.walk(node):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                length = node.end_lineno - node.lineno
                metrics['function_lengths'].append(length)
                metrics['max_function_length'] = max(metrics['max_function_length'], length)
            elif isinstance(node, ast.ClassDef):
                length = node.end_lineno - node.lineno
                metrics['class_lengths'].append(length)
                metrics['max_class_length'] = max(metrics['max_class_length'], length)
        
        if metrics['function_lengths']:
            metrics['avg_function_length'] = sum(metrics['function_lengths']) / len(metrics['function_lengths'])
        if metrics['class_lengths']:
            metrics['avg_class_length'] = sum(metrics['class_lengths']) / len(metrics['class_lengths'])
        
        return metrics

class CodeQualityAnalyzer:
    """Analyze code quality and suggest improvements."""
    
    NAMING_CONVENTIONS = {
        'class': r'^[A-Z][a-zA-Z0-9]*$',  # PascalCase
        'function': r'^[a-z][a-zA-Z0-9_]*$',  # snake_case
        'variable': r'^[a-z][a-zA-Z0-9_]*$',  # snake_case
        'constant': r'^[A-Z][A-Z0-9_]*$',  # UPPER_CASE
        'method': r'^[a-z][a-zA-Z0-9_]*$',  # snake_case
        'private': r'^_[a-z][a-zA-Z0-9_]*$',  # _leading_underscore
        'protected': r'^__[a-z][a-zA-Z0-9_]*$'  # __double_underscore
    }
    
    @staticmethod
    def check_naming_convention(name: str, convention_type: str) -> bool:
        """Check if a name follows Python naming conventions.
        
        Args:
            name: The identifier to check
            convention_type: Type of convention to check against
            
        Returns:
            bool: True if name follows convention, False otherwise
        """
        # Skip special methods
        if name.startswith('__') and name.endswith('__'):
            return True
            
        pattern = CodeQualityAnalyzer.NAMING_CONVENTIONS.get(convention_type)
        if not pattern:
            return True
            
        return bool(re.match(pattern, name))
    
    @staticmethod
    def find_duplicate_code(node, min_lines: int = 5) -> List[Tuple[str, int, int]]:
        """Find duplicate code blocks."""
        duplicates = []
        blocks = defaultdict(list)
        
        for child in ast.walk(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                # Get function body as string
                body = ast.unparse(child.body)
                if len(body.split('\n')) >= min_lines:
                    blocks[body].append((child.name, child.lineno))
        
        for body, locations in blocks.items():
            if len(locations) > 1:
                duplicates.append((body, locations))
        
        return duplicates
    
    @staticmethod
    def calculate_maintainability_index(complexity, lines_of_code, comment_ratio):
        """Calculate maintainability index using a modified formula.
        
        Formula components:
        - Volume: lines * log2(complexity)
        - Effort: volume / comment_ratio
        - Final score: 171 - 5.2 * ln(effort) - 0.23 * complexity - 16.2 * ln(lines)
        
        Returns:
            float: Maintainability index between 0-100
        """
        try:
            # Ensure valid input values
            complexity = max(1, min(50, complexity))  # Cap complexity
            lines_of_code = max(1, lines_of_code)
            comment_ratio = max(0.01, min(1.0, comment_ratio))
            
            # Calculate components with safeguards
            volume = lines_of_code * math.log2(complexity)
            effort = volume / comment_ratio
            
            # Calculate maintainability index with better bounds
            raw_mi = 171 - 5.2 * math.log(max(1, effort)) - 0.23 * complexity - 16.2 * math.log(lines_of_code)
            
            # Normalize to 0-100 scale
            return max(0, min(100, raw_mi * 100 / 171))
        except Exception as e:
            print(f"Error calculating maintainability index: {str(e)}")
            return 50  # Return moderate score on error
    
    @staticmethod
    def analyze_function(node) -> List[str]:
        """Analyze a function for potential improvements."""
        suggestions = []
        
        # Check function length
        length = node.end_lineno - node.lineno
        if length > 30:
            suggestions.append(f"Function '{node.name}' is {length} lines long. Consider breaking it into smaller functions.")
        
        # Check number of arguments
        arg_count = len(node.args.args)
        if arg_count > 5:
            suggestions.append(f"Function '{node.name}' has {arg_count} parameters. Consider grouping related parameters into a class or using keyword arguments.")
        
        # Check for docstring
        if not ast.get_docstring(node):
            suggestions.append(f"Function '{node.name}' lacks a docstring.")
        
        # Check naming convention
        if not CodeQualityAnalyzer.check_naming_convention(node.name, 'function'):
            suggestions.append(f"Function '{node.name}' doesn't follow Python naming conventions (should be lowercase with underscores).")
        
        # Check for too many return statements
        return_count = sum(1 for n in ast.walk(node) if isinstance(n, ast.Return))
        if return_count > 3:
            suggestions.append(f"Function '{node.name}' has {return_count} return statements. Consider simplifying the control flow.")
        
        return suggestions
    
    @staticmethod
    def analyze_class(node) -> List[str]:
        """Analyze a class for potential improvements."""
        suggestions = []
        
        # Check class length
        length = node.end_lineno - node.lineno
        if length > 200:
            suggestions.append(f"Class '{node.name}' is {length} lines long. Consider splitting it into smaller classes.")
        
        # Check method count
        methods = [n for n in ast.walk(node) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        if len(methods) > 10:
            suggestions.append(f"Class '{node.name}' has {len(methods)} methods. Consider splitting responsibilities into separate classes.")
        
        # Check for docstring
        if not ast.get_docstring(node):
            suggestions.append(f"Class '{node.name}' lacks a docstring.")
        
        # Check naming convention
        if not CodeQualityAnalyzer.check_naming_convention(node.name, 'class'):
            suggestions.append(f"Class '{node.name}' doesn't follow Python naming conventions (should be PascalCase).")
        
        # Check for too many instance variables
        instance_vars = sum(1 for n in ast.walk(node) if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name))
        if instance_vars > 10:
            suggestions.append(f"Class '{node.name}' has {instance_vars} instance variables. Consider grouping related variables into separate classes.")
        
        return suggestions

class CodeAnalyzer(ast.NodeVisitor):
    """Analyzes Python code and generates explanations."""
    
    def __init__(self):
        self.classes: List[Dict[str, Any]] = []
        self.functions: List[Dict[str, Any]] = []
        self.imports: List[str] = []
        self.dependencies: Set[str] = set()
        self.current_class = None
        self.current_function = None
        self.current_file = ""
        self.metrics = CodeQualityMetrics()
        self.quality_analyzer = CodeQualityAnalyzer()
        self.suggestions: Dict[str, List[str]] = defaultdict(list)
        self.errors = []
    
    def visit_Import(self, node):
        """Process import statements."""
        for name in node.names:
            self.imports.append(name.name)
            self.dependencies.add(name.name.split('.')[0])
        self.generic_visit(node)
    
    def visit_ImportFrom(self, node):
        """Process from ... import statements."""
        module = node.module if node.module else ""
        for name in node.names:
            self.imports.append(f"{module}.{name.name}")
            if module:
                self.dependencies.add(module.split('.')[0])
        self.generic_visit(node)
    
    def visit_ClassDef(self, node):
        """Process class definitions."""
        try:
            old_class = self.current_class
            self.current_class = node.name
            
            # Analyze class quality
            suggestions = self.quality_analyzer.analyze_class(node)
            if suggestions:
                self.suggestions[self.current_file].extend(suggestions)
            
            class_info = {
                'name': node.name,
                'docstring': ast.get_docstring(node) or '',
                'methods': [],
                'bases': [base.id for base in node.bases if isinstance(base, ast.Name)],
                'attributes': [],
                'decorators': [d.id for d in node.decorator_list if isinstance(d, ast.Name)],
                'complexity': self.calculate_complexity(node),
                'source_file': self.current_file
            }
            
            self.classes.append(class_info)
            self.current_class = class_info
            
            # Visit all child nodes
            self.generic_visit(node)
            self.current_class = old_class
            
        except Exception as e:
            self.errors.append(f"Error analyzing class {node.name}: {str(e)}")
    
    def visit_AnnAssign(self, node):
        """Process annotated assignments (type hints)."""
        if self.current_class and isinstance(node.target, ast.Name):
            attr_name = node.target.id
            if hasattr(node.annotation, 'id'):
                type_hint = node.annotation.id
            elif isinstance(node.annotation, ast.Subscript):
                type_hint = self._get_type_hint(node.annotation)
            else:
                type_hint = "Any"
            self.metrics.classes[self.current_class]['attributes'].append((attr_name, type_hint))
        self.generic_visit(node)
    
    def _get_type_hint(self, node):
        """Extract type hint from annotation."""
        if isinstance(node.value, ast.Name):
            return node.value.id
        return "Any"
    
    def visit_AsyncFunctionDef(self, node):
        """Process async function definitions."""
        try:
            self.analyze_function(node, is_async=True)
        except Exception as e:
            self.errors.append(f"Error analyzing async function {node.name}: {str(e)}")
    
    def visit_FunctionDef(self, node):
        """Process function definitions."""
        try:
            # Analyze function quality
            suggestions = self.quality_analyzer.analyze_function(node)
            if suggestions:
                self.suggestions[self.current_file].extend(suggestions)
            
            args = []
            for arg in node.args.args:
                args.append(arg.arg)
            if node.args.vararg:
                args.append(f"*{node.args.vararg.arg}")
            if node.args.kwarg:
                args.append(f"**{node.args.kwarg.arg}")
            
            func_info = {
                'name': node.name,
                'docstring': ast.get_docstring(node),
                'args': args,
                'is_async': isinstance(node, ast.AsyncFunctionDef),
                'class': self.current_class['name'] if self.current_class else None,
                'complexity': self.calculate_complexity(node),
                'source_file': self.current_file
            }
            
            if self.current_class:
                self.current_class['methods'].append(func_info)
            else:
                self.functions.append(func_info)
                
            self.generic_visit(node)
            
        except Exception as e:
            self.errors.append(f"Error analyzing function {node.name}: {str(e)}")

    def analyze_file(self, file_path):
        """Analyze a Python source file and collect code quality metrics.
        
        Args:
            file_path (str): Path to the Python file to analyze
            
        Returns:
            CodeQualityMetrics: Collected metrics for the file
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                code = f.read()
            
            try:
                tree = ast.parse(code)
            except SyntaxError as e:
                self.errors.append(f"Syntax error in {file_path}: {str(e)}")
                return None
            
            metrics = CodeQualityMetrics()
            
            # Basic metrics
            metrics.lines_of_code = len(code.splitlines())
            metrics.comment_lines = len([l for l in code.splitlines() if l.strip().startswith('#')])
            metrics.docstring_lines = self.count_docstrings(tree)
            
            if metrics.lines_of_code > 0:
                metrics.comment_ratio = ((metrics.comment_lines + metrics.docstring_lines) / metrics.lines_of_code) * 100
            
            # Complexity metrics
            total_complexity = 0
            functions = []
            classes = []
            
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    complexity = self.calculate_complexity(node)
                    total_complexity += complexity
                    functions.append(node.name)
                    if complexity > 10:
                        metrics.high_complexity_functions.append(f"{node.name} (complexity: {complexity})")
                    
                elif isinstance(node, ast.ClassDef):
                    classes.append(node.name)
            
            metrics.total_functions = len(functions)
            metrics.total_classes = len(classes)
            
            if metrics.total_functions > 0:
                metrics.complexity = total_complexity / metrics.total_functions
            
            # Maintainability metrics
            metrics.maintainability_index = self.calculate_maintainability_index(code)
            
            # Naming convention checks
            metrics.naming_violations = 0
            for func in functions:
                if not func.islower() or not func.replace('_', '').isalnum():
                    metrics.naming_violations += 1
                    metrics.naming_violation_details.append(f"Function '{func}' violates PEP 8 naming conventions")
                
            for cls in classes:
                if not cls[0].isupper() or not cls.replace('_', '').isalnum():
                    metrics.naming_violations += 1
                    metrics.naming_violation_details.append(f"Class '{cls}' violates PEP 8 naming conventions")
            
            # Code duplication check (simple implementation)
            lines = code.splitlines()
            for i in range(len(lines)):
                for j in range(i + 1, len(lines)):
                    if lines[i].strip() and lines[i] == lines[j]:
                        metrics.duplicate_blocks += 1
                        metrics.duplicate_block_details.append(f"Duplicate line found: {lines[i]}")
            
            return metrics
            
        except Exception as e:
            self.errors.append(f"Error analyzing {file_path}: {str(e)}")
            return None

    def count_docstrings(self, tree):
        """Count the number of lines in docstrings."""
        count = 0
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.Module)):
                if ast.get_docstring(node):
                    count += len(ast.get_docstring(node).splitlines())
        return count

    def calculate_complexity(self, node: ast.AST) -> int:
        """Calculate cyclomatic complexity for an AST node.
        
        The complexity is calculated as:
        1 (base) + number of branches + number of boolean operators + number of returns - 1
        
        Args:
            node: The AST node to analyze
            
        Returns:
            int: The cyclomatic complexity score
        """
        complexity = 1  # Base complexity
        returns = 0
        
        for child in ast.walk(node):
            # Count control flow branches
            if isinstance(child, (ast.If, ast.While, ast.For, ast.ExceptHandler)):
                complexity += 1
                
                # Add complexity for boolean operations in conditions
                if isinstance(child, (ast.If, ast.While)):
                    test = child.test
                    if isinstance(test, ast.BoolOp):
                        # Each boolean operator adds 1 to complexity
                        # len(values) - 1 gives us the number of operators
                        complexity += len(test.values) - 1
                        
            elif isinstance(child, ast.Return):
                returns += 1
        
        # Add returns to complexity, but subtract 1 since one return is normal
        complexity += max(0, returns - 1)
        
        return complexity

    def analyze_complexity_metrics(self, node: ast.AST) -> Dict[str, Any]:
        """Analyze complexity metrics for a node.
        
        Args:
            node: AST node to analyze
            
        Returns:
            Dict containing:
            - complexity: Cyclomatic complexity score
            - branches: Number of control flow branches
            - returns: Number of return statements
            - boolean_ops: Number of boolean operations
        """
        metrics = {
            'complexity': 1,
            'branches': 0,
            'returns': 0,
            'boolean_ops': 0
        }
        
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.ExceptHandler)):
                metrics['branches'] += 1
                
                if isinstance(child, (ast.If, ast.While)):
                    test = child.test
                    if isinstance(test, ast.BoolOp):
                        metrics['boolean_ops'] += len(test.values) - 1
                        
            elif isinstance(child, ast.Return):
                metrics['returns'] += 1
        
        # Calculate final complexity
        metrics['complexity'] = (
            1 +  # Base complexity
            metrics['branches'] +  # Each branch adds 1
            metrics['boolean_ops'] +  # Each boolean operator adds 1
            max(0, metrics['returns'] - 1)  # Subtract 1 since one return is normal
        )
        
        return metrics

    def format_metrics(self, metrics):
        """Format code quality metrics into a readable string.
        
        Args:
            metrics (CodeQualityMetrics): The metrics to format
            
        Returns:
            str: Formatted metrics string
        """
        try:
            lines = []
            lines.append("Code Quality Insights:")
            lines.append("-" * 40)
            
            # Format complexity metrics
            if metrics.complexity > 0:
                lines.append(f"Average Cyclomatic Complexity: {metrics.complexity:.1f}")
            
            # Format naming violations
            if metrics.naming_violations > 0:
                lines.append(f"Total Naming Convention Violations: {metrics.naming_violations}")
                for violation in metrics.naming_violation_details:
                    lines.append(f"  - {violation}")
            else:
                lines.append("Total Naming Convention Violations: 0")
                
            # Format code duplication
            if metrics.duplicate_blocks > 0:
                lines.append(f"Total Duplicate Code Blocks: {metrics.duplicate_blocks}")
                for block in metrics.duplicate_block_details:
                    lines.append(f"  - {block}")
            else:
                lines.append("Total Duplicate Code Blocks: 0")
                
            # Format maintainability
            if metrics.maintainability_index > 0:
                lines.append(f"Average Maintainability Index: {metrics.maintainability_index:.1f}/100")
                if metrics.maintainability_index < 20:
                    lines.append("  Warning: Very low maintainability - code needs significant refactoring")
                elif metrics.maintainability_index < 40:
                    lines.append("  Warning: Low maintainability - consider refactoring complex sections")
                
            # Add any errors encountered
            if self.errors:
                lines.append("\nErrors/Warnings:")
                for error in self.errors:
                    lines.append(f"  - {error}")
                
            return "\n".join(lines)
            
        except Exception as e:
            self.errors.append(f"Error formatting metrics: {str(e)}")
            return "Error formatting code quality metrics"

def format_complexity(complexity: int) -> str:
    """Format complexity with a color indicator."""
    if complexity <= 5:
        return f"{complexity} (Low)"
    elif complexity <= 10:
        return f"{complexity} (Medium)"
    else:
        return f"{complexity} (High)"

def format_metrics(metrics: Dict[str, Any]) -> List[str]:
    """Format metrics into readable strings.
    
    Args:
        metrics: Dictionary of metrics
        
    Returns:
        List[str]: Formatted metric strings
    """
    lines = []
    
    # Format LOC metrics
    if 'total_lines' in metrics:
        total = metrics['total_lines']
        if total > 0:  # Avoid division by zero
            lines.extend([
                f"Lines of Code:",
                f"  Total: {total}",
                f"  Code: {metrics['code_lines']} ({metrics['code_lines']/total*100:.1f}%)",
                f"  Comments: {metrics['comment_lines']} ({metrics['comment_lines']/total*100:.1f}%)",
                f"  Docstrings: {metrics['docstring_lines']} ({metrics['docstring_lines']/total*100:.1f}%)",
                f"  Blank: {metrics['blank_lines']} ({metrics['blank_lines']/total*100:.1f}%)"
            ])
    
    # Format maintainability metrics
    if 'max_line_length' in metrics:
        lines.extend([
            f"\nMaintainability Metrics:",
            f"  Maximum line length: {metrics['max_line_length']} characters",
            f"  Average line length: {metrics['avg_line_length']:.1f} characters",
            f"  Maximum function length: {metrics['max_function_length']} lines",
            f"  Average function length: {metrics.get('avg_function_length', 0):.1f} lines",
            f"  Maximum class length: {metrics['max_class_length']} lines",
            f"  Average class length: {metrics.get('avg_class_length', 0):.1f} lines"
        ])
    
    return lines

def generate_complexity_chart(complexities: List[int]) -> str:
    """Generate a complexity distribution chart.
    
    Args:
        complexities: List of complexity scores
        
    Returns:
        str: Base64 encoded PNG image of the chart
    """
    try:
        plt.figure(figsize=(10, 6))
        plt.hist(complexities, bins=10, edgecolor='black')
        plt.title('Function Complexity Distribution')
        plt.xlabel('Cyclomatic Complexity')
        plt.ylabel('Number of Functions')
        plt.grid(True, alpha=0.3)
        
        # Save plot to base64 string
        buffer = BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight')
        buffer.seek(0)
        plt.close()
        return base64.b64encode(buffer.read()).decode()
    except Exception as e:
        print(f"Error generating complexity chart: {str(e)}")
        return ""

def generate_maintainability_chart(metrics: List[CodeQualityMetrics]) -> str:
    """Generate a maintainability index chart.
    
    Args:
        metrics: List of CodeQualityMetrics objects
        
    Returns:
        str: Base64 encoded PNG image of the chart
    """
    try:
        indices = [m.maintainability_index for m in metrics]
        plt.figure(figsize=(10, 6))
        plt.plot(range(len(indices)), indices, 'o-')
        plt.title('Maintainability Index Over Time')
        plt.xlabel('File Index')
        plt.ylabel('Maintainability Index')
        plt.grid(True, alpha=0.3)
        
        # Add reference lines
        plt.axhline(y=20, color='r', linestyle='--', label='Poor')
        plt.axhline(y=40, color='y', linestyle='--', label='Fair')
        plt.axhline(y=60, color='g', linestyle='--', label='Good')
        plt.legend()
        
        # Save plot to base64 string
        buffer = BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight')
        buffer.seek(0)
        plt.close()
        return base64.b64encode(buffer.read()).decode()
    except Exception as e:
        print(f"Error generating maintainability chart: {str(e)}")
        return ""

def analyze_files(file_patterns: List[str]) -> str:
    """Analyze multiple Python files and generate a comprehensive report."""
    try:
        analyzer = CodeAnalyzer()
        files_analyzed = []
        file_metrics = {}
        all_complexities = []
        quality_metrics = []
        
        # Process all files matching the patterns
        for pattern in file_patterns:
            for file_path in glob.glob(pattern, recursive=True):
                if not file_path.endswith('.py'):
                    continue
                    
                try:
                    # Analyze the file and get metrics
                    metrics = analyzer.analyze_file(file_path)
                    files_analyzed.append(file_path)
                    
                    # Calculate metrics for this file
                    with open(file_path, 'r', encoding='utf-8') as f:
                        code = f.read()
                    tree = ast.parse(code)
                    
                    loc_metrics = CodeMetrics.calculate_loc_metrics(code)
                    maintainability_metrics = CodeMetrics.calculate_maintainability_metrics(tree, code)
                    file_metrics[file_path] = {**loc_metrics, **maintainability_metrics}
                    
                    # Collect complexities for visualization
                    for node in ast.walk(tree):
                        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                            all_complexities.append(CodeMetrics.calculate_complexity(node))
                    
                    # Calculate quality metrics
                    metrics = CodeQualityMetrics(
                        complexity=sum(all_complexities),
                        lines_of_code=loc_metrics['code_lines'],
                        comment_ratio=loc_metrics['comment_lines'] / loc_metrics['total_lines'],
                        docstring_ratio=loc_metrics['docstring_lines'] / loc_metrics['total_lines'],
                        max_line_length=maintainability_metrics['max_line_length'],
                        avg_line_length=maintainability_metrics['avg_line_length'],
                        function_count=len([n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]),
                        class_count=len([n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]),
                        duplicate_code_blocks=len(CodeQualityAnalyzer.find_duplicate_code(tree)),
                        naming_violations=0,  # Would need to implement this
                        cyclomatic_complexity=sum(all_complexities),
                        maintainability_index=CodeQualityAnalyzer.calculate_maintainability_index(
                            sum(all_complexities),
                            loc_metrics['code_lines'],
                            loc_metrics['comment_lines'] / loc_metrics['total_lines']
                        )
                    )
                    quality_metrics.append(metrics)
                    
                except Exception as e:
                    print(f"Error analyzing {file_path}: {str(e)}")
        
        # Generate report
        report = []
        
        # Summary section
        report.append("Code Analysis Report")
        report.append("=" * 80)
        report.append(f"\nFiles Analyzed: {len(files_analyzed)}")
        report.append(f"Total Classes: {len(analyzer.classes)}")
        report.append(f"Total Functions: {len(analyzer.functions)}")
        report.append(f"External Dependencies: {', '.join(sorted(analyzer.dependencies))}\n")
        
        # Overall metrics
        total_metrics = defaultdict(int)
        for metrics in file_metrics.values():
            for key, value in metrics.items():
                if isinstance(value, (int, float)):
                    total_metrics[key] += value
        
        report.append("Overall Project Metrics:")
        report.append("-" * 40)
        report.extend([
            f"Total Lines: {total_metrics['total_lines']}",
            f"Code Lines: {total_metrics['code_lines']}",
            f"Comment Lines: {total_metrics['comment_lines']}",
            f"Documentation Coverage: {total_metrics['docstring_lines'] / total_metrics['total_lines'] * 100:.1f}%"
        ])
        
        # Generate and include charts
        complexity_chart = generate_complexity_chart(all_complexities)
        maintainability_chart = generate_maintainability_chart(quality_metrics)
        
        report.append("\nComplexity Distribution:")
        report.append(f"<img src='data:image/png;base64,{complexity_chart}' alt='Complexity Distribution'>")
        
        report.append("\nMaintainability Trend:")
        report.append(f"<img src='data:image/png;base64,{maintainability_chart}' alt='Maintainability Trend'>")
        
        # File-by-file metrics
        for file_path in sorted(files_analyzed):
            report.append(f"\nFile: {file_path}")
            report.append("-" * 40)
            report.extend(format_metrics(file_metrics[file_path]))
            
            # Add quality suggestions
            if file_path in analyzer.suggestions:
                report.append("\nSuggested Improvements:")
                for suggestion in analyzer.suggestions[file_path]:
                    report.append(f"- {suggestion}")
        
        # Imports section
        if analyzer.imports:
            report.append("\nImports:")
            report.append("-" * 40)
            for imp in sorted(analyzer.imports):
                report.append(f"- {imp}")
        
        # Classes section
        if analyzer.classes:
            report.append("\nClasses:")
            report.append("-" * 40)
            for cls in analyzer.classes:
                report.append(f"\nClass: {cls['name']}")
                report.append(f"Source: {cls['source_file']}")
                report.append(f"Complexity: {format_complexity(cls['complexity'])}")
                
                if cls['decorators']:
                    report.append(f"Decorators: @{', @'.join(cls['decorators'])}")
                if cls['bases']:
                    report.append(f"Inherits from: {', '.join(cls['bases'])}")
                if cls['docstring']:
                    docstring = cls['docstring'].strip().replace('\n', '\n  ')
                    report.append(f"Description: {docstring}")
                
                if cls['attributes']:
                    report.append("Attributes:")
                    for attr, type_hint in cls['attributes']:
                        report.append(f"  - {attr}: {type_hint}")
                
                if cls['methods']:
                    report.append("Methods:")
                    for method in cls['methods']:
                        method_sig = f"  - {method['name']}({', '.join(method['parameters'])})"
                        if method['is_async']:
                            method_sig = f"{method_sig} [async]"
                        report.append(method_sig)
                        report.append(f"    Complexity: {format_complexity(method['complexity'])}")
                        if method['docstring']:
                            docstring = method['docstring'].strip().replace('\n', '\n    ')
                            report.append(f"    {docstring}")
        
        # Standalone functions section
        if analyzer.functions:
            report.append("\nStandalone Functions:")
            report.append("-" * 40)
            for func in analyzer.functions:
                func_sig = f"\nFunction: {func['name']}({', '.join(func['parameters'])})"
                if func['is_async']:
                    func_sig = f"{func_sig} [async]"
                report.append(func_sig)
                report.append(f"Source: {func['source_file']}")
                report.append(f"Complexity: {format_complexity(func['complexity'])}")
                if func['docstring']:
                    report.append(f"Description: {func['docstring']}")
        
        return "\n".join(report)
    except Exception as e:
        return f"Error analyzing code: {str(e)}"

def main():
    """Run code analysis on Python files."""
    try:
        if len(sys.argv) > 1:
            file_patterns = sys.argv[1:]
        else:
            file_patterns = ['*.py']  # Default to all Python files in current directory
        
        print("\nCode Analysis Report")
        print("=" * 80 + "\n")
        
        all_files = []
        for pattern in file_patterns:
            all_files.extend(glob.glob(pattern, recursive=True))
        
        if not all_files:
            print("No Python files found to analyze.")
            return
        
        total_metrics = []
        total_classes = 0
        total_functions = 0
        imports = set()
        
        for file_path in all_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    code = f.read()
                
                tree = ast.parse(code)
                analyzer = CodeAnalyzer()
                analyzer.visit(tree)
                
                # Calculate metrics
                complexity = CodeMetrics.calculate_complexity(tree)
                loc_metrics = CodeMetrics.calculate_loc_metrics(code)
                maintainability_metrics = CodeMetrics.calculate_maintainability_metrics(tree, code)
                
                # Avoid division by zero in ratios
                total_lines = max(loc_metrics['total_lines'], 1)  # Ensure non-zero denominator
                comment_ratio = loc_metrics['comment_lines'] / total_lines
                docstring_ratio = loc_metrics['docstring_lines'] / total_lines
                
                # Quality analysis
                quality_analyzer = CodeQualityAnalyzer()
                duplicates = quality_analyzer.find_duplicate_code(tree)
                naming_violations = sum(1 for node in ast.walk(tree) 
                                     if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) 
                                     and not quality_analyzer.check_naming_convention(node.name, 'function'))
                
                metrics = CodeQualityMetrics(
                    complexity=complexity,
                    lines_of_code=loc_metrics['code_lines'],
                    comment_ratio=comment_ratio,
                    docstring_ratio=docstring_ratio,
                    max_line_length=maintainability_metrics['max_line_length'],
                    avg_line_length=maintainability_metrics['avg_line_length'],
                    function_count=len(analyzer.functions),
                    class_count=len(analyzer.classes),
                    duplicate_code_blocks=len(duplicates),
                    naming_violations=naming_violations,
                    cyclomatic_complexity=complexity,
                    maintainability_index=quality_analyzer.calculate_maintainability_index(
                        complexity,
                        loc_metrics['code_lines'],
                        loc_metrics['comment_lines'] / loc_metrics['total_lines']
                    )
                )
                
                total_metrics.append(metrics)
                total_classes += metrics.class_count
                total_functions += metrics.function_count
                imports.update(analyzer.imports)
                
            except Exception as e:
                print(f"Error analyzing {file_path}: {str(e)}")
                continue
        
        if not total_metrics:
            print("No valid metrics could be calculated. Please check your Python files.")
            return
        
        # Print summary
        print(f"Files Analyzed: {len(all_files)}")
        print(f"Total Classes: {total_classes}")
        print(f"Total Functions: {total_functions}")
        print(f"External Dependencies: {', '.join(sorted(imports))}\n")
        
        # Overall metrics
        total_loc = max(sum(m.lines_of_code for m in total_metrics), 1)  # Ensure non-zero
        total_comments = sum(m.comment_ratio * m.lines_of_code for m in total_metrics)
        
        print("Overall Project Metrics:")
        print("-" * 40)
        print(f"Total Lines: {total_loc}")
        print(f"Code Lines: {sum(m.lines_of_code for m in total_metrics)}")
        print(f"Comment Lines: {int(total_comments)}")
        print(f"Documentation Coverage: {(total_comments / total_loc * 100):.1f}%\n")
        
        try:
            # Generate and display charts
            print("Complexity Distribution:")
            complexity_chart = generate_complexity_chart([m.cyclomatic_complexity for m in total_metrics])
            print(complexity_chart)
            
            print("\nMaintainability Index Distribution:")
            maintainability_chart = generate_maintainability_chart(total_metrics)
            print(maintainability_chart)
        except Exception as e:
            print(f"Error generating charts: {str(e)}")
        
        # Code quality insights
        print("\nCode Quality Insights:")
        print("-" * 40)
        avg_complexity = sum(m.cyclomatic_complexity for m in total_metrics) / len(total_metrics)
        print(f"Average Cyclomatic Complexity: {avg_complexity:.1f}")
        print(f"Total Naming Convention Violations: {sum(m.naming_violations for m in total_metrics)}")
        print(f"Total Duplicate Code Blocks: {sum(m.duplicate_code_blocks for m in total_metrics)}")
        avg_maintainability = sum(m.maintainability_index for m in total_metrics) / len(total_metrics)
        print(f"Average Maintainability Index: {avg_maintainability:.1f}/100")
        
    except Exception as e:
        print(f"Error during analysis: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main() 