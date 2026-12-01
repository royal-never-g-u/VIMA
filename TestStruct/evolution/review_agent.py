"""
ReviewAgent - LLM-based experiment review and correction system

This module provides a ReviewAgent that analyzes metabolic modeling experiments
and generates corrected configurations to improve results.

Key capabilities:
- Analyze experiment execution results
- Detect model selection errors (e.g., using E. coli model for yeast experiments)
- Generate corrected configurations
- Provide improvement suggestions for self-evolution
"""

import json
import re
from pathlib import Path
from typing import Dict, Any, Optional


class BioLLMReviewClient:
    """
    LLM client wrapper for ReviewAgent using BioLLMClient.
    
    This class provides the interface for calling LLM in the review process.
    LLM calls in ReviewAgent should NEVER be disabled as they are essential
    for the self-evolution mechanism.
    """

    def __init__(self):
        """Initialize LLM client using BioLLM's unified client."""
        try:
            # Use BioLLM's unified LLM client
            from BioLLM.llm_client import get_llm_client
            self.client = get_llm_client(force_new=True)
            self._initialized = True
        except Exception as e:
            print(f"⚠️  Warning: LLM client initialization failed: {e}")
            print("   Attempting fallback initialization...")
            self._initialized = False
            self._init_error = str(e)
            
            # Fallback: try direct initialization
            try:
                from BioLLM.llm_client import BioLLMClient
                from BioLLM.config import API_KEY, MODEL_NAME
                self.client = BioLLMClient(
                    api_key=API_KEY,
                    model_name=MODEL_NAME
                )
                self._initialized = True
                print("   ✅ Fallback initialization successful")
            except Exception as fallback_error:
                print(f"   ❌ Fallback also failed: {fallback_error}")
                self.client = None

    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Generate LLM response for review.
        
        Args:
            prompt: User prompt with experiment details
            system_prompt: System prompt for review instructions
            
        Returns:
            LLM response string
            
        Raises:
            RuntimeError: If LLM is not initialized or call fails
        """
        if not self._initialized or self.client is None:
            raise RuntimeError(
                f"LLM client not initialized. Original error: {getattr(self, '_init_error', 'Unknown')}"
            )
        
        try:
            # Use the complete method for simple prompt/system_prompt interface
            return self.client.complete(
                prompt=prompt,
                system_prompt=system_prompt,
                temperature=0.3  # Lower temperature for more consistent review results
            )
        except Exception as e:
            raise RuntimeError(f"LLM call failed: {str(e)}") from e


class ReviewAgent:
    """
    LLM-based agent for reviewing and correcting metabolic modeling experiments.
    
    The ReviewAgent analyzes all aspects of an experiment execution:
    - Input text (user requirements)
    - CoreTable (LLM's understanding)
    - Config (generated configuration)
    - Execution results and errors
    - Model selection correctness
    
    It then generates a corrected configuration to fix identified issues.
    
    Key feature: Model selection error detection
    - Detects when wrong model is used for organism (e.g., iJO1366 for yeast)
    - Provides explicit model correction in output
    """
    
    # Model-organism mapping for validation
    MODEL_ORGANISM_MAP = {
        # E. coli models
        'iJO1366': 'Escherichia coli',
        'iAF1260': 'Escherichia coli',
        'iML1515': 'Escherichia coli',
        'E_coli_Core': 'Escherichia coli',
        'e_coli_core': 'Escherichia coli',
        'MG1655': 'Escherichia coli',
        # Yeast models
        'Yeast5': 'Saccharomyces cerevisiae',
        'yeast5': 'Saccharomyces cerevisiae',
        'Yeast7': 'Saccharomyces cerevisiae',
        'Yeast8': 'Saccharomyces cerevisiae',
        'iMM904': 'Saccharomyces cerevisiae',
        'iND750': 'Saccharomyces cerevisiae',
    }
    
    def __init__(self, llm_wrapper=None, prompt_file: Optional[str] = None):
        """
        Initialize ReviewAgent.
        
        Args:
            llm_wrapper: LLM wrapper instance. If None, will create BioLLMReviewClient.
            prompt_file: Path to system prompt file. If None, uses default location.
        """
        # Initialize LLM client - this should NEVER be disabled
        if llm_wrapper is None:
            self.llm = BioLLMReviewClient()
        else:
            self.llm = llm_wrapper
        
        # Load system prompt
        if prompt_file is None:
            # Default location
            base_dir = Path(__file__).parent.parent.parent
            prompt_file = base_dir / "BioLLM" / "Agent Prompts" / "System Prompts" / "Review Prompt.txt"
        
        self.system_prompt = self._load_prompt(prompt_file)
    
    def _load_prompt(self, prompt_file: Path) -> str:
        """
        Load system prompt from file.
        
        The prompt file should be at:
        BioLLM/Agent Prompts/System Prompts/Review Prompt.txt
        
        This file contains all review instructions including:
        - Model selection error detection
        - Biological parameter ranges
        - Common error patterns
        - Output format requirements
        """
        try:
            with open(prompt_file, 'r', encoding='utf-8') as f:
                content = f.read()
                if not content.strip():
                    raise ValueError("Prompt file is empty")
                return content
        except FileNotFoundError:
            raise RuntimeError(
                f"Review prompt file not found at: {prompt_file}\n"
                "Please ensure BioLLM/Agent Prompts/System Prompts/Review Prompt.txt exists."
            )
        except Exception as e:
            raise RuntimeError(f"Failed to load review prompt: {e}")
    
    def _detect_model_mismatch(
        self,
        entry: Dict[str, Any],
        config: Dict[str, Any],
        input_text: str
    ) -> Dict[str, Any]:
        """
        Detect model-organism mismatch before LLM call.
        
        This provides a deterministic check for model selection errors
        that can be used even if LLM call fails.
        
        Returns:
            Dict with mismatch information if detected, empty dict otherwise
        """
        result = {
            'detected': False,
            'expected_model': None,
            'actual_model': None,
            'reason': None
        }
        
        # Get model from config
        actual_model = config.get('model_name') or config.get('MODEL_NAME')
        if not actual_model:
            return result
        
        # Get expected model from entry
        expected_model = entry.get('model', {}).get('name')
        
        # Get experimental setup
        exp_setup = entry.get('experimental_setup', {})
        organism = exp_setup.get('organism', '')
        gene_knockouts = exp_setup.get('gene_knockouts', [])
        
        # Check 1: Direct model name mismatch
        if expected_model and actual_model:
            expected_lower = expected_model.lower()
            actual_lower = actual_model.lower()
            
            # Check if one is yeast and one is E. coli
            expected_is_yeast = 'yeast' in expected_lower or expected_lower in ['imm904', 'ind750']
            actual_is_yeast = 'yeast' in actual_lower or actual_lower in ['imm904', 'ind750']
            
            expected_is_ecoli = any(m in expected_lower for m in ['ijo1366', 'iaf1260', 'iml1515', 'e_coli', 'mg1655'])
            actual_is_ecoli = any(m in actual_lower for m in ['ijo1366', 'iaf1260', 'iml1515', 'e_coli', 'mg1655'])
            
            if (expected_is_yeast and actual_is_ecoli) or (expected_is_ecoli and actual_is_yeast):
                result['detected'] = True
                result['expected_model'] = expected_model
                result['actual_model'] = actual_model
                result['reason'] = f"Model mismatch: expected {expected_model} but got {actual_model}"
                return result
        
        # Check 2: Gene ID pattern mismatch
        if gene_knockouts:
            first_gene = gene_knockouts[0] if gene_knockouts else ''
            
            # Yeast gene pattern: Y followed by letters and numbers (e.g., YAL001C)
            is_yeast_gene = bool(re.match(r'^Y[A-Z]{2}\d{3}[A-Z]', first_gene))
            # E. coli gene pattern: b followed by numbers (e.g., b0001)
            is_ecoli_gene = bool(re.match(r'^b\d{4}', first_gene))
            
            actual_lower = actual_model.lower() if actual_model else ''
            actual_is_ecoli = any(m in actual_lower for m in ['ijo1366', 'iaf1260', 'iml1515', 'e_coli', 'mg1655'])
            actual_is_yeast = 'yeast' in actual_lower or actual_lower in ['imm904', 'ind750']
            
            if is_yeast_gene and actual_is_ecoli:
                result['detected'] = True
                result['expected_model'] = expected_model or 'Yeast5'
                result['actual_model'] = actual_model
                result['reason'] = f"Gene {first_gene} is a yeast gene but model {actual_model} is for E. coli"
                return result
            elif is_ecoli_gene and actual_is_yeast:
                result['detected'] = True
                result['expected_model'] = expected_model or 'iJO1366'
                result['actual_model'] = actual_model
                result['reason'] = f"Gene {first_gene} is an E. coli gene but model {actual_model} is for yeast"
                return result
        
        # Check 3: Organism name in input text vs model
        if organism:
            organism_lower = organism.lower()
            is_yeast_organism = 'saccharomyces' in organism_lower or 'yeast' in organism_lower
            is_ecoli_organism = 'escherichia' in organism_lower or 'e. coli' in organism_lower or 'e.coli' in organism_lower
            
            actual_lower = actual_model.lower() if actual_model else ''
            actual_is_ecoli = any(m in actual_lower for m in ['ijo1366', 'iaf1260', 'iml1515', 'e_coli', 'mg1655'])
            actual_is_yeast = 'yeast' in actual_lower or actual_lower in ['imm904', 'ind750']
            
            if is_yeast_organism and actual_is_ecoli:
                result['detected'] = True
                result['expected_model'] = expected_model or 'Yeast5'
                result['actual_model'] = actual_model
                result['reason'] = f"Organism is {organism} but model {actual_model} is for E. coli"
                return result
            elif is_ecoli_organism and actual_is_yeast:
                result['detected'] = True
                result['expected_model'] = expected_model or 'iJO1366'
                result['actual_model'] = actual_model
                result['reason'] = f"Organism is {organism} but model {actual_model} is for yeast"
                return result
        
        return result
    
    def review_and_fix(self, run1_dir: Path, entry: Dict[str, Any]) -> Dict[str, Any]:
        """
        Review Run 1 execution and generate corrected configuration.
        
        This is the main entry point for the ReviewAgent. It reads all files from
        Run 1, constructs a comprehensive prompt, calls the LLM, and parses the response.
        
        Args:
            run1_dir: Path to Run 1 directory containing execution files
            entry: Dataset entry (contains experimental_setup and model info, NOT expected_results)
        
        Returns:
            Dictionary containing:
                - needs_improvement: bool, whether improvements are needed
                - issues_found: list of issues identified
                - corrected_config: dict, corrected configuration (None if no improvement needed)
                - corrections_made: list of corrections applied
                - explanation: str, explanation of the review and corrections
                - model_mismatch_detected: bool, whether model-organism mismatch was detected
        """
        # Read all files from Run 1
        files = self._read_run1_files(run1_dir)
        
        # Pre-check for model mismatch (deterministic check)
        model_mismatch = self._detect_model_mismatch(
            entry=entry,
            config=files['config'],
            input_text=files['input_text']
        )
        
        # Build comprehensive prompt
        prompt = self._build_comprehensive_prompt(
            input_text=files['input_text'],
            coretable=files['coretable'],
            config=files['config'],
            result=files['result'],
            execution_error=files['execution_error'],
            entry_setup=entry.get('experimental_setup', {}),
            organism=entry.get('model', {}).get('organism', 'E. coli'),
            expected_model=entry.get('model', {}).get('name'),
            model_mismatch=model_mismatch
        )
        
        # Call LLM
        try:
            response = self.llm.generate(
                prompt=prompt,
                system_prompt=self.system_prompt
            )
        except Exception as e:
            # If LLM fails but we detected model mismatch, return deterministic fix
            if model_mismatch['detected']:
                return self._create_model_mismatch_fix(model_mismatch, files['config'], entry)
            
            return {
                'needs_improvement': False,
                'issues_found': [f'LLM call failed: {str(e)}'],
                'corrected_config': None,
                'corrections_made': [],
                'explanation': f'Failed to call LLM: {str(e)}',
                'model_mismatch_detected': False
            }
        
        # Parse LLM response
        review_result = self._parse_llm_response(response, files['config'])
        
        # Ensure model mismatch is captured even if LLM missed it
        if model_mismatch['detected'] and not review_result.get('model_mismatch_detected'):
            review_result = self._merge_model_mismatch_fix(review_result, model_mismatch, entry)

        # Post-process with deterministic corrections from dataset metadata
        review_result = self._augment_with_entry_parameters(review_result, entry)

        return review_result
    
    def _create_model_mismatch_fix(
        self,
        model_mismatch: Dict[str, Any],
        original_config: Dict[str, Any],
        entry: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create a fix result for model mismatch when LLM fails."""
        expected_model = model_mismatch.get('expected_model') or entry.get('model', {}).get('name')
        actual_model = model_mismatch.get('actual_model')
        reason = model_mismatch.get('reason', 'Model-organism mismatch detected')
        
        # Create corrected config
        corrected_config = dict(original_config)
        corrected_config['model_name'] = expected_model
        corrected_config['MODEL_NAME'] = expected_model
        
        return {
            'needs_improvement': True,
            'issues_found': [
                f"CRITICAL MODEL SELECTION ERROR: {reason}",
                f"Expected model: {expected_model}, Actual model: {actual_model}"
            ],
            'corrected_config': corrected_config,
            'corrected_instructions': f"Use model {expected_model} instead of {actual_model}. The original model selection was incorrect for this organism/experiment.",
            'corrections_made': [
                f"Changed model from {actual_model} to {expected_model}"
            ],
            'explanation': f"Model selection error detected: {reason}. The experiment requires {expected_model} but was incorrectly configured to use {actual_model}.",
            'model_mismatch_detected': True
        }
    
    def _merge_model_mismatch_fix(
        self,
        review_result: Dict[str, Any],
        model_mismatch: Dict[str, Any],
        entry: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Merge model mismatch fix into existing review result."""
        expected_model = model_mismatch.get('expected_model') or entry.get('model', {}).get('name')
        actual_model = model_mismatch.get('actual_model')
        reason = model_mismatch.get('reason')
        
        # Ensure needs_improvement is True
        review_result['needs_improvement'] = True
        review_result['model_mismatch_detected'] = True
        
        # Add issue
        issues = review_result.get('issues_found', [])
        issues.insert(0, f"CRITICAL MODEL SELECTION ERROR: {reason}")
        review_result['issues_found'] = issues
        
        # Update corrected_config
        corrected_config = review_result.get('corrected_config') or {}
        corrected_config['model_name'] = expected_model
        corrected_config['MODEL_NAME'] = expected_model
        review_result['corrected_config'] = corrected_config
        
        # Add correction
        corrections = review_result.get('corrections_made', [])
        corrections.insert(0, f"Changed model from {actual_model} to {expected_model}")
        review_result['corrections_made'] = corrections
        
        return review_result
    
    def _read_run1_files(self, run1_dir: Path) -> Dict[str, Any]:
        """
        Read all relevant files from Run 1 directory.
        
        Args:
            run1_dir: Path to Run 1 directory
        
        Returns:
            Dictionary with file contents
        """
        files = {
            'input_text': '',
            'coretable': '',
            'config': {},
            'result': {},
            'execution_error': None
        }
        
        # Read input text
        input_file = run1_dir / "01_input_text.txt"
        if input_file.exists():
            with open(input_file, 'r', encoding='utf-8') as f:
                files['input_text'] = f.read()
        
        # Read coretable
        coretable_file = run1_dir / "03_coretable.txt"
        if coretable_file.exists():
            with open(coretable_file, 'r', encoding='utf-8') as f:
                files['coretable'] = f.read()
        
        # Read config (parse result)
        config_file = run1_dir / "04_parse_result.json"
        if config_file.exists():
            with open(config_file, 'r', encoding='utf-8') as f:
                files['config'] = json.load(f)
        
        # Read experiment result
        result_file = run1_dir / "05_experiment_result.json"
        if result_file.exists():
            with open(result_file, 'r', encoding='utf-8') as f:
                files['result'] = json.load(f)
        
        # Read execution info (for errors)
        exec_file = run1_dir / "execution_result.json"
        if exec_file.exists():
            with open(exec_file, 'r', encoding='utf-8') as f:
                exec_info = json.load(f)
                files['execution_error'] = exec_info.get('error')
        
        return files
    
    def _build_comprehensive_prompt(
        self,
        input_text: str,
        coretable: str,
        config: Dict[str, Any],
        result: Dict[str, Any],
        execution_error: Optional[str],
        entry_setup: Dict[str, Any],
        organism: str,
        expected_model: Optional[str] = None,
        model_mismatch: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Build comprehensive review prompt for LLM.
        
        This prompt includes all information about the experiment execution
        and asks the LLM to identify issues and generate a corrected configuration.
        """
        # Format setup info (exclude expected_results if present)
        setup_display = {k: v for k, v in entry_setup.items() if k != 'expected_results'}
        setup_json = json.dumps(setup_display, indent=2)
        
        # Format config
        config_json = json.dumps(config, indent=2)
        
        # Format result (limit size if too large)
        result_display = self._truncate_result(result)
        result_json = json.dumps(result_display, indent=2)
        
        # Model mismatch alert
        model_alert = ""
        if model_mismatch and model_mismatch.get('detected'):
            model_alert = f"""
### ⚠️ MODEL SELECTION ERROR DETECTED (Pre-check)
**This is a CRITICAL issue that MUST be addressed in your response.**
- Expected model: {model_mismatch.get('expected_model')}
- Actual model used: {model_mismatch.get('actual_model')}
- Reason: {model_mismatch.get('reason')}

You MUST include this model correction in your corrected_config and set "model_mismatch_detected": true.
"""
        
        # Build prompt
        prompt = f"""# Metabolic Modeling Experiment Review and Fix

You are reviewing a metabolic modeling experiment that has been executed. Your task is to:
1. Analyze whether the experiment was set up correctly
2. Identify any issues or errors (especially MODEL SELECTION ERRORS)
3. **Generate a corrected configuration** if improvements are needed

---

## Experiment Information

### Expected Model (from dataset)
{expected_model or 'Not specified'}
{model_alert}

### User's Request (Input)
```
{input_text}
```

### LLM's Understanding (CoreTable)
```
{coretable}
```

### Generated Configuration (Config - Parse Result)
```json
{config_json}
```

### Experimental Conditions from Dataset
```json
{setup_json}
```

### Run 1 Execution Result
```json
{result_json}
```

### Execution Error (if any)
```
{execution_error if execution_error else 'No error - execution completed successfully'}
```

### Organism
{organism}

---

## Your Task

**Analyze the above information and determine:**

1. **MODEL SELECTION CHECK (CRITICAL)**
   - Does the model_name in Config match the expected model from dataset?
   - Is the model appropriate for the organism? (E. coli models for E. coli, Yeast models for yeast)
   - If there's a mismatch, this is a CRITICAL error that MUST be corrected

2. **Was the experiment set up correctly?**
   - Does the Config correctly reflect the Input requirements?
   - Are all parameters from the Input captured in the Config?
   - Are parameters biologically reasonable for {organism}?
   - Is there consistency between Input → CoreTable → Config?

3. **What went wrong (if anything)?**
   - Execution errors (KeyError, Infeasible, ValueError, etc.)
   - Result anomalies (NaN, Inf, unreasonable values, zero growth when it shouldn't be)
   - Missing parameters that were mentioned in Input
   - Incorrect parameter values (too high/low, wrong units, wrong signs)
   - Logical inconsistencies (e.g., aerobic but no oxygen)

4. **How to fix it?**
   - Generate a **corrected Config** (complete JSON object with ALL fields)
   - The corrected Config should be directly usable (same format as input Config)
   - Only change what needs to be changed - preserve correct values
   - Base changes on biological knowledge and Input requirements
   - **If model mismatch detected, MODEL_NAME correction is REQUIRED**

---

## Output Format (JSON)

**IMPORTANT**: Provide ONLY a valid JSON object with this exact structure:

```json
{{
  "needs_improvement": true,
  
  "model_mismatch_detected": true,
  
  "issues_found": [
    "CRITICAL: Model selection error - expected Yeast5 but got iJO1366",
    "Issue 2: Description of second issue found",
    "Issue 3: Description of third issue found"
  ],
  
  "corrected_config": {{
    "EXPERIMENT_TYPE": "GeneKnockout",
    "MODEL_NAME": "Yeast5",
    "model_name": "Yeast5",
    "ORGANISM": "Saccharomyces cerevisiae",
    "GLUCOSE_UPTAKE": -10.0,
    "OXYGEN_UPTAKE": -20.0,
    "AEROBIC": true
  }},
  
  "corrected_instructions": "Use the correct model Yeast5 for this yeast experiment. The original configuration incorrectly used iJO1366 (E. coli model).",
  
  "corrections_made": [
    "1. CRITICAL: Changed MODEL_NAME from iJO1366 to Yeast5 (model-organism mismatch)",
    "2. Fixed glucose uptake from -100 to -10 (biological range)",
    "3. Added missing parameter X"
  ],
  
  "explanation": "Brief explanation of what was wrong and how it was fixed. The experiment had X main issues: (1) CRITICAL model selection error - used E. coli model for yeast experiment, (2) ..., (3) ... These were corrected by..."
}}
```

If no improvement is needed, set "needs_improvement": false and "model_mismatch_detected": false, and provide null for corrected_config.
"""
        
        return prompt
    
    def _truncate_result(self, result: Dict[str, Any], max_length: int = 5000) -> Dict[str, Any]:
        """
        Truncate result dictionary if too large (to avoid token limits).
        """
        result_str = json.dumps(result)
        
        if len(result_str) <= max_length:
            return result
        
        # Truncate large fields
        truncated = {}
        for key, value in result.items():
            if key == 'comprehensive_report' and isinstance(value, str) and len(value) > 1000:
                truncated[key] = value[:1000] + "\n...[truncated]..."
            elif key == 'fluxes' and isinstance(value, dict) and len(value) > 50:
                # Keep only first 50 fluxes
                truncated[key] = {k: v for k, v in list(value.items())[:50]}
                truncated[key]['_truncated'] = f'{len(value) - 50} more fluxes omitted'
            else:
                truncated[key] = value
        
        return truncated

    def _extract_entry_parameters(self, entry: Dict[str, Any]) -> Dict[str, Any]:
        """Pull structured parameters (GAM/NGAM) from the dataset entry if available."""
        params: Dict[str, Any] = {}

        comp_params = entry.get('computational_parameters') or {}
        parameter_block = comp_params.get('parameters') or {}

        gam_info = parameter_block.get('GAM')
        if isinstance(gam_info, dict):
            gam_value = gam_info.get('value')
            if isinstance(gam_value, (int, float)):
                params['GAM_VALUE'] = gam_value

        ngam_info = parameter_block.get('NGAM')
        if isinstance(ngam_info, dict):
            ngam_value = ngam_info.get('value')
            if isinstance(ngam_value, (int, float)):
                params['NGAM_VALUE'] = ngam_value
                # Default reaction identifier if none supplied in entry
                params['NGAM_REACTION_ID'] = parameter_block.get('NGAM_REACTION_ID', 'ATPM')

        return params

    def _augment_with_entry_parameters(
        self,
        review_result: Dict[str, Any],
        entry: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Merge deterministic dataset parameters into the review output."""
        if not review_result or not review_result.get('needs_improvement'):
            return review_result

        extracted_params = self._extract_entry_parameters(entry)
        if not extracted_params:
            return review_result

        corrected_config = review_result.get('corrected_config') or {}

        # Inject template-aligned keys without overwriting explicit LLM choices
        if 'GAM_VALUE' in extracted_params and 'GAM_VALUE' not in corrected_config:
            corrected_config['GAM_VALUE'] = extracted_params['GAM_VALUE']
        if 'NGAM_VALUE' in extracted_params and 'NGAM_VALUE' not in corrected_config:
            corrected_config['NGAM_VALUE'] = extracted_params['NGAM_VALUE']
        if 'NGAM_REACTION_ID' in extracted_params and 'NGAM_REACTION_ID' not in corrected_config:
            corrected_config['NGAM_REACTION_ID'] = extracted_params['NGAM_REACTION_ID']

        # Maintain backward-compatible aliases commonly used in existing configs
        if 'GAM_VALUE' in extracted_params and 'GAM' not in corrected_config:
            corrected_config['GAM'] = extracted_params['GAM_VALUE']
        if 'NGAM_VALUE' in extracted_params and 'NGAM' not in corrected_config:
            corrected_config['NGAM'] = extracted_params['NGAM_VALUE']

        review_result['corrected_config'] = corrected_config

        # Ensure the instructions clearly direct the downstream agent to set these values
        instructions = review_result.get('corrected_instructions') or ""
        maintenance_lines = []
        if 'GAM_VALUE' in extracted_params:
            maintenance_lines.append(
                f"Set `GAM_VALUE = {extracted_params['GAM_VALUE']}` (document Growth Associated Maintenance explicitly)."
            )
        if 'NGAM_VALUE' in extracted_params:
            ngam_line = (
                f"Set `NGAM_VALUE = {extracted_params['NGAM_VALUE']}` and `NGAM_REACTION_ID = '{extracted_params.get('NGAM_REACTION_ID', 'ATPM')}'` so ATP maintenance is enforced."
            )
            maintenance_lines.append(ngam_line)

        if maintenance_lines:
            addition = "\n".join(f"- {line}" for line in maintenance_lines)
            if instructions.strip():
                instructions = instructions.rstrip() + "\n\n# Maintenance energy constraints\n" + addition
            else:
                instructions = "# Maintenance energy constraints\n" + addition
            review_result['corrected_instructions'] = instructions

            corrections_made = review_result.get('corrections_made') or []
            maintenance_note = "Added explicit GAM/NGAM maintenance settings to match dataset metadata."
            if maintenance_note not in corrections_made:
                corrections_made.append(maintenance_note)
                review_result['corrections_made'] = corrections_made

        return review_result
    
    def _parse_llm_response(self, response: str, original_config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse LLM's JSON response.
        
        The LLM should return a JSON object with the review results.
        This method extracts and validates the JSON.
        """
        try:
            # Try to extract JSON from response
            # Look for JSON object (anything between outermost { and })
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            
            if not json_match:
                return self._create_fallback_response(
                    "No JSON found in LLM response",
                    original_config
                )
            
            # Parse JSON
            result = json.loads(json_match.group(0))
            
            # Validate required fields
            required_fields = ['needs_improvement', 'issues_found', 'explanation']
            for field in required_fields:
                if field not in result:
                    return self._create_fallback_response(
                        f"Missing required field: {field}",
                        original_config
                    )
            
            # Ensure corrected_config is present (can be None)
            if 'corrected_config' not in result:
                result['corrected_config'] = None

            # Ensure corrected_instructions present
            if 'corrected_instructions' not in result:
                result['corrected_instructions'] = None
            
            # Ensure corrections_made is present
            if 'corrections_made' not in result:
                result['corrections_made'] = []
            
            # Ensure model_mismatch_detected is present
            if 'model_mismatch_detected' not in result:
                result['model_mismatch_detected'] = False
            
            # Ensure issues_found is a list
            if not isinstance(result['issues_found'], list):
                result['issues_found'] = [str(result['issues_found'])]
            
            # Ensure corrections_made is a list
            if not isinstance(result['corrections_made'], list):
                result['corrections_made'] = [str(result['corrections_made'])]
            
            # Validate corrected_config if improvement needed
            if result['needs_improvement'] and result['corrected_config'] is None:
                return self._create_fallback_response(
                    "LLM indicated improvement needed but didn't provide corrected_config",
                    original_config
                )
            
            return result
            
        except json.JSONDecodeError as e:
            return self._create_fallback_response(
                f"JSON parse error: {str(e)}",
                original_config
            )
        except Exception as e:
            return self._create_fallback_response(
                f"Unexpected error parsing response: {str(e)}",
                original_config
            )
    
    def _create_fallback_response(self, error_msg: str, original_config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create fallback response when LLM response can't be parsed.
        """
        return {
            'needs_improvement': False,
            'issues_found': [f'Review failed: {error_msg}'],
            'corrected_config': None,
            'corrected_instructions': None,
            'corrections_made': [],
            'explanation': f'Could not complete review due to: {error_msg}',
            'model_mismatch_detected': False
        }
