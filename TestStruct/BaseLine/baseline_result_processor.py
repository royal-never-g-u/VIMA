"""
Baseline Result Processor - Process and validate baseline experiment outputs

This script is dedicated to processing baseline (LLMOnly, ReAct, ReActCode, Biomni) outputs.
It uses LLM-assisted extraction to parse natural language results into structured format,
then validates against expected results from the dataset.

This is separate from the BioLLM system's result_extractor.py and result_validator.py,
which handle structured experiment outputs (CSV/JSON files).
"""

import json
import re
import os
import sys
from pathlib import Path
from typing import Dict, Any, Optional, List, Tuple
from collections import defaultdict
from datetime import datetime
import argparse

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from BioLLM.llm_client import get_llm_client


class BaselineLLMExtractor:
    """
    Use LLM to extract structured results from baseline natural language outputs.
    """
    
    def __init__(self, use_llm: bool = True):
        self.use_llm = use_llm
        self.llm_client = None
        if use_llm:
            try:
                self.llm_client = get_llm_client()
                print("✓ LLM client initialized for result extraction")
            except Exception as e:
                print(f"⚠️ LLM client initialization failed: {e}")
                print("  Falling back to pattern matching only")
                self.use_llm = False
    
    def _build_extraction_prompt(self, output_text: str, task_type: str, 
                                  entry_info: Dict[str, Any]) -> str:
        """Build extraction prompt based on task type."""
        
        task_prompts = {
            'GeneKnockout': """
Based on the experiment output below, extract the gene knockout essentiality result.

Task Information:
- Entry ID: {entry_id}
- Target Gene: {target_gene}
- Model: {model_name}

Output Text:
```
{output_text}
```

Extract the result and respond in this exact JSON format:
{{
    "essentiality": "essential" or "non-essential" or "unknown",
    "confidence": 0.0 to 1.0,
    "reasoning": "brief explanation"
}}

Rules:
- "essential": The gene knockout causes no growth or severely reduced growth (growth ratio < 0.05)
- "non-essential": The gene knockout allows growth (growth ratio >= 0.05)
- "unknown": Cannot determine from the output
""",
            'PhenotypePrediction': """
Based on the experiment output below, extract the phenotype prediction result.

Task Information:
- Entry ID: {entry_id}
- Model: {model_name}
- Condition: {condition}

Output Text:
```
{output_text}
```

Extract the result and respond in this exact JSON format:
{{
    "can_grow": true or false or null,
    "growth_rate": number or null,
    "confidence": 0.0 to 1.0,
    "reasoning": "brief explanation"
}}

Rules:
- can_grow=true: The organism can grow under the given conditions
- can_grow=false: The organism cannot grow (no growth, lethal, non-viable)
- can_grow=null: Cannot determine from the output
""",
            'ConstraintBasedAnalysis': """
Based on the experiment output below, extract the constraint effect result.

Task Information:
- Entry ID: {entry_id}
- Model: {model_name}
- Parameter Varied: {parameter}
- Constraint Value: {constraint_value}

Output Text:
```
{output_text}
```

Extract the result and respond in this exact JSON format:
{{
    "effect_direction": "increase" or "decrease" or "no_change" or "unknown",
    "baseline_growth": number or null,
    "constrained_growth": number or null,
    "confidence": 0.0 to 1.0,
    "reasoning": "brief explanation"
}}

Rules:
- "increase": Growth rate increased compared to baseline
- "decrease": Growth rate decreased compared to baseline
- "no_change": Growth rate remained approximately the same (within 5%)
- "unknown": Cannot determine from the output
""",
            'PathwayAnalysis': """
Based on the experiment output below, extract the pathway activity result.

Task Information:
- Entry ID: {entry_id}
- Model: {model_name}
- Target Pathway: {pathway}

Output Text:
```
{output_text}
```

Extract the result and respond in this exact JSON format:
{{
    "pathway_active": true or false or null,
    "total_flux": number or null,
    "confidence": 0.0 to 1.0,
    "reasoning": "brief explanation"
}}

Rules:
- pathway_active=true: The pathway has significant flux activity
- pathway_active=false: The pathway has zero or negligible flux
- pathway_active=null: Cannot determine from the output
""",
            'FBA': """
Based on the experiment output below, extract the FBA (Flux Balance Analysis) result.

Task Information:
- Entry ID: {entry_id}
- Model: {model_name}
- Objective: {objective}

Output Text:
```
{output_text}
```

Extract the result and respond in this exact JSON format:
{{
    "growth_rate": number or null,
    "objective_value": number or null,
    "optimization_status": "optimal" or "infeasible" or "unknown",
    "confidence": 0.0 to 1.0,
    "reasoning": "brief explanation"
}}

Rules:
- Extract numerical growth rate / objective value if mentioned
- growth_rate is typically in units of 1/hr or h^-1
- Look for phrases like "optimal growth", "biomass flux", "objective value"
"""
        }
        
        prompt_template = task_prompts.get(task_type, task_prompts['FBA'])
        
        # Get task-specific info from entry
        entry_id = entry_info.get('entry_id', 'Unknown')
        model_name = entry_info.get('experimental_setup', {}).get('model_name', 'Unknown')
        
        # Task-specific parameters
        target_gene = ''
        condition = ''
        parameter = ''
        constraint_value = ''
        pathway = ''
        objective = 'Biomass'
        
        exp_setup = entry_info.get('experimental_setup', {})
        
        if task_type == 'GeneKnockout':
            gene_knockouts = exp_setup.get('gene_knockouts', [])
            target_gene = gene_knockouts[0] if gene_knockouts else 'Unknown'
        elif task_type == 'PhenotypePrediction':
            condition = exp_setup.get('description', 'Unknown condition')
        elif task_type == 'ConstraintBasedAnalysis':
            parameter = exp_setup.get('parameter_varied', 'Unknown')
            constraint_value = str(exp_setup.get('test_value', 'Unknown'))
        elif task_type == 'PathwayAnalysis':
            pathway = exp_setup.get('target_pathway', 'Unknown')
        elif task_type == 'FBA':
            objective = exp_setup.get('objective_function', 'Biomass')
        
        # Truncate output text if too long
        # For Biomni, preprocessing already reduces the text, allow more content
        max_length = 12000
        if len(output_text) > max_length:
            # Keep first half and last portion to preserve conclusions
            output_text = output_text[:6000] + "\n\n... [middle truncated] ...\n\n" + output_text[-5000:]
        
        return prompt_template.format(
            entry_id=entry_id,
            model_name=model_name,
            target_gene=target_gene,
            condition=condition,
            parameter=parameter,
            constraint_value=constraint_value,
            pathway=pathway,
            objective=objective,
            output_text=output_text
        )
    
    def _extract_with_llm(self, output_text: str, task_type: str, 
                          entry_info: Dict[str, Any]) -> Dict[str, Any]:
        """Use LLM to extract results from output text."""
        prompt = self._build_extraction_prompt(output_text, task_type, entry_info)
        
        try:
            response = self.llm_client.complete(prompt, temperature=0.1)
            
            # Parse JSON from response
            json_match = re.search(r'\{[^{}]*\}', response, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                result['extraction_method'] = 'llm'
                return result
            else:
                return {
                    'extraction_method': 'llm_parse_failed',
                    'raw_response': response[:500]
                }
        except Exception as e:
            return {
                'extraction_method': 'llm_error',
                'error': str(e)
            }
    
    def _has_unresolved_placeholder(self, output_text: str) -> bool:
        """
        Check if output contains unresolved Python placeholders like {variable_name}.
        These indicate the code was not executed and results are not available.
        """
        # Look for <solution> tags with placeholders
        solutions = re.findall(r'<solution[^>]*>(.*?)</solution>', output_text, re.DOTALL | re.IGNORECASE)
        for sol in solutions:
            # Check for Python f-string style placeholders: {variable_name}
            if re.search(r'\{[a-zA-Z_][a-zA-Z0-9_]*\}', sol):
                return True
        return False
    
    def _is_model_name_number(self, value: float, output_text: str) -> bool:
        """
        Check if a numeric value likely came from a model name (e.g., 1260 from iAF1260).
        """
        # Common model name patterns with numbers
        model_patterns = [
            r'iAF(\d+)',   # iAF1260
            r'iJO(\d+)',   # iJO1366
            r'iND(\d+)',   # iND750
            r'iMM(\d+)',   # iMM904
            r'iML(\d+)',   # iML1515
            r'Yeast(\d+)', # Yeast5, Yeast8
        ]
        
        value_str = str(int(value)) if value == int(value) else str(value)
        
        for pattern in model_patterns:
            matches = re.findall(pattern, output_text, re.IGNORECASE)
            for match in matches:
                if match == value_str:
                    return True
        
        # Also check if value is suspiciously large for biological growth rate
        # Typical growth rates are 0.01 - 2.0 h^-1
        if value > 100:
            # Check if this number appears in model context
            if re.search(rf'model.*{int(value)}|{int(value)}.*model', output_text, re.IGNORECASE):
                return True
        
        return False
    
    def _extract_with_patterns(self, output_text: str, task_type: str) -> Dict[str, Any]:
        """Fallback pattern-based extraction."""
        text_lower = output_text.lower()
        result = {'extraction_method': 'pattern_matching'}
        
        # First check for unresolved placeholders - if found, return unknown/null
        if self._has_unresolved_placeholder(output_text):
            result['has_placeholder'] = True
            result['confidence'] = 0.0
            if task_type == 'GeneKnockout':
                result['essentiality'] = 'unknown'
            elif task_type == 'PhenotypePrediction':
                result['can_grow'] = None
            elif task_type == 'ConstraintBasedAnalysis':
                result['effect_direction'] = 'unknown'
            elif task_type == 'PathwayAnalysis':
                result['pathway_active'] = None
            elif task_type == 'FBA':
                result['growth_rate'] = None
            return result
        
        if task_type == 'GeneKnockout':
            if re.search(r'non-?essential|not essential|viable|can grow', text_lower):
                result['essentiality'] = 'non-essential'
                result['confidence'] = 0.6
            elif re.search(r'\bessential\b|lethal|non-?viable|cannot grow|no growth', text_lower):
                result['essentiality'] = 'essential'
                result['confidence'] = 0.6
            else:
                result['essentiality'] = 'unknown'
                result['confidence'] = 0.0
                
        elif task_type == 'PhenotypePrediction':
            if re.search(r'cannot grow|no growth|non-?viable|lethal', text_lower):
                result['can_grow'] = False
                result['confidence'] = 0.6
            elif re.search(r'can grow|viable|growth.*possible', text_lower):
                result['can_grow'] = True
                result['confidence'] = 0.6
            else:
                result['can_grow'] = None
                result['confidence'] = 0.0
                
        elif task_type == 'ConstraintBasedAnalysis':
            if re.search(r'growth.*(?:increase|higher|improve)', text_lower):
                result['effect_direction'] = 'increase'
                result['confidence'] = 0.5
            elif re.search(r'growth.*(?:decrease|lower|reduce)', text_lower):
                result['effect_direction'] = 'decrease'
                result['confidence'] = 0.5
            elif re.search(r'no.*(?:change|effect)|unchanged', text_lower):
                result['effect_direction'] = 'no_change'
                result['confidence'] = 0.5
            else:
                result['effect_direction'] = 'unknown'
                result['confidence'] = 0.0
                
        elif task_type == 'PathwayAnalysis':
            if re.search(r'pathway.*(?:inactive|blocked)|no flux|flux.*zero', text_lower):
                result['pathway_active'] = False
                result['confidence'] = 0.5
            elif re.search(r'pathway.*(?:active|functional)|flux.*(?:positive|through)', text_lower):
                result['pathway_active'] = True
                result['confidence'] = 0.5
            else:
                result['pathway_active'] = None
                result['confidence'] = 0.0
                
        elif task_type == 'FBA':
            # Try to extract numerical growth rate
            match = re.search(r'(?:growth|biomass|objective).*?(\d+\.?\d*)', text_lower)
            if match:
                try:
                    value = float(match.group(1))
                    # Check if value is from model name
                    if self._is_model_name_number(value, output_text):
                        result['growth_rate'] = None
                        result['confidence'] = 0.0
                        result['rejection_reason'] = f'Value {value} appears to be from model name'
                    else:
                        result['growth_rate'] = value
                        result['confidence'] = 0.5
                except:
                    result['growth_rate'] = None
                    result['confidence'] = 0.0
            else:
                result['growth_rate'] = None
                result['confidence'] = 0.0
        
        return result
    
    def extract(self, output_text: str, task_type: str, 
                entry_info: Dict[str, Any]) -> Dict[str, Any]:
        """Extract structured results from baseline output text."""
        
        # First check for unresolved placeholders - fast fail
        if self._has_unresolved_placeholder(output_text):
            result = {
                'extraction_method': 'placeholder_detected',
                'has_placeholder': True,
                'confidence': 0.0,
                'reasoning': 'Output contains unresolved Python placeholders ({variable}), indicating code was not executed'
            }
            if task_type == 'GeneKnockout':
                result['essentiality'] = 'unknown'
            elif task_type == 'PhenotypePrediction':
                result['can_grow'] = None
            elif task_type == 'ConstraintBasedAnalysis':
                result['effect_direction'] = 'unknown'
            elif task_type == 'PathwayAnalysis':
                result['pathway_active'] = None
            elif task_type == 'FBA':
                result['growth_rate'] = None
            return result
        
        if self.use_llm and self.llm_client:
            result = self._extract_with_llm(output_text, task_type, entry_info)
            if result.get('extraction_method') == 'llm':
                # Post-validation: check if LLM extracted value from model name
                if task_type == 'FBA' and result.get('growth_rate'):
                    if self._is_model_name_number(result['growth_rate'], output_text):
                        result['growth_rate'] = None
                        result['confidence'] = 0.0
                        result['rejection_reason'] = 'LLM extracted value appears to be from model name'
                return result
        
        # Fallback to pattern matching
        return self._extract_with_patterns(output_text, task_type)


class BaselineResultValidator:
    """Validate extracted baseline results against expected results."""
    
    @staticmethod
    def validate(extracted: Dict[str, Any], expected: Dict[str, Any], 
                 task_type: str) -> Dict[str, Any]:
        """Compare extracted result with expected result."""
        validation = {
            'match': False,
            'expected': expected,
            'actual': extracted,
            'task_type': task_type,
            'details': {}
        }
        
        expected_value = expected.get('value', {})
        if isinstance(expected_value, str):
            expected_value = {'value': expected_value}
        
        confidence = extracted.get('confidence', 0.0)
        
        if task_type == 'GeneKnockout':
            actual_ess = extracted.get('essentiality')
            expected_ess = expected_value.get('essentiality')
            validation['match'] = actual_ess == expected_ess
            validation['details'] = {
                'actual_essentiality': actual_ess,
                'expected_essentiality': expected_ess,
                'confidence': confidence
            }
            
        elif task_type == 'PhenotypePrediction':
            actual_grow = extracted.get('can_grow')
            expected_grow = expected_value.get('can_grow')
            validation['match'] = actual_grow == expected_grow
            validation['details'] = {
                'actual_can_grow': actual_grow,
                'expected_can_grow': expected_grow,
                'confidence': confidence
            }
            
        elif task_type == 'ConstraintBasedAnalysis':
            actual_effect = extracted.get('effect_direction')
            expected_effect = expected_value.get('effect_direction')
            # Handle equivalent terms
            equivalents = {'same': 'no_change', 'no_change': 'same'}
            if actual_effect == expected_effect:
                validation['match'] = True
            elif equivalents.get(actual_effect) == expected_effect:
                validation['match'] = True
            elif equivalents.get(expected_effect) == actual_effect:
                validation['match'] = True
            validation['details'] = {
                'actual_effect': actual_effect,
                'expected_effect': expected_effect,
                'confidence': confidence
            }
            
        elif task_type == 'PathwayAnalysis':
            actual_active = extracted.get('pathway_active')
            expected_active = expected_value.get('pathway_active')
            validation['match'] = actual_active == expected_active
            validation['details'] = {
                'actual_active': actual_active,
                'expected_active': expected_active,
                'confidence': confidence
            }
            
        elif task_type == 'FBA':
            actual_rate = extracted.get('growth_rate')
            expected_rate = expected_value.get('growth_rate')
            if actual_rate is not None and expected_rate is not None:
                try:
                    tolerance = 0.3  # 30% tolerance (consistent with BioLLM)
                    validation['match'] = abs(float(actual_rate) - float(expected_rate)) / max(float(expected_rate), 0.001) < tolerance
                except:
                    validation['match'] = False
            validation['details'] = {
                'actual_growth_rate': actual_rate,
                'expected_growth_rate': expected_rate,
                'confidence': confidence
            }
        
        return validation


class BaselineResultProcessor:
    """Main processor for baseline results."""
    
    AGENT_TYPES = ['LLMOnly', 'ReAct', 'ReActCode', 'Biomni', 'Input part', 'Experiment part']
    
    def __init__(self, 
                 baseline_dir: str = 'TestStruct/BaseLine',
                 dataset_path: str = 'DataSet/Summary/Complete_Dataset.json',
                 use_llm: bool = True):
        self.baseline_dir = Path(baseline_dir)
        self.dataset_path = Path(dataset_path)
        self.extractor = BaselineLLMExtractor(use_llm=use_llm)
        self.validator = BaselineResultValidator()
        self.dataset = self._load_dataset()
    
    def _load_dataset(self) -> Dict[str, Any]:
        """Load dataset for expected results."""
        with open(self.dataset_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if isinstance(data, list):
            return {e['entry_id']: e for e in data}
        elif isinstance(data, dict) and 'entries' in data:
            return {e['entry_id']: e for e in data['entries']}
        return data
    
    def _read_output_file(self, output_path: Path, agent_type: str = None) -> str:
        """Read and parse output file (txt or json).
        
        Args:
            output_path: Path to the output file
            agent_type: Type of agent (LLMOnly, ReAct, ReActCode, Biomni)
        """
        if not output_path.exists():
            return ""
        
        with open(output_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # If JSON, extract text content
        if output_path.suffix == '.json':
            try:
                data = json.loads(content)
                if isinstance(data, dict) and 'steps' in data:
                    # ReAct/ReActCode format
                    texts = []
                    for step in data['steps']:
                        if 'response' in step:
                            texts.append(step['response'])
                    return '\n'.join(texts)
                elif isinstance(data, list):
                    # Biomni format (list of messages)
                    return json.dumps(data)
            except json.JSONDecodeError:
                return content
        
        # Special preprocessing for Biomni - extract solution sections and tail
        if agent_type == 'Biomni':
            content = self._preprocess_biomni_output(content)
        
        return content
    
    def _preprocess_biomni_output(self, content: str) -> str:
        """Preprocess Biomni output to extract relevant result sections.
        
        Biomni outputs are very long (often 30-60KB) with results at the end.
        This method extracts:
        1. All <solution>...</solution> sections
        2. The last 3000 characters (conclusion/result section)
        
        This avoids overwhelming the LLM with generated code while preserving
        the actual experiment results.
        """
        extracted_parts = []
        
        # Extract all <solution>...</solution> sections
        solution_pattern = r'<solution[^>]*>(.*?)</solution>'
        solutions = re.findall(solution_pattern, content, re.DOTALL | re.IGNORECASE)
        
        if solutions:
            extracted_parts.append("=== Extracted Solution Sections ===")
            for i, sol in enumerate(solutions, 1):
                sol_text = sol.strip()
                if sol_text:
                    extracted_parts.append(f"\n[Solution {i}]:\n{sol_text}")
        
        # Also look for result patterns outside solution tags
        result_patterns = [
            r'(?:Final\s+)?[Cc]onclusion[:\s].*',
            r'[Rr]esult[:\s].*?(?:essential|non-essential|growth|flux|active|inactive).*',
            r'growth[\s_]?rate[:\s=]*[\d.]+',
            r'(?:is|are)\s+(?:essential|non-essential|ESSENTIAL|NON-ESSENTIAL)',
            r'can_grow[:\s]*(?:True|False|true|false)',
            r'pathway.*(?:active|inactive)',
            r'effect.*(?:increase|decrease|no.?change)',
        ]
        
        # Extract conclusion/result section from tail
        tail_length = 3000
        if len(content) > tail_length:
            tail_content = content[-tail_length:]
        else:
            tail_content = content
        
        # Also get first 1500 chars (task summary)
        head_content = content[:1500] if len(content) > 1500 else content
        
        # Combine: head (task info) + solutions + tail (conclusions)
        final_output = []
        
        # Add task summary from head
        final_output.append("=== Task Summary ===")
        # Find the experimental request part
        exp_start = head_content.find("=== Experimental Request ===")
        if exp_start >= 0:
            exp_section = head_content[exp_start:exp_start+800]
            final_output.append(exp_section)
        else:
            final_output.append(head_content[:800])
        
        # Add solution sections
        if extracted_parts:
            final_output.extend(extracted_parts)
        
        # Add tail section with conclusion
        final_output.append("\n=== Results and Conclusion (from end of output) ===")
        final_output.append(tail_content)
        
        result = "\n".join(final_output)
        
        # Log preprocessing info
        original_len = len(content)
        new_len = len(result)
        if original_len > 10000:
            print(f"    [Biomni preprocess] {original_len} -> {new_len} chars "
                  f"(found {len(solutions)} solution sections)")
        
        return result
    
    def _get_task_type(self, entry_id: str) -> str:
        """Determine task type from entry_id."""
        if '_FBA_' in entry_id:
            return 'FBA'
        elif '_GK_' in entry_id:
            return 'GeneKnockout'
        elif '_PP_' in entry_id:
            return 'PhenotypePrediction'
        elif '_CA_' in entry_id:
            return 'ConstraintBasedAnalysis'
        elif '_PA_' in entry_id:
            return 'PathwayAnalysis'
        return 'Unknown'
    
    def process_single_case(self, agent_type: str, entry_id: str, 
                            run_id: str = 'run_1', 
                            save_result: bool = True) -> Dict[str, Any]:
        """Process a single baseline case."""
        # Entry directory (parent of run_1)
        entry_dir = self.baseline_dir / agent_type / 'results' / entry_id
        run_dir = entry_dir / run_id
        
        # Special handling for Experiment part: check for 09_validation.json first
        if agent_type == 'Experiment part':
            validation_file = run_dir / '09_validation.json'
            if validation_file.exists():
                try:
                    with open(validation_file, 'r', encoding='utf-8') as f:
                        validation_data = json.load(f)
                    
                    # Return the validation result in the expected format
                    validation_result = validation_data.get('validation_result', {})
                    extracted_results = validation_data.get('extracted_results', {})
                    
                    # Get task type and expected results for consistency
                    task_type = self._get_task_type(entry_id)
                    dataset_entry = self.dataset.get(entry_id, {})
                    expected_results = dataset_entry.get('expected_results', {})
                    
                    result = {
                        'entry_id': entry_id,
                        'agent_type': agent_type,
                        'task_type': task_type,
                        'run_id': run_id,
                        'success': validation_data.get('success', True),
                        'match': validation_result.get('match', False),
                        'extracted_result': extracted_results,
                        'expected_result': expected_results,
                        'validation_details': validation_result.get('details', {}),
                        'timestamp': datetime.now().isoformat(),
                        'note': 'Validation result from Experiment part 09_validation.json'
                    }
                    
                    # Also save in the standard location for consistency
                    if save_result:
                        standard_validation_file = entry_dir / f'validation_{run_id}.json'
                        with open(standard_validation_file, 'w', encoding='utf-8') as f:
                            json.dump(result, f, indent=2, ensure_ascii=False)
                    
                    return result
                except Exception as e:
                    # If reading 09_validation.json fails, fall through to normal processing
                    pass
        
        # Find output file
        output_txt = run_dir / '10_output.txt'
        output_json = run_dir / '10_output.json'
        
        if output_txt.exists():
            output_path = output_txt
        elif output_json.exists():
            output_path = output_json
        else:
            return {
                'entry_id': entry_id,
                'agent_type': agent_type,
                'success': False,
                'error': 'No output file found'
            }
        
        # Special handling for Experiment part JSON format
        if agent_type == 'Experiment part' and output_path.suffix == '.json':
            try:
                with open(output_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # If Experiment part output already contains validation results
                if isinstance(data, dict) and 'validation' in data:
                    validation_data = data['validation']
                    validation_result = validation_data.get('validation_result', {})
                    extracted_results = validation_data.get('extracted_results', {})
                    
                    # Get task type and expected results
                    task_type = self._get_task_type(entry_id)
                    dataset_entry = self.dataset.get(entry_id, {})
                    expected_results = dataset_entry.get('expected_results', {})
                    
                    result = {
                        'entry_id': entry_id,
                        'agent_type': agent_type,
                        'task_type': task_type,
                        'run_id': run_id,
                        'success': validation_data.get('success', True),
                        'match': validation_result.get('match', False),
                        'extracted_result': extracted_results,
                        'expected_result': expected_results,
                        'validation_details': validation_result.get('details', {}),
                        'timestamp': datetime.now().isoformat(),
                        'note': 'Validation result from Experiment part 10_output.json'
                    }
                    
                    # Save validation result to entry directory (same level as run_1)
                    if save_result:
                        validation_file = entry_dir / f'validation_{run_id}.json'
                        with open(validation_file, 'w', encoding='utf-8') as f:
                            json.dump(result, f, indent=2, ensure_ascii=False)
                    
                    return result
            except Exception as e:
                # If JSON parsing fails, fall through to normal text extraction
                pass
        
        # Read output content (with special preprocessing for Biomni)
        output_content = self._read_output_file(output_path, agent_type=agent_type)
        
        if not output_content:
            return {
                'entry_id': entry_id,
                'agent_type': agent_type,
                'success': False,
                'error': 'Empty output file'
            }
        
        # Get task type and expected results
        task_type = self._get_task_type(entry_id)
        dataset_entry = self.dataset.get(entry_id, {})
        expected_results = dataset_entry.get('expected_results', {})
        
        # Extract results using LLM or patterns
        extracted = self.extractor.extract(output_content, task_type, dataset_entry)
        
        # Validate against expected
        validation = self.validator.validate(extracted, expected_results, task_type)
        
        # Determine match status
        match_status = validation.get('match', False)
        
        result = {
            'entry_id': entry_id,
            'agent_type': agent_type,
            'task_type': task_type,
            'run_id': run_id,
            'success': True,
            'match': match_status,
            'extracted_result': extracted,
            'expected_result': expected_results,
            'validation_details': validation.get('details', {}),
            'timestamp': datetime.now().isoformat()
        }
        
        # Save validation result to entry directory (same level as run_1)
        if save_result:
            validation_file = entry_dir / f'validation_{run_id}.json'
            with open(validation_file, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
        
        return result
    
    def process_all_baselines(self, 
                              agent_types: List[str] = None,
                              limit: int = None,
                              save_results: bool = True) -> Dict[str, Any]:
        """Process all baseline results and generate summary statistics."""
        if agent_types is None:
            agent_types = self.AGENT_TYPES
        
        all_results = defaultdict(lambda: defaultdict(dict))
        summary = defaultdict(lambda: defaultdict(lambda: {
            'total': 0, 'match': 0, 'extraction_failed': 0
        }))
        
        for agent_type in agent_types:
            results_dir = self.baseline_dir / agent_type / 'results'
            if not results_dir.exists():
                print(f"⚠️  {results_dir} does not exist")
                continue
            
            print(f"\n{'='*60}")
            print(f"Processing {agent_type}...")
            print(f"{'='*60}")
            
            entry_dirs = list(results_dir.iterdir())
            if limit:
                entry_dirs = entry_dirs[:limit]
            
            for i, entry_dir in enumerate(entry_dirs):
                if not entry_dir.is_dir():
                    continue
                
                entry_id = entry_dir.name
                run_dir = entry_dir / 'run_1'
                
                if not run_dir.exists():
                    continue
                
                # Process
                result = self.process_single_case(
                    agent_type, entry_id, 
                    save_result=save_results
                )
                
                all_results[agent_type][entry_id] = result
                
                # Update summary
                task_type = result.get('task_type', 'Unknown')
                summary[agent_type][task_type]['total'] += 1
                
                if result.get('success'):
                    if result.get('match'):
                        summary[agent_type][task_type]['match'] += 1
                    
                    confidence = result.get('extracted_result', {}).get('confidence', 0)
                    if confidence < 0.3:
                        summary[agent_type][task_type]['extraction_failed'] += 1
                
                # Progress indicator
                if (i + 1) % 50 == 0:
                    print(f"  Processed {i + 1}/{len(entry_dirs)} entries...")
        
        # Calculate match rates
        final_summary = self._calculate_summary(summary, agent_types)
        
        return {
            'summary': final_summary,
            'details': dict(all_results),
            'timestamp': datetime.now().isoformat()
        }
    
    def _calculate_summary(self, summary: Dict, agent_types: List[str]) -> Dict[str, Any]:
        """Calculate summary statistics."""
        final_summary = {}
        
        for agent_type in agent_types:
            final_summary[agent_type] = {
                'by_task': {},
                'overall': {'total': 0, 'match': 0, 'match_rate': 0.0}
            }
            
            total_all = 0
            match_all = 0
            
            for task_type, stats in summary[agent_type].items():
                total = stats['total']
                match = stats['match']
                rate = match / total * 100 if total > 0 else 0
                
                final_summary[agent_type]['by_task'][task_type] = {
                    'total': total,
                    'match': match,
                    'match_rate': round(rate, 2),
                    'extraction_failed': stats['extraction_failed']
                }
                
                total_all += total
                match_all += match
            
            final_summary[agent_type]['overall'] = {
                'total': total_all,
                'match': match_all,
                'match_rate': round(match_all / total_all * 100, 2) if total_all > 0 else 0
            }
        
        return final_summary
    
    def print_summary(self, results: Dict[str, Any]):
        """Print formatted summary of validation results."""
        print("\n" + "=" * 100)
        print("Baseline Validation Summary (LLM-assisted Extraction)")
        print("=" * 100)
        
        summary = results.get('summary', {})
        
        # Print by agent type
        for agent_type in self.AGENT_TYPES:
            if agent_type not in summary:
                continue
            
            agent_summary = summary[agent_type]
            overall = agent_summary['overall']
            
            print(f"\n{agent_type}")
            print("-" * 70)
            print(f"{'Task Type':<25} {'Total':<8} {'Match':<8} {'Rate':<10} {'LowConf':<8}")
            print("-" * 70)
            
            for task_type in ['FBA', 'GeneKnockout', 'PhenotypePrediction', 
                              'ConstraintBasedAnalysis', 'PathwayAnalysis']:
                if task_type in agent_summary['by_task']:
                    stats = agent_summary['by_task'][task_type]
                    print(f"{task_type:<25} {stats['total']:<8} {stats['match']:<8} "
                          f"{stats['match_rate']:.2f}%    {stats.get('extraction_failed', 0):<8}")
            
            print("-" * 70)
            print(f"{'Overall':<25} {overall['total']:<8} {overall['match']:<8} "
                  f"{overall['match_rate']:.2f}%")
        
        # Print comparison table
        print("\n" + "=" * 100)
        print("Agent Comparison (Overall Match Rate)")
        print("=" * 100)
        print(f"{'Agent':<15} {'Total':<8} {'Match':<8} {'Match Rate':<12}")
        print("-" * 50)
        
        for agent_type in self.AGENT_TYPES:
            if agent_type not in summary:
                continue
            overall = summary[agent_type]['overall']
            print(f"{agent_type:<15} {overall['total']:<8} {overall['match']:<8} "
                  f"{overall['match_rate']:.2f}%")


def main():
    """Main entry point for baseline result processing."""
    parser = argparse.ArgumentParser(
        description='Process and validate baseline experiment results'
    )
    parser.add_argument('--agent', type=str, 
                        help='Specific agent type to process')
    parser.add_argument('--entry-id', type=str, 
                        help='Specific entry ID to process')
    parser.add_argument('--no-llm', action='store_true', 
                        help='Disable LLM extraction (use pattern matching only)')
    parser.add_argument('--no-save', action='store_true', 
                        help='Do not save validation results')
    parser.add_argument('--limit', type=int, 
                        help='Limit number of entries to process per agent')
    parser.add_argument('--output', type=str, 
                        default='baseline_llm_validation_summary.json',
                        help='Output file for summary')
    
    args = parser.parse_args()
    
    processor = BaselineResultProcessor(use_llm=not args.no_llm)
    
    if args.entry_id and args.agent:
        # Process single case
        result = processor.process_single_case(
            args.agent, args.entry_id, 
            save_result=not args.no_save
        )
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        # Process all baselines
        agent_types = [args.agent] if args.agent else None
        results = processor.process_all_baselines(
            agent_types=agent_types,
            limit=args.limit,
            save_results=not args.no_save
        )
        processor.print_summary(results)
        
        # Save summary
        output_path = Path('TestStruct/BaseLine') / args.output
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results['summary'], f, indent=2, ensure_ascii=False)
        print(f"\n✓ Summary saved to: {output_path}")


if __name__ == '__main__':
    main()

