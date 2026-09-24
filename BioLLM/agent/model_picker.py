#!/usr/bin/env python3
"""
Model Picker - Extract model names from CoreTable.txt for BioLLM_New
Based on the original BioLLM implementation with enhancements
"""

import os
import re
from typing import Optional, List
from pathlib import Path

# Add project root to path for config access
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
import sys
sys.path.insert(0, project_root)

from config import API_KEY, BASE_URL, MODEL_NAME, EMBEDDING_MODEL_NAME


class ModelPicker:
    """
    Model selector - Extract model names from CoreTable.txt
    Enhanced version with better pattern matching and validation
    """
    
    def __init__(self):
        """Initialize ModelPicker with core table path"""
        # Use direct path to CoreTable.txt
        self.core_table_path = os.path.join(os.path.dirname(__file__), '..', 'BaseText', 'CoreTable.txt')
        
        # Load valid models from BiosimulationModels.txt
        self.valid_models = self._load_valid_models()
        
        print(f"🔍 ModelPicker initialized with CoreTable path: {self.core_table_path}")
        print(f"📋 Loaded {len(self.valid_models)} valid models")
    
    def _load_valid_models(self) -> List[str]:
        """Load valid model names from BiosimulationModels.txt"""
        try:
            biosimulation_models_path = os.path.join(os.path.dirname(__file__), '..', 'BiosimulationModels.txt')
            
            if not os.path.exists(biosimulation_models_path):
                print(f"⚠️ BiosimulationModels.txt not found at: {biosimulation_models_path}")
                return []
            
            valid_models = []
            with open(biosimulation_models_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    # Skip empty lines and comments
                    if not line or line.startswith('#'):
                        continue
                    
                    # Extract model name (before any comment or annotation)
                    model_name = line.split('#')[0].strip()
                    if model_name:
                        valid_models.append(model_name)
            
            print(f"📋 Loaded {len(valid_models)} valid models from BiosimulationModels.txt")
            return valid_models
            
        except Exception as e:
            print(f"❌ Error loading valid models: {e}")
            return []
    
    def parse_core_table(self) -> Optional[str]:
        """
        Parse CoreTable.txt file and extract model name
        Uses multiple patterns to find model names in Section 2
        
        Returns:
            Optional[str]: Extracted model name, returns None if not found
        """
        try:
            if not os.path.exists(self.core_table_path):
                print(f"⚠️ CoreTable.txt not found at: {self.core_table_path}")
                return None
            
            with open(self.core_table_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            print(f"📋 Parsing CoreTable.txt ({len(lines)} lines)")
            
            # Find the start position of Section 2
            section2_start = -1
            for i, line in enumerate(lines):
                if re.search(r'Section 2:', line, re.IGNORECASE):
                    section2_start = i
                    print(f"📍 Found Section 2 at line {i+1}")
                    break
            
            if section2_start == -1:
                print("❌ Section 2 not found in CoreTable.txt")
                return None
            
            # Search for model names in the lines following Section 2
            search_lines = lines[section2_start:section2_start + 40]

            extractors = [
                ("direct match", self._extract_direct_model_match),
                ("user selected", self._extract_user_selected_model),
                ("list item", self._extract_list_item_model),
                ("bullet line", self._extract_bullet_line_model),
                ("colon-based format", self._extract_colon_based_model),
                ("gemini markdown format", self._extract_gemini_markdown_format),
                ("traditional format", self._extract_traditional_format),
                ("fallback match", self._extract_fallback_model),
            ]

            for pattern_type, extractor in extractors:
                model_name = extractor(search_lines)
                if not model_name:
                    continue
                validated = self._validate_and_return_model(model_name, pattern_type)
                if validated:
                    return validated
            
            print("❌ No valid model name found in CoreTable.txt")
            return None
            
        except Exception as e:
            print(f"❌ Error parsing CoreTable.txt: {e}")
            return None
    
    def _clean_model_name(self, model_text: str) -> str:
        """
        Clean model name by removing all formatting characters
        Handles: backticks, asterisks, brackets, parentheses, quotes, etc.
        """
        if not model_text:
            return ""
        
        # Remove common formatting characters in order
        # Backticks (code format)
        model_text = re.sub(r'`+', '', model_text)
        # Asterisks (bold/italic)
        model_text = re.sub(r'\*+', '', model_text)
        # Square brackets
        model_text = re.sub(r'\[|\]', '', model_text)
        # Curly braces
        model_text = re.sub(r'\{|\}', '', model_text)
        # Parentheses (but keep content inside if it's part of model name)
        # Only remove if they contain non-model text like "user-requested"
        if '(' in model_text and ')' in model_text:
            # Check if parentheses contain model-like text (alphanumeric, underscore)
            paren_match = re.search(r'\(([^)]+)\)', model_text)
            if paren_match:
                paren_content = paren_match.group(1)
                # If parentheses contain non-model text, remove them
                if not re.match(r'^[\w_]+$', paren_content):
                    model_text = re.sub(r'\([^)]+\)', '', model_text)
        
        # Remove quotes
        model_text = re.sub(r'["\']+', '', model_text)
        # Remove leading/trailing whitespace and punctuation
        model_text = model_text.strip().rstrip('.,;:')
        
        return model_text
    
    _NON_MODEL_LABELS = frozenset({
        'organism', 'strain', 'carbon source', 'medium', 'temperature',
        'oxygen availability', 'objective', 'objective function', 'notes',
        'rationale', 'advantages', 'user-provided rationale', 'model availability check',
        'user-specified objective function', 'availability',
    })

    def _is_section_header_line(self, line: str) -> bool:
        return bool(re.search(r'^#?\s*Section\s+\d+\s*:', line, re.IGNORECASE))

    def _find_valid_model_in_text(self, text: str) -> Optional[str]:
        """Return the first valid model name found as a whole word in text."""
        if not text:
            return None
        text_lower = text.lower()
        # Prefer longer names first (e.g. iML1515 before partial hits)
        for model in sorted(self.valid_models, key=len, reverse=True):
            if re.search(r'\b' + re.escape(model.lower()) + r'\b', text_lower):
                return model
        return None

    def _extract_list_item_model(self, lines: List[str]) -> Optional[str]:
        """
        Extract model from list headers like 'Selected Model(s):' / 'Chosen model(s):'
        where the model name appears on following bullet lines.
        """
        list_header = re.compile(
            r'^(?:[-*]\s+)?(?:selected|chosen|confirmed|validated)?\s*models?(?:\(s\))?\s*:?\s*$',
            re.IGNORECASE,
        )
        for i, line in enumerate(lines):
            stripped = line.strip()
            if self._is_section_header_line(stripped):
                continue
            bullet_text = re.sub(r'^[-*]\s+', '', stripped)
            header_match = re.match(
                r'^(?:selected|chosen|confirmed|validated)\s+models?(?:\(s\))?\s*:\s*(.*)$',
                bullet_text,
                re.IGNORECASE,
            )
            if header_match:
                inline = self._clean_model_name(header_match.group(1))
                model = self._find_valid_model_in_text(inline)
                if model:
                    return model
                for follow in lines[i + 1:i + 8]:
                    follow = follow.strip()
                    if not follow or self._is_section_header_line(follow):
                        break
                    if re.search(r'^#+\s*Section\s+3', follow, re.IGNORECASE):
                        break
                    if follow.startswith('- ') or follow.startswith('* ') or follow.startswith('  - '):
                        model = self._find_valid_model_in_text(follow)
                        if model:
                            return model
                continue
            if list_header.match(bullet_text):
                for follow in lines[i + 1:i + 8]:
                    follow = follow.strip()
                    if not follow or self._is_section_header_line(follow):
                        break
                    if re.search(r'^#+\s*Section\s+3', follow, re.IGNORECASE):
                        break
                    model = self._find_valid_model_in_text(follow)
                    if model:
                        return model
        return None

    def _extract_bullet_line_model(self, lines: List[str]) -> Optional[str]:
        """Extract a valid model name from any bullet line in Section 2."""
        for line in lines:
            stripped = line.strip()
            if self._is_section_header_line(stripped):
                continue
            if not re.match(r'^(?:[-*]|\d+\.)\s+', stripped):
                continue
            bullet_text = re.sub(r'^(?:[-*]|\d+\.)\s+', '', stripped)
            if ':' in bullet_text:
                label, value = bullet_text.split(':', 1)
                label_key = label.strip().lower()
                if label_key in self._NON_MODEL_LABELS:
                    continue
                if 'model' not in label_key and 'reconstruction' not in label_key:
                    continue
                model = self._find_valid_model_in_text(value)
                if model:
                    return model
            model = self._find_valid_model_in_text(bullet_text)
            if model:
                return model
        return None

    def _extract_direct_model_match(self, lines: List[str]) -> Optional[str]:
        """Extract model using direct pattern matching with enhanced cleaning"""
        for line in lines:
            line = line.strip()
            # Only process lines that mention "model" (to avoid extracting from organism or other fields)
            if not re.search(r'\bmodel\b', line, re.IGNORECASE):
                continue
            
            # Support both GPT format (- ) and Gemini format (* )
            if line.startswith('- ') or line.startswith('* '):
                # Try to find model name after colon
                if ':' in line:
                    colon_parts = line.split(':', 1)
                    if len(colon_parts) > 1:
                        model_text = colon_parts[1].strip()
                        # Clean the model text
                        cleaned_model = self._clean_model_name(model_text)
                        
                        # Check for placeholders first
                        placeholder_keywords = ['pending', 'awaiting', 'confirmation', 'tbd', 'to be determined', 
                                              'not specified', 'not yet', 'to be confirmed']
                        if cleaned_model and any(keyword in cleaned_model.lower() for keyword in placeholder_keywords):
                            continue  # Skip placeholder entries
                        
                        # Check if cleaned model matches any valid model
                        if cleaned_model:
                            for model in self.valid_models:
                                if cleaned_model.lower() == model.lower():
                                    return model
                            
                            # Try partial match (model name might have extra text)
                            for model in self.valid_models:
                                if model.lower() in cleaned_model.lower() or cleaned_model.lower() in model.lower():
                                    return model
        return None
    
    def _extract_user_selected_model(self, lines: List[str]) -> Optional[str]:
        """Extract model from 'Model selected by user' format"""
        for line in lines:
            line = line.strip()
            if ((line.startswith('- ') or line.startswith('* ')) and 
                re.search(r'model.*selected.*user', line, re.IGNORECASE)):
                
                # Find content after colon until "—" or "confirmed"
                colon_match = re.search(r':\s*([^—]+?)(?:\s*—|\s*confirmed|$)', line)
                if colon_match:
                    model_text = colon_match.group(1).strip()
                    
                    # Clean model name using enhanced cleaning
                    cleaned_model = self._clean_model_name(model_text)
                    
                    # Skip placeholder entries
                    placeholder_keywords = ['pending', 'awaiting', 'confirmation', 'tbd']
                    if cleaned_model and not any(keyword in cleaned_model.lower() for keyword in placeholder_keywords):
                        return cleaned_model
        return None
    
    def _extract_traditional_format(self, lines: List[str]) -> Optional[str]:
        """Extract model using traditional format with keywords"""
        for line in lines:
            line = line.strip()
            # Support both GPT format (- ) and Gemini format (* )
            if ((line.startswith('- ') or line.startswith('* ')) and 
                re.search(r'model', line, re.IGNORECASE) and
                re.search(r'(chosen|confirmed|required|name|selected)', line, re.IGNORECASE)):
                
                # Look for colon-separated content
                if ':' in line:
                    colon_parts = line.split(':', 1)
                    if len(colon_parts) > 1:
                        model_text = colon_parts[1].strip()
                        
                        # Clean the model text using enhanced cleaning
                        cleaned_model = self._clean_model_name(model_text)
                        
                        # Check for placeholder keywords
                        placeholder_keywords = ['pending', 'awaiting', 'confirmation', 'tbd', 'to be determined', 'not specified']
                        if cleaned_model and not any(keyword in cleaned_model.lower() for keyword in placeholder_keywords):
                            # Try to extract just the model name part (before any explanation)
                            # Split by common separators that might indicate end of model name
                            model_parts = re.split(r'\s+—|\s*\(|\s*\[|\s*\.\s+[A-Z]', cleaned_model)
                            if model_parts:
                                potential_model = model_parts[0].strip()
                                if potential_model and len(potential_model) > 0:
                                    return potential_model
        return None
    
    def _extract_gemini_markdown_format(self, lines: List[str]) -> Optional[str]:
        """Extract model from Gemini's Markdown format (*   **Model Name**: <model>)"""
        for line in lines:
            line = line.strip()
            # Match Gemini format: *   **Model Name**: <model_name>
            # Also match: * **Model Name(s)**: <model_name>
            if line.startswith('*'):
                # Look for pattern: **Model Name**: <model> or **Model Name(s)**: <model>
                # Enhanced pattern to capture model name with various formatting
                match = re.search(r'\*\*Model\s+Name(?:\(s\))?\*\*\s*:\s*([^\n]+?)(?:\s*$|\s*\*|\s*\(|\s*—)', line, re.IGNORECASE)
                if match:
                    model_text = match.group(1).strip()
                    # Clean the model text to remove formatting
                    cleaned_model = self._clean_model_name(model_text)
                    
                    if cleaned_model and cleaned_model.lower() != "pending":
                        # Check for placeholder keywords
                        placeholder_keywords = ['awaiting', 'confirmation', 'tbd', 'to be determined', 'not specified']
                        if not any(keyword in cleaned_model.lower() for keyword in placeholder_keywords):
                            return cleaned_model
        return None
    
    def _extract_colon_based_model(self, lines: List[str]) -> Optional[str]:
        """
        Enhanced colon-based extraction that handles various formatting
        Looks for patterns like: Model Name: <model> or Model: <model>
        """
        for line in lines:
            line = line.strip()
            if self._is_section_header_line(line):
                continue
            # Look for lines with "Model" and colon
            if re.search(r'model', line, re.IGNORECASE) and ':' in line:
                label = line.split(':', 1)[0]
                label_key = re.sub(r'^[-*#\s]+', '', label).strip().lower()
                if any(skip in label_key for skip in (
                    'section 2', 'metabolic models used', 'their advantages',
                )):
                    continue
                if label_key in self._NON_MODEL_LABELS:
                    continue
                # Extract content after colon
                colon_match = re.search(r':\s*([^\n]+)', line)
                if colon_match:
                    model_text = colon_match.group(1).strip()
                    
                    # Clean the model text
                    cleaned_model = self._clean_model_name(model_text)
                    
                    # Check for placeholders
                    placeholder_keywords = ['pending', 'awaiting', 'confirmation', 'tbd', 'to be determined', 
                                          'not specified', 'not yet', 'to be confirmed']
                    if cleaned_model and not any(keyword in cleaned_model.lower() for keyword in placeholder_keywords):
                        # Extract model name part (before any explanation or additional text)
                        # Split by common separators
                        model_parts = re.split(r'\s+—|\s*\([^)]*\)|\s*\[[^\]]*\]|\s*\.\s+[A-Z]|\s*,\s+[A-Z]', cleaned_model)
                        if model_parts:
                            potential_model = model_parts[0].strip()
                            if potential_model and len(potential_model) >= 2:  # At least 2 chars
                                return potential_model
        return None
    
    def _extract_fallback_model(self, lines: List[str]) -> Optional[str]:
        """Fallback extraction - find any valid model name in the text"""
        text = ' '.join(line.strip() for line in lines if not self._is_section_header_line(line.strip()))
        return self._find_valid_model_in_text(text)
    
    def _validate_and_return_model(self, model_name: str, pattern_type: str) -> Optional[str]:
        """Validate extracted model name and return if valid"""
        if not model_name:
            return None
        
        # Check if it's in the valid models list (case-insensitive)
        for valid_model in self.valid_models:
            if model_name.lower() == valid_model.lower():
                print(f"✅ Found valid model '{valid_model}' using {pattern_type}")
                return valid_model
        
        # If not exact match, try fuzzy matching
        from difflib import SequenceMatcher
        best_match = None
        best_score = 0.0
        
        for valid_model in self.valid_models:
            score = SequenceMatcher(None, model_name.lower(), valid_model.lower()).ratio()
            if score > best_score and score >= 0.8:  # 80% similarity threshold
                best_match = valid_model
                best_score = score
        
        if best_match:
            print(f"✅ Found fuzzy match '{best_match}' (score: {best_score:.2f}) using {pattern_type}")
            return best_match
        
        print(f"⚠️ Extracted model '{model_name}' is not in valid models list")
        return None
    
    def get_all_valid_models(self) -> List[str]:
        """Get list of all valid model names"""
        return self.valid_models.copy()
    
    def is_valid_model(self, model_name: str) -> bool:
        """Check if a model name is valid"""
        if not model_name:
            return False
        
        return any(model_name.lower() == valid.lower() for valid in self.valid_models)


# Global instance for singleton pattern
_model_picker = None


def get_model_picker() -> ModelPicker:
    """
    Get ModelPicker instance (singleton pattern)
    
    Returns:
        ModelPicker: ModelPicker instance
    """
    global _model_picker
    if _model_picker is None:
        _model_picker = ModelPicker()
    return _model_picker
