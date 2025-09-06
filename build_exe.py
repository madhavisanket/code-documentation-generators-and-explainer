import PyInstaller.__main__
import os
import sys

def build_executable():
    # Get the current directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Define the paths
    code_explainer_path = os.path.join(current_dir, 'code_explainer.py')
    icon_path = os.path.join(current_dir, 'icon.ico')  # You can add an icon file if desired
    
    # PyInstaller arguments
    pyinstaller_args = [
        'code_explainer.py',  # Main script
        '--name=CodeExplainer',  # Name of the executable
        '--onefile',  # Create a single executable
        '--windowed',  # Don't show console window
        '--add-data=requirements.txt;.',  # Include requirements file
        '--clean',  # Clean PyInstaller cache
        '--noconfirm',  # Replace output directory without asking
    ]
    
    # Add icon if it exists
    if os.path.exists(icon_path):
        pyinstaller_args.append(f'--icon={icon_path}')
    
    # Add additional data files if needed
    pyinstaller_args.extend([
        '--add-data=README.md;.',
        '--add-data=LICENSE;.',
    ])
    
    # Run PyInstaller
    PyInstaller.__main__.run(pyinstaller_args)

if __name__ == '__main__':
    build_executable() 