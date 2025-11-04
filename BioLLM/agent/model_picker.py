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
            search_lines = lines[section2_start:section2_start + 20]  # Check 20 lines
            
            # Try multiple patterns in order of preference
            model_name = None
            
            # Pattern 1: Direct model name match (highest priority)
            model_name = self._extract_direct_model_match(search_lines)
            if model_name:
                return self._validate_and_return_model(model_name, "direct match")
            
            # Pattern 2: "Model selected by user" format
            model_name = self._extract_user_selected_model(search_lines)
            if model_name:
                return self._validate_and_return_model(model_name, "user selected")
            
            # Pattern 3: Traditional format with keywords
            model_name = self._extract_traditional_format(search_lines)
            if model_name:
                return self._validate_and_return_model(model_name, "traditional format")
            
            # Pattern 4: Fallback - any valid model name found in text
            model_name = self._extract_fallback_model(search_lines)
            if model_name:
                return self._validate_and_return_model(model_name, "fallback match")
            
            print("❌ No valid model name found in CoreTable.txt")
            return None
            
        except Exception as e:
            print(f"❌ Error parsing CoreTable.txt: {e}")
            return None
    
    def _extract_direct_model_match(self, lines: List[str]) -> Optional[str]:
        """Extract model using direct pattern matching"""
        for line in lines:
            line = line.strip()
            if line.startswith('- ') and any(model in line for model in self.valid_models):
                # Find the first valid model in the line
                for model in self.valid_models:
                    if model in line:
                        return model
        return None
    
    def _extract_user_selected_model(self, lines: List[str]) -> Optional[str]:
        """Extract model from 'Model selected by user' format"""
        for line in lines:
            line = line.strip()
            if (line.startswith('- ') and 
                re.search(r'model.*selected.*user', line, re.IGNORECASE)):
                
                # Find content after colon until "—" or "confirmed"
                colon_match = re.search(r':\s*([^—]+?)(?:\s*—|\s*confirmed|$)', line)
                if colon_match:
                    model_text = colon_match.group(1).strip()
                    
                    # Skip "Pending" entries
                    if model_text.lower() == "pending":
                        continue
                    
                    # Clean model name
                    model_name = re.sub(r'\.$', '', model_text).strip()
                    if model_name:
                        return model_name
        return None
    
    def _extract_traditional_format(self, lines: List[str]) -> Optional[str]:
        """Extract model using traditional format with keywords"""
        for line in lines:
            line = line.strip()
            if (line.startswith('- ') and 
                re.search(r'model', line, re.IGNORECASE) and
                re.search(r'(chosen|confirmed|required|name)', line, re.IGNORECASE)):
                
                # Look for colon-separated content
                if ':' in line:
                    colon_parts = line.split(':', 1)
                    if len(colon_parts) > 1:
                        model_text = colon_parts[1].strip()
                        
                        # Clean up the model name
                        model_name = re.sub(r'[^\w_].*$', '', model_text).strip()
                        if model_name and model_name.lower() != "pending":
                            return model_name
        return None
    
    def _extract_fallback_model(self, lines: List[str]) -> Optional[str]:
        """Fallback extraction - find any valid model name in the text"""
        text = ' '.join(lines).lower()
        
        # Look for valid models in the text
        for model in self.valid_models:
            if model.lower() in text:
                return model
        
        return None
    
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
