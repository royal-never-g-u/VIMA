import subprocess
import os
import tempfile
import uuid
import re
from datetime import datetime

class CodeExecutor:
    def __init__(self):
        # CodeExecutor now only executes code, no debugging functionality
        pass

    def _is_cobrapy_warning(self, stderr_message: str) -> bool:
        """
        Check if stderr contains only COBRApy warnings (not actual errors)
        
        Args:
            stderr_message: stderr output from Python execution
            
        Returns:
            bool: True if only COBRApy warnings, False if actual errors
        """
        if not stderr_message:
            return False
        
        # COBRApy warning patterns that should be ignored
        cobrapy_warning_patterns = [
            r"This model seems to have metCharge instead of metCharges field",
            r"No defined compartments in model.*Compartments will be deduced",
            r"Using regular expression found the following compartments",
            r"Warning:.*not found",
            r"UserWarning:",
            r"DeprecationWarning:",
            r"FutureWarning:"
        ]
        
        # Check if stderr contains only these warning patterns
        lines = stderr_message.strip().split('\n')
        for line in lines:
            line = line.strip()
            if not line:  # Skip empty lines
                continue
            
            # Check if this line matches any COBRApy warning pattern
            is_warning = False
            for pattern in cobrapy_warning_patterns:
                if re.search(pattern, line, re.IGNORECASE):
                    is_warning = True
                    break
            
            if not is_warning:
                # This line doesn't match any warning pattern, it's likely a real error
                return False
        
        # All non-empty lines matched warning patterns
        return True

    def _detect_missing_dependencies(self, error_message: str) -> list[str]:
        """
        Detect missing dependencies from error messages
        
        Args:
            error_message: Python error message
            
        Returns:
            list[str]: List of missing dependency packages
        """
        missing_packages = []
        
        # Common ModuleNotFoundError patterns
        module_not_found_patterns = [
            r"No module named ['\"]([^'\"]+)['\"]",
            r"ModuleNotFoundError: No module named ['\"]([^'\"]+)['\"]",
            r"ImportError: No module named ['\"]([^'\"]+)['\"]"
        ]
        
        # Check ModuleNotFoundError
        for pattern in module_not_found_patterns:
            matches = re.findall(pattern, error_message, re.IGNORECASE)
            for match in matches:
                # Filter out standard library modules
                if not self._is_standard_library_module(match):
                    missing_packages.append(match)
        
        # Check other ImportError patterns
        import_error_patterns = [
            r"ImportError: cannot import name ['\"]([^'\"]+)['\"] from ['\"]([^'\"]+)['\"]",
            r"ImportError: cannot import name ['\"]([^'\"]+)['\"]"
        ]
        
        for pattern in import_error_patterns:
            matches = re.findall(pattern, error_message, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    # If it's a tuple, take the first element (usually the module name)
                    module_name = match[0]
                else:
                    module_name = match
                if not self._is_standard_library_module(module_name):
                    missing_packages.append(module_name)
        
        # Remove duplicates and return
        return list(set(missing_packages))

    def _is_standard_library_module(self, module_name: str) -> bool:
        """
        Check if it's a Python standard library module
        
        Args:
            module_name: Module name
            
        Returns:
            bool: Whether it's a standard library module
        """
        import sys
        
        # Common standard library modules list
        standard_modules = {
            'os', 'sys', 're', 'json', 'datetime', 'time', 'random', 'math',
            'collections', 'itertools', 'functools', 'pathlib', 'tempfile',
            'subprocess', 'threading', 'multiprocessing', 'asyncio', 'logging',
            'argparse', 'configparser', 'csv', 'pickle', 'sqlite3', 'urllib',
            'http', 'socket', 'ssl', 'hashlib', 'base64', 'zlib', 'gzip',
            'shutil', 'glob', 'fnmatch', 'stat', 'pwd', 'grp', 'pipes',
            'signal', 'select', 'fcntl', 'termios', 'tty', 'pty', 'pwd',
            'crypt', 'spwd', 'grp', 'pwd', 'crypt', 'spwd', 'grp', 'pwd',
            'crypt', 'spwd', 'grp', 'pwd', 'crypt', 'spwd', 'grp', 'pwd'
        }
        
        # Check if it's in the standard library modules list
        if module_name in standard_modules:
            return True
        
        # Try to import the module, if it can be imported and the path contains standard library path, it's a standard library
        try:
            import importlib.util
            spec = importlib.util.find_spec(module_name)
            if spec and spec.origin:
                # Check if the module path is in the standard library path
                stdlib_paths = [os.path.dirname(os.__file__)]
                for stdlib_path in stdlib_paths:
                    if stdlib_path in spec.origin:
                        return True
        except:
            pass
        
        return False

    def _get_package_name(self, module_name: str) -> str:
        """
        Get pip package name from module name
        
        Args:
            module_name: Module name
            
        Returns:
            str: pip package name
        """
        # Common module name to package name mapping
        module_to_package = {
            'numpy': 'numpy',
            'pandas': 'pandas',
            'matplotlib': 'matplotlib',
            'seaborn': 'seaborn',
            'scipy': 'scipy',
            'sklearn': 'scikit-learn',
            'tensorflow': 'tensorflow',
            'torch': 'torch',
            'keras': 'keras',
            'plotly': 'plotly',
            'bokeh': 'bokeh',
            'altair': 'altair',
            'cobra': 'cobra',
            'cobrapy': 'cobrapy',
            'libsbml': 'python-libsbml',
            'libsbml': 'libsbml',
            'escher': 'escher',
            'metabotools': 'metabotools',
            'optlang': 'optlang',
            'pulp': 'pulp',
            'gurobipy': 'gurobipy',
            'cplex': 'cplex',
            'glpk': 'python-glpk',
            'glpk': 'glpk',
            'openpyxl': 'openpyxl',
            'xlsxwriter': 'xlsxwriter',
            'xlrd': 'xlrd',
            'xlwt': 'xlwt',
            'requests': 'requests',
            'urllib3': 'urllib3',
            'beautifulsoup4': 'beautifulsoup4',
            'bs4': 'beautifulsoup4',
            'lxml': 'lxml',
            'html5lib': 'html5lib',
            'selenium': 'selenium',
            'flask': 'flask',
            'django': 'django',
            'fastapi': 'fastapi',
            'uvicorn': 'uvicorn',
            'sqlalchemy': 'sqlalchemy',
            'psycopg2': 'psycopg2-binary',
            'pymongo': 'pymongo',
            'redis': 'redis',
            'celery': 'celery',
            'jinja2': 'jinja2',
            'markdown': 'markdown',
            'pillow': 'pillow',
            'opencv': 'opencv-python',
            'cv2': 'opencv-python',
            'imageio': 'imageio',
            'scikit-image': 'scikit-image',
            'nltk': 'nltk',
            'spacy': 'spacy',
            'gensim': 'gensim',
            'transformers': 'transformers',
            'torch': 'torch',
            'tensorflow': 'tensorflow',
            'jax': 'jax',
            'jaxlib': 'jaxlib',
            'langchain': 'langchain',
            'openai': 'openai',
            'anthropic': 'anthropic',
            'tiktoken': 'tiktoken',
            'chromadb': 'chromadb',
            'faiss': 'faiss-cpu',
            'faiss-gpu': 'faiss-gpu',
            'pinecone': 'pinecone-client',
            'weaviate': 'weaviate-client',
            'qdrant': 'qdrant-client',
            'milvus': 'pymilvus',
            'elasticsearch': 'elasticsearch',
            'pymongo': 'pymongo',
            'redis': 'redis',
            'sqlite3': None,  # stdlib
            'json': None,     # stdlib
            'csv': None,      # stdlib
            'pickle': None,   # stdlib
            'xml': None,      # stdlib
            'html': None,     # stdlib
            'urllib': None,   # stdlib
            'http': None,     # stdlib
            'socket': None,   # stdlib
            'ssl': None,      # stdlib
            'hashlib': None,  # stdlib
            'base64': None,   # stdlib
            'zlib': None,     # stdlib
            'gzip': None,     # stdlib
            'bz2': None,      # stdlib
            'lzma': None,     # stdlib
            'zipfile': None,  # stdlib
            'tarfile': None,  # stdlib
            'shutil': None,   # stdlib
            'glob': None,     # stdlib
            'fnmatch': None,  # stdlib
            'pathlib': None,  # stdlib
            'tempfile': None, # stdlib
            'subprocess': None, # stdlib
            'threading': None, # stdlib
            'multiprocessing': None, # stdlib
            'asyncio': None,  # stdlib
            'logging': None,  # stdlib
            'argparse': None, # stdlib
            'configparser': None, # stdlib
            'datetime': None, # stdlib
            'time': None,     # stdlib
            'calendar': None, # stdlib
            'random': None,   # stdlib
            'math': None,     # stdlib
            'statistics': None, # stdlib
            'decimal': None,  # stdlib
            'fractions': None, # stdlib
            'collections': None, # stdlib
            'itertools': None, # stdlib
            'functools': None, # stdlib
            'operator': None, # stdlib
            'enum': None,     # stdlib
            'typing': None,   # stdlib
            'dataclasses': None, # stdlib
            'abc': None,      # stdlib
            'copy': None,     # stdlib
            'pprint': None,   # stdlib
            'reprlib': None,  # stdlib
            'textwrap': None, # stdlib
            'string': None,   # stdlib
            're': None,       # stdlib
            'difflib': None,  # stdlib
            'unicodedata': None, # stdlib
            'stringprep': None, # stdlib
            'readline': None, # stdlib
            'rlcompleter': None, # stdlib
        }
        
        # If module name is in mapping, return corresponding package name
        if module_name in module_to_package:
            return module_to_package[module_name]
        
        # If no mapping found, usually module name is package name
        return module_name

    def _install_dependencies(self, packages: list[str]) -> tuple[bool, str]:
        """
        Install dependency packages using pip
        
        Args:
            packages: List of packages to install
            
        Returns:
            tuple[bool, str]: (success status, output message)
        """
        if not packages:
            return True, "No packages to install"
        
        print(f"\n📦 Detected missing packages: {', '.join(packages)}")
        print("🔧 Installing dependencies...")
        
        output = ""
        success_count = 0
        
        for package in packages:
            pip_package = self._get_package_name(package)
            
            if pip_package is None:
                print(f"⚠️  {package} is a standard library module, no installation needed")
                continue
            
            print(f"📥 Installing {pip_package}...")
            
            try:
                # Install package using pip
                result = subprocess.run(
                    ["pip3", "install", pip_package],
                    capture_output=True,
                    text=True,
                    timeout=120  # 2 minutes timeout
                )
                
                if result.returncode == 0:
                    print(f"✅ {pip_package} installed successfully")
                    output += f"[Package Install Success]: {pip_package}\n"
                    success_count += 1
                else:
                    print(f"❌ {pip_package} installation failed: {result.stderr}")
                    output += f"[Package Install Failed]: {pip_package} - {result.stderr}\n"
                    
            except subprocess.TimeoutExpired:
                print(f"⏰ {pip_package} installation timeout")
                output += f"[Package Install Timeout]: {pip_package}\n"
            except Exception as e:
                print(f"❌ {pip_package} installation error: {e}")
                output += f"[Package Install Error]: {pip_package} - {e}\n"
        
        if success_count == len(packages):
            print("🎉 All dependencies installed successfully!")
            return True, output
        elif success_count > 0:
            print(f"⚠️ Some dependencies installed successfully ({success_count}/{len(packages)})")
            return False, output
        else:
            print("❌ All dependency installations failed")
            return False, output



    def _execute_python_with_debug(self, py_path: str) -> tuple[str, bool]:
        """
        Execute Python file and return error if any
        
        Args:
            py_path: Python file path
            
        Returns:
            tuple[str, bool]: (output message, success status)
        """
        try:
            # Try to execute Python file
            result = subprocess.run(
                ["python3", py_path], 
                capture_output=True, 
                text=True, 
                timeout=300  # Increased timeout to 5 minutes for FBA analysis
            )
            
            output = f"[Python Output]:\n{result.stdout}"
            
            # Check for errors
            if result.stderr:
                output += f"\n[Python Error]:\n{result.stderr}"
                
                # Check if error is due to missing dependencies
                missing_dependencies = self._detect_missing_dependencies(result.stderr)
                
                if missing_dependencies:
                    print(f"\n🔍 Detected missing dependencies: {missing_dependencies}")
                    
                    # Try to install dependencies
                    install_success, install_output = self._install_dependencies(missing_dependencies)
                    output += f"\n[Package Installation]:\n{install_output}"
                    
                    if install_success:
                        print("🔄 Dependencies installed, re-executing code...")
                        
                        # Re-execute Python file
                        retry_result = subprocess.run(
                            ["python3", py_path], 
                            capture_output=True, 
                            text=True, 
                            timeout=30
                        )
                        
                        output += f"\n[Retry Python Output]:\n{retry_result.stdout}"
                        
                        if retry_result.stderr:
                            output += f"\n[Retry Python Error]:\n{retry_result.stderr}"
                            print("❌ Error persists after dependency installation")
                            return output, False
                        else:
                            print("✅ Code executed successfully after installing dependencies!")
                            return output, True
                    else:
                        print("❌ Dependency installation failed")
                        return output, False
                else:
                    # Check if this is a COBRApy warning (should be ignored)
                    if self._is_cobrapy_warning(result.stderr):
                        print("⚠️ COBRApy warnings detected, but code execution successful")
                        return output, True
                    else:
                        # Not a dependency error, return error message directly
                        print(f"❌ Code execution failed")
                        return output, False
            
            return output, True
            
        except subprocess.TimeoutExpired:
            error_msg = "Code execution timeout (30 seconds)"
            print(f"❌ {error_msg}")
            return error_msg, False
        except Exception as e:
            error_msg = f"Error executing Python file: {str(e)}"
            print(f"❌ {error_msg}")
            return error_msg, False

    def run(self, code_content: str, memory=None) -> str:
        """
        Execute the provided code content directly
        
        Args:
            code_content: Python code content to execute
            memory: Conversation memory (optional)
            
        Returns:
            str: Execution output or error message
        """
        try:
            if not code_content or not code_content.strip():
                return "Error: No code content provided for execution"
            
            print(f"🔧 CodeExecutor: Executing provided code content...")
            print(f"📝 Code length: {len(code_content)} characters")
            
            # Create a temporary file to execute the code
            import tempfile
            import uuid
            
            # Create temporary file with unique name
            temp_dir = tempfile.mkdtemp()
            temp_file = os.path.join(temp_dir, f"code_{uuid.uuid4().hex[:8]}.py")
            
            try:
                # Write code content to temporary file
                with open(temp_file, 'w', encoding='utf-8') as f:
                    f.write(code_content)
                
                print(f"📁 Temporary file created: {temp_file}")
                
                # Execute the temporary file
                output, success = self._execute_python_with_debug(temp_file)
                
                if success:
                    print("✅ Code execution completed successfully")
                    return output
                else:
                    print("❌ Code execution failed")
                    print(f"📋 Error details:\n{output}")
                    return f"Code execution failed:\n{output}"
                    
            finally:
                # Clean up temporary file
                try:
                    if os.path.exists(temp_file):
                        os.remove(temp_file)
                    os.rmdir(temp_dir)
                    print(f"🧹 Cleaned up temporary file: {temp_file}")
                except Exception as cleanup_error:
                    print(f"⚠️ Warning: Could not clean up temporary file: {cleanup_error}")
            
        except Exception as e:
            error_msg = f"CodeExecutor Error: {str(e)}"
            print(f"❌ {error_msg}")
            return error_msg 