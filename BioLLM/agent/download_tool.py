import requests
import warnings
import sys

# Show all warnings
warnings.filterwarnings("always")

try:
    from bs4 import BeautifulSoup
except ImportError as e:
    print(f"ERROR: beautifulsoup4 not installed. Error: {e}")
    print("Please run: pip install beautifulsoup4")
    sys.exit(1)

import os
import re
from urllib.parse import urljoin, urlparse
import time
from difflib import SequenceMatcher
from .model_picker import get_model_picker

class DownloadTool:
    def __init__(self):
        self.base_url = "http://bigg.ucsd.edu/models/"
        self.session = requests.Session()
        # Set request headers to simulate browser access
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # Set file paths
        current_file_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(current_file_dir)  # BioLLM directory
        
        self.biosimulation_models_path = os.path.join(project_root, "BiosimulationModels.txt")
        
        # Known model name mappings for BiGG database
        self.model_name_mappings = {
            # Common alternative names
            'E_coli_Core': ['e_coli_core', 'E_coli_core', 'Ecoli_Core', 'ecoli_core'],
            'Recon1': ['recon1', 'RECON1', 'Recon_1', 'recon_1'],
            'iJR904': ['ijr904', 'IJR904', 'iJR_904', 'ijr_904'],
            'iAF1260': ['iaf1260', 'IAF1260', 'iAF_1260', 'iaf_1260'],
            'iJO1366': ['ijo1366', 'IJO1366', 'iJO_1366', 'ijo_1366'],
            'iML1515': ['iml1515', 'IML1515', 'iML_1515', 'iml_1515'],
            'iMM904': ['imm904', 'IMM904', 'iMM_904', 'imm_904'],
            'iND750': ['ind750', 'IND750', 'iND_750', 'ind_750'],
            'iNJ661': ['inj661', 'INJ661', 'iNJ_661', 'inj_661'],
            'iSB619': ['isb619', 'ISB619', 'iSB_619', 'isb_619'],
            'iJN746': ['ijn746', 'IJN746', 'iJN_746', 'ijn_746'],
            'iJN1463': ['ijn1463', 'IJN1463', 'iJN_1463', 'ijn_1463'],
        }

    def parse_core_table(self) -> str:
        """
        Parse CoreTable.txt file and extract model name
        Use ModelPicker module for parsing
        
        Returns:
            str: Extracted model name, returns None if not found
        """
        return get_model_picker().parse_core_table()

    def get_valid_models(self) -> list:
        """
        Get all valid model names from BiosimulationModels.txt file
        
        Returns:
            list: List of valid model names
        """
        try:
            if not os.path.exists(self.biosimulation_models_path):
                print(f"BiosimulationModels.txt not found at: {self.biosimulation_models_path}")
                return []
            
            with open(self.biosimulation_models_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            valid_models = []
            for line in lines:
                line = line.strip()
                # Skip comment lines and empty lines
                if line and not line.startswith('#'):
                    # Extract model name (part before #)
                    model_name = line.split('#')[0].strip()
                    if model_name:
                        valid_models.append(model_name)
            
            return valid_models
            
        except Exception as e:
            print(f"Error reading BiosimulationModels.txt: {e}")
            return []

    def normalize_model_name_for_matching(self, model_name: str) -> str:
        """
        Standardize model name for matching, handle common spelling issues
        
        Args:
            model_name: Original model name
            
        Returns:
            str: Standardized model name
        """
        if not model_name:
            return ""
        
        # Convert to lowercase
        normalized = model_name.lower()
        
        # Handle common spelling issues
        # 1. Add missing underscores
        normalized = re.sub(r'([a-z])([A-Z])', r'\1_\2', normalized)
        
        # 2. Handle consecutive underscores
        normalized = re.sub(r'_+', '_', normalized)
        
        # 3. Remove leading and trailing underscores
        normalized = normalized.strip('_')
        
        # 4. Handle common spelling errors
        spelling_corrections = {
            'ecoli': 'e_coli_core',  # ecoli usually refers to e_coli_core
            'ecoli_core': 'e_coli_core',
            'e coli': 'e_coli_core',
            'e coli core': 'e_coli_core',
            'recon': 'recon1',       # recon usually refers to recon1
            'recon1': 'recon1',
            'recon3d': 'recon3d',
            'imm904': 'imm904',
            'ind750': 'ind750',
        }
        
        for wrong, correct in spelling_corrections.items():
            if wrong in normalized:
                normalized = normalized.replace(wrong, correct)
        
        return normalized

    def find_best_match(self, input_name: str, valid_models: list) -> tuple:
        """
        Find best match in valid model list
        
        Args:
            input_name: Input model name
            valid_models: Valid model list
            
        Returns:
            tuple: (Best matching model name, similarity score)
        """
        if not input_name or not valid_models:
            return None, 0.0
        
        # Standardize input name
        normalized_input = self.normalize_model_name_for_matching(input_name)
        
        best_match = None
        best_score = 0.0
        
        for valid_model in valid_models:
            # Standardize valid model name
            normalized_valid = self.normalize_model_name_for_matching(valid_model)
            
            # Calculate similarity
            similarity = SequenceMatcher(None, normalized_input, normalized_valid).ratio()
            
            # If exact match, return directly
            if similarity == 1.0:
                return valid_model, 1.0
            
            # If similarity is higher, update best match
            if similarity > best_score:
                best_score = similarity
                best_match = valid_model
        
        return best_match, best_score

    def validate_model_name(self, model_name: str) -> tuple:
        """
        Validate model name with spelling correction support
        
        Args:
            model_name: Model name to validate
            
        Returns:
            tuple: (Whether valid, corrected model name, similarity score)
        """
        if not model_name:
            return False, None, 0.0
        
        valid_models = self.get_valid_models()
        
        # First try exact match
        if model_name in valid_models:
            return True, model_name, 1.0
        
        # Try fuzzy matching
        best_match, similarity = self.find_best_match(model_name, valid_models)
        
        # If similarity exceeds threshold, consider match successful
        similarity_threshold = 0.7  # 70% similarity threshold, more lenient matching
        if similarity >= similarity_threshold:
            return True, best_match, similarity
        
        return False, best_match, similarity

    def normalize_model_name_for_download(self, model_name: str) -> str:
        """
        Standardize model name to format used by BIGG database
        Uses intelligent normalization based on model name patterns
        
        Args:
            model_name: Original model name
            
        Returns:
            str: Standardized model name
        """
        # Special handling for known models with specific case requirements
        special_cases = {
            'recon3d': 'Recon3D',
            'recon3D': 'Recon3D',
            'Recon3d': 'Recon3D',
            'RECON3D': 'Recon3D',
            'recon1': 'RECON1',
            'Recon1': 'RECON1',
            'RECON1': 'RECON1',
        }
        
        # Check for special cases first
        if model_name.lower() in special_cases:
            return special_cases[model_name.lower()]
        
        # Define known patterns and their transformations
        patterns = {
            # E. coli models - convert to lowercase with underscores
            r'^E[_\-]?coli[_\-]?Core$': 'e_coli_core',
            r'^E[_\-]?coli[_\-]?Core[_\-]?Model$': 'e_coli_core',
            
            # iJR series - keep original case
            r'^iJR\d+$': lambda m: m,
            
            # iAF series - keep original case  
            r'^iAF\d+$': lambda m: m,
            
            # iJO series - keep original case
            r'^iJO\d+$': lambda m: m,
            
            # iML series - keep original case (BiGG URLs are case-sensitive)
            r'^iML\d+$': lambda m: m,
            
            # iMM series - keep original case
            r'^iMM\d+$': lambda m: m,
            
            # iND series - keep original case
            r'^iND\d+$': lambda m: m,
            
            # iNJ series - keep original case
            r'^iNJ\d+$': lambda m: m,
            
            # iSB series - keep original case
            r'^iSB\d+$': lambda m: m,
            
            # iTO series - keep original case
            r'^iTO\d+$': lambda m: m,
            
            # Recon models - keep original case for Recon3D, lowercase for others
            r'^Recon3D$': lambda m: 'Recon3D',
            r'^Recon\d*$': lambda m: m.upper() if m.lower() == 'recon1' else m.lower(),
            
            # Default: convert to lowercase
            r'.*': lambda m: m.lower()
        }
        
        import re
        
        # Try each pattern
        for pattern, transform in patterns.items():
            if re.match(pattern, model_name, re.IGNORECASE):
                if callable(transform):
                    return transform(model_name)
                else:
                    return transform
        
        # Fallback to lowercase
        return model_name.lower()

    def _generate_url_formats(self, model_name: str) -> list:
        """
        Generate multiple possible URL formats for a model name
        to handle different naming conventions in BiGG database
        
        Args:
            model_name: Original model name
            
        Returns:
            list: List of possible URL formats to try
        """
        url_formats = []
        
        # Correct base URL for static files
        static_base_url = "http://bigg.ucsd.edu/static/models/"
        
        # Get the intelligent normalization
        normalized = self.normalize_model_name_for_download(model_name)
        
        # Add the intelligently normalized format (highest priority)
        url_formats.append(f"{static_base_url}{normalized}.mat")
        
        # Add known mappings for this model (high priority)
        if model_name in self.model_name_mappings:
            for mapping in self.model_name_mappings[model_name]:
                url_formats.append(f"{static_base_url}{mapping}.mat")
        
        # Add original format
        if normalized != model_name:
            url_formats.append(f"{static_base_url}{model_name}.mat")
        
        # Add lowercase format
        if normalized != model_name.lower():
            url_formats.append(f"{static_base_url}{model_name.lower()}.mat")
        
        # Add uppercase format
        if normalized != model_name.upper():
            url_formats.append(f"{static_base_url}{model_name.upper()}.mat")
        
        # Add format without underscores
        no_underscore = model_name.replace('_', '')
        if no_underscore != model_name:
            url_formats.append(f"{static_base_url}{no_underscore}.mat")
            url_formats.append(f"{static_base_url}{no_underscore.lower()}.mat")
        
        # Add format with hyphens instead of underscores
        hyphenated = model_name.replace('_', '-')
        if hyphenated != model_name:
            url_formats.append(f"{static_base_url}{hyphenated}.mat")
            url_formats.append(f"{static_base_url}{hyphenated.lower()}.mat")
        
        # Remove duplicates while preserving order
        seen = set()
        unique_formats = []
        for url in url_formats:
            if url not in seen:
                seen.add(url)
                unique_formats.append(url)
        
        return unique_formats

    def run(self) -> str:
        """
        New main method: Check CoreTable file and download model
        
        Returns:
            str: Operation result message
        """
        try:
            # Step 1: Parse CoreTable file
            print("Parsing CoreTable.txt...")
            selected_model = self.parse_core_table()
            
            if not selected_model:
                return "Please specify the specific model before downloading"
            
            print(f"Found selected model: {selected_model}")
            
            # Step 2: Validate model name (with spelling correction support)
            print("Validating model name...")
            is_valid, corrected_model, similarity = self.validate_model_name(selected_model)
            
            if not is_valid:
                if corrected_model and similarity > 0.5:
                    return f"Model '{selected_model}' not found. Did you mean '{corrected_model}'? (Similarity: {similarity:.2f})"
                else:
                    return "Please specify the specific model before downloading"
            
            # If model name is corrected, use the corrected name
            if corrected_model != selected_model:
                print(f"Model name corrected: '{selected_model}' -> '{corrected_model}' (Similarity: {similarity:.2f})")
                selected_model = corrected_model
            
            print(f"Model {selected_model} is valid")
            
            # Step 3: Standardize model name for download
            download_model_name = self.normalize_model_name_for_download(selected_model)
            print(f"Normalized model name for download: {download_model_name}")
            
            # Step 4: Download model
            print(f"Downloading model: {download_model_name}")
            result = self.download_model_from_name(download_model_name)
            
            if result['success']:
                return "Successfully downloaded"
            else:
                return f"Download failed: {result['message']}"
                
        except Exception as e:
            return f"Error during download process: {str(e)}"

    def check_model_url(self, model_name: str) -> bool:
        """
        Check if a model can be downloaded from BiGG (static .mat or model page).
        
        Args:
            model_name: Model name
            
        Returns:
            bool: Whether a downloadable .mat file or model page exists
        """
        if self.find_model_file_link(model_name):
            return True

        normalized_name = self.normalize_model_name_for_download(model_name)
        url = f"{self.base_url}{normalized_name}"
        try:
            response = self.session.get(url, timeout=10)
            return response.status_code == 200
        except Exception as e:
            print(f"ERROR checking URL {url}: {e}")
            return False

    def find_model_file_link(self, model_name: str) -> str:
        """
        Find corresponding model file download link (MAT format)
        Tries multiple URL formats to handle different naming conventions
        
        Args:
            model_name: Model name
            
        Returns:
            str: Download link for .mat file, returns None if not found
        """
        # Generate multiple possible URL formats to try
        url_formats = self._generate_url_formats(model_name)
        
        # Try each URL format
        for i, url_format in enumerate(url_formats, 1):
            try:
                response = self.session.head(url_format, timeout=5)
                if response.status_code == 200:
                    print(f"✅ Found working .mat file URL: {url_format}")
                    return url_format
                else:
                    print(f"❌ URL not accessible: {url_format} (status: {response.status_code})")
            except Exception as e:
                print(f"❌ Error checking URL {url_format}: {e}")
                continue
        
        # If no direct URL works, provide detailed feedback
        print(f"⚠️ No direct download URL found for model '{model_name}'")
        print(f"   Tried {len(url_formats)} different URL formats")
        print(f"   This model may not be available in BiGG database or may have a different naming convention")
        
        # If no direct URL works, try to find from model page
        normalized_name = self.normalize_model_name_for_download(model_name)
        url = f"{self.base_url}{normalized_name}"
        
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find all a tags
            for link in soup.find_all('a', href=True):
                href = link.get('href')
                text = link.get_text().strip()
                
                # Check if this is the .mat file link we are looking for
                if text == f"{normalized_name}.mat" or href.endswith(f"{normalized_name}.mat"):
                    # If it is a relative link, convert to absolute link
                    if href.startswith('/'):
                        return urljoin(self.base_url, href)
                    elif href.startswith('http'):
                        return href
                    else:
                        return urljoin(url, href)
            
            print(f"No .mat file link found on page for {model_name}")
            return None
            
        except Exception as e:
            print(f"ERROR finding .mat file link for {model_name}: {e}")
            return None

    def download_model_file(self, model_name: str, download_dir: str = None) -> dict:
        """
        Download model .mat file from BiGG database
        
        Args:
            model_name: Model name
            download_dir: Download directory (if None, use downloads folder under project root)
            
        Returns:
            dict: Dictionary containing download results
        """
        # If download directory is not specified, use downloads folder under project root
        if download_dir is None:
            # Use same path detection logic as ModelAnalyzerAgent
            current_file_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(current_file_dir)  # BioLLM directory
            
            possible_paths = [
                os.path.join(project_root, "downloads"),     # From BioLLM/agent/
                os.path.join(os.path.dirname(project_root), "downloads"),  # From BioLLM/BioLLM/
                "../downloads",                              # From BioLLM/BioLLM/
                "../../downloads",                           # From BioLLM/agent/
                "downloads",                                 # From project root
                "./downloads",                               # From current directory
            ]
            
            download_dir = None
            for path in possible_paths:
                if os.path.exists(path):
                    # Verify this is the correct downloads directory by checking for .mat files
                    try:
                        files = os.listdir(path)
                        if any(f.endswith('.mat') for f in files):
                            download_dir = path
                            break
                    except:
                        continue
            
            if download_dir is None:
                # Fallback to relative path
                download_dir = "../downloads"
        
        # Create download directory
        os.makedirs(download_dir, exist_ok=True)

        # Resolve static .mat URL (do not gate on model HTML page availability)
        model_file_url = self.find_model_file_link(model_name)
        if not model_file_url:
            normalized_name = self.normalize_model_name_for_download(model_name)
            return {
                'success': False,
                'message': (
                    f"No .mat file found for model: {model_name} "
                    f"(normalized: {normalized_name})"
                ),
                'file_path': None,
                'model_name': model_name,
            }
        
        # Download file
        try:
            print(f"Downloading {model_name}.mat from {model_file_url}")
            response = self.session.get(model_file_url, timeout=30)
            response.raise_for_status()
            
            # Save file
            file_path = os.path.join(download_dir, f"{model_name}.mat")
            with open(file_path, 'wb') as f:
                f.write(response.content)
            
            file_size = os.path.getsize(file_path)
            
            return {
                'success': True,
                'message': f"Successfully downloaded {model_name}.mat ({file_size} bytes)",
                'file_path': file_path,
                'file_size': file_size,
                'model_name': model_name  # Add model_name to result
            }
            
        except Exception as e:
            return {
                'success': False,
                'message': f"Error downloading {model_name}.mat: {e}",
                'file_path': None,
                'model_name': model_name  # Add model_name even for failed downloads
            }

    def download_model_from_name(self, model_name: str) -> dict:
        """
        Download corresponding .mat file from model name
        
        Args:
            model_name: Model name
            
        Returns:
            dict: Download result
        """
        print(f"Attempting to download model: {model_name}")
        
        # Check model name format
        if not model_name or not isinstance(model_name, str):
            return {
                'success': False,
                'message': f"Invalid model name: {model_name}",
                'file_path': None
            }
        
        # Clean model name (remove spaces etc.)
        model_name = model_name.strip()
        
        # Download file
        result = self.download_model_file(model_name)
        
        if result['success']:
            print(f"✓ {result['message']}")
        else:
            print(f"✗ {result['message']}")
        
        return result

    def batch_download_models(self, model_names: list, download_dir: str = None) -> dict:
        """
        Batch download multiple model files
        
        Args:
            model_names: List of model names
            download_dir: Download directory (if None, use downloads folder under project root)
            
        Returns:
            dict: Batch download results
        """
        results = {
            'total': len(model_names),
            'successful': 0,
            'failed': 0,
            'results': []
        }
        
        for i, model_name in enumerate(model_names, 1):
            print(f"\n[{i}/{len(model_names)}] Processing model: {model_name}")
            result = self.download_model_from_name(model_name)
            results['results'].append({
                'model_name': model_name,
                'result': result
            })
            
            if result['success']:
                results['successful'] += 1
            else:
                results['failed'] += 1
            
            # Add delay to avoid too frequent requests
            time.sleep(1)
        
        print(f"\nBatch download completed: {results['successful']} successful, {results['failed']} failed")
        return results
    
    def download_model_from_core_table(self) -> dict:
        """
        Download model automatically based on CoreTable.txt content
        Uses ModelPicker to identify valid models from the experimental plan
        
        Returns:
            dict: Download result with success status and message
        """
        print("🤖 Intelligent download: Analyzing CoreTable.txt for model information...")
        
        # Parse model from CoreTable using ModelPicker
        model_name = self.parse_core_table()
        
        if not model_name:
            return {
                'success': False,
                'error': 'no_model_in_core_table',
                'message': 'No valid model found in CoreTable.txt. Please specify a model in your experimental plan first.',
                'file_path': None
            }
        
        # Download the identified model
        print(f"🎯 Downloading model identified from CoreTable: {model_name}")
        result = self.download_model_file(model_name)
        
        # Add context information
        if result['success']:
            result['message'] = f"✅ Successfully downloaded {model_name} (identified from your experimental plan in CoreTable.txt)\n\n" + result['message']
            result['source'] = 'core_table_parsing'
        else:
            result['message'] = f"❌ Failed to download {model_name} (identified from CoreTable.txt): " + result['message']
        
        return result