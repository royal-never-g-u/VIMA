"""
Baseline Validator - Extract results from baseline outputs and validate against expected results

This script processes baseline outputs from different agent types (LLMOnly, ReAct, ReActCode, Biomni)
and generates validation results comparable to the BioLLM system's validation format.

Key challenges:
1. Different baselines have different output formats (txt vs json)
2. Outputs are primarily natural language descriptions
3. Need to extract structured results using pattern matching and NLP heuristics
"""

import json
import re
import os
import sys
from pathlib import Path
from typing import Dict, Any, Optional, List, Tuple
from collections import defaultdict
from datetime import datetime

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / 'TestStruct'))


class BaselineResultExtractor:
    """Extract structured results from baseline output text/json."""
    
    def __init__(self):
        # Patterns for different result types
        self.essentiality_patterns = {
            'essential': [
                r'\bessential\b(?!\s*(-|[^\w])*non)',
                r'is essential',
                r'predicted.*essential',
                r'knockout.*lethal',
                r'deletion.*lethal',
                r'growth\s*(ratio|rate).*<\s*0\.05',
                r'non-?viable',
                r'no growth',
                r'cannot grow',
                r'growth.*impossible',
                r'biomass.*(?:zero|0(?:\.0*)?)\b',
            ],
            'non-essential': [
                r'non-?essential',
                r'not essential',
                r'predicted.*non-?essential',
                r'growth ratio.*(?:>|above).*0\.05',
                r'viable',
                r'can grow',
                r'growth.*possible',
                r'no reduction in.*growth',
                r'remains.*(?:wild.?type|optimal)',
            ]
        }
        
        self.growth_patterns = {
            'can_grow_true': [
                r'can grow',
                r'growth.*possible',
                r'viable',
                r'biomass.*(?:positive|>|greater)',
                r'predicted.*growth',
                r'will grow',
                r'growth.*supported',
            ],
            'can_grow_false': [
                r'cannot grow',
                r'no growth',
                r'non-?viable',
                r'lethal',
                r'growth.*(?:impossible|zero|blocked)',
                r'biomass.*(?:zero|0(?:\.0*)?)\b',
                r'will not grow',
                r'growth.*not.*possible',
            ]
        }
        
        self.effect_direction_patterns = {
            'increase': [
                r'growth.*(?:increase|higher|improve|enhance)',
                r'(?:increase|higher|improve).*growth',
                r'biomass.*(?:increase|higher)',
                r'positive effect',
            ],
            'decrease': [
                r'growth.*(?:decrease|lower|reduce|decline)',
                r'(?:decrease|lower|reduce).*growth',
                r'biomass.*(?:decrease|lower)',
                r'negative effect',
            ],
            'no_change': [
                r'no.*(?:change|effect|difference)',
                r'(?:same|unchanged|similar).*growth',
                r'growth.*(?:same|unchanged|unaffected)',
                r'minimal.*effect',
            ]
        }
        
        self.pathway_patterns = {
            'active': [
                r'pathway.*(?:active|functional|operating)',
                r'(?:active|functional).*pathway',
                r'flux.*(?:positive|>|through)',
                r'pathway.*carrying flux',
            ],
            'inactive': [
                r'pathway.*(?:inactive|blocked|non-?functional)',
                r'(?:inactive|blocked).*pathway',
                r'no flux',
                r'flux.*(?:zero|0(?:\.0*)?)\b',
            ]
        }
    
    def extract_from_text(self, text: str, task_type: str) -> Dict[str, Any]:
        """Extract results from natural language text based on task type."""
        text_lower = text.lower()
        
        result = {
            'success': False,
            'value': {},
            'extraction_method': 'pattern_matching',
            'confidence': 0.0
        }
        
        if task_type == 'GeneKnockout':
            essentiality = self._extract_essentiality(text_lower)
            if essentiality:
                result['success'] = True
                result['value'] = {'essentiality': essentiality}
                result['confidence'] = 0.7
                
        elif task_type == 'PhenotypePrediction':
            can_grow = self._extract_growth_prediction(text_lower)
            if can_grow is not None:
                result['success'] = True
                result['value'] = {'can_grow': can_grow}
                result['confidence'] = 0.7
                
        elif task_type == 'ConstraintBasedAnalysis':
            effect = self._extract_effect_direction(text_lower)
            if effect:
                result['success'] = True
                result['value'] = {'effect_direction': effect}
                result['confidence'] = 0.6
                
        elif task_type == 'PathwayAnalysis':
            active = self._extract_pathway_activity(text_lower)
            if active is not None:
                result['success'] = True
                result['value'] = {'pathway_active': active}
                result['confidence'] = 0.6
                
        elif task_type == 'FBA':
            growth_rate = self._extract_growth_rate(text)
            if growth_rate is not None:
                result['success'] = True
                result['value'] = {'growth_rate': growth_rate}
                result['confidence'] = 0.8
        
        return result
    
    def _extract_essentiality(self, text: str) -> Optional[str]:
        """Extract essentiality prediction from text."""
        # Check non-essential first (more specific pattern)
        for pattern in self.essentiality_patterns['non-essential']:
            if re.search(pattern, text, re.IGNORECASE):
                return 'non-essential'
        
        # Then check essential
        for pattern in self.essentiality_patterns['essential']:
            if re.search(pattern, text, re.IGNORECASE):
                return 'essential'
        
        return None
    
    def _extract_growth_prediction(self, text: str) -> Optional[bool]:
        """Extract growth/no-growth prediction."""
        # Check for no growth first (often more explicit)
        for pattern in self.growth_patterns['can_grow_false']:
            if re.search(pattern, text, re.IGNORECASE):
                return False
        
        for pattern in self.growth_patterns['can_grow_true']:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        
        return None
    
    def _extract_effect_direction(self, text: str) -> Optional[str]:
        """Extract effect direction (increase/decrease/no_change)."""
        scores = {'increase': 0, 'decrease': 0, 'no_change': 0}
        
        for direction, patterns in self.effect_direction_patterns.items():
            for pattern in patterns:
                matches = len(re.findall(pattern, text, re.IGNORECASE))
                scores[direction] += matches
        
        if max(scores.values()) > 0:
            return max(scores, key=scores.get)
        return None
    
    def _extract_pathway_activity(self, text: str) -> Optional[bool]:
        """Extract pathway activity status."""
        for pattern in self.pathway_patterns['inactive']:
            if re.search(pattern, text, re.IGNORECASE):
                return False
        
        for pattern in self.pathway_patterns['active']:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        
        return None
    
    def _extract_growth_rate(self, text: str) -> Optional[float]:
        """Extract numerical growth rate from text."""
        # Look for growth rate patterns with numbers
        patterns = [
            r'growth\s*(?:rate)?[:\s]*(\d+\.?\d*)',
            r'biomass\s*(?:flux)?[:\s]*(\d+\.?\d*)',
            r'objective\s*(?:value)?[:\s]*(\d+\.?\d*)',
            r'(\d+\.?\d*)\s*(?:hr|h)?\s*-?\s*1',  # e.g., "0.87 hr-1"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    value = float(match.group(1))
                    if 0 <= value <= 10:  # Reasonable growth rate range
                        return value
                except ValueError:
                    continue
        
        return None


class BaselineValidator:
    """Validate baseline results against expected results."""
    
    def __init__(self, 
                 baseline_dir: str = 'TestStruct/BaseLine',
                 dataset_path: str = 'DataSet/Summary/Complete_Dataset.json'):
        self.baseline_dir = Path(baseline_dir)
        self.dataset_path = Path(dataset_path)
        self.extractor = BaselineResultExtractor()
        self.dataset = self._load_dataset()
        self.agent_types = ['LLMOnly', 'ReAct', 'ReActCode', 'Biomni']
    
    def _load_dataset(self) -> Dict[str, Any]:
        """Load dataset for expected results."""
        with open(self.dataset_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if isinstance(data, list):
            return {e['entry_id']: e for e in data}
        elif isinstance(data, dict) and 'entries' in data:
            return {e['entry_id']: e for e in data['entries']}
        return data
    
    def _read_output_file(self, output_path: Path) -> str:
        """Read and parse output file (txt or json)."""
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
                    return str(data)
            except json.JSONDecodeError:
                return content
        
        return content
    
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
    
    def _validate_result(self, extracted: Dict[str, Any], expected: Dict[str, Any], 
                         task_type: str) -> Dict[str, Any]:
        """Compare extracted result with expected result."""
        validation = {
            'match': False,
            'expected': expected,
            'actual': extracted.get('value', {}),
            'extraction_success': extracted.get('success', False),
            'confidence': extracted.get('confidence', 0.0),
            'details': {}
        }
        
        if not extracted.get('success'):
            validation['details']['error'] = 'Extraction failed'
            return validation
        
        actual_value = extracted.get('value', {})
        expected_value = expected.get('value', {})
        
        # Handle case where expected_value is a string instead of dict
        if isinstance(expected_value, str):
            expected_value = {'value': expected_value}
        
        if task_type == 'GeneKnockout':
            actual_ess = actual_value.get('essentiality')
            expected_ess = expected_value.get('essentiality')
            validation['match'] = actual_ess == expected_ess
            validation['details'] = {
                'actual_essentiality': actual_ess,
                'expected_essentiality': expected_ess
            }
            
        elif task_type == 'PhenotypePrediction':
            actual_grow = actual_value.get('can_grow')
            expected_grow = expected_value.get('can_grow')
            validation['match'] = actual_grow == expected_grow
            validation['details'] = {
                'actual_can_grow': actual_grow,
                'expected_can_grow': expected_grow
            }
            
        elif task_type == 'ConstraintBasedAnalysis':
            actual_effect = actual_value.get('effect_direction')
            expected_effect = expected_value.get('effect_direction')
            # Handle equivalent terms
            equivalents = {
                'same': 'no_change',
                'no_change': 'same'
            }
            if actual_effect == expected_effect:
                validation['match'] = True
            elif equivalents.get(actual_effect) == expected_effect:
                validation['match'] = True
            validation['details'] = {
                'actual_effect': actual_effect,
                'expected_effect': expected_effect
            }
            
        elif task_type == 'PathwayAnalysis':
            actual_active = actual_value.get('pathway_active')
            expected_active = expected_value.get('pathway_active')
            validation['match'] = actual_active == expected_active
            validation['details'] = {
                'actual_active': actual_active,
                'expected_active': expected_active
            }
            
        elif task_type == 'FBA':
            actual_rate = actual_value.get('growth_rate')
            expected_rate = expected_value.get('growth_rate')
            if actual_rate is not None and expected_rate is not None:
                # Allow 10% tolerance for FBA results
                tolerance = 0.1
                validation['match'] = abs(actual_rate - expected_rate) / max(expected_rate, 0.001) < tolerance
            validation['details'] = {
                'actual_growth_rate': actual_rate,
                'expected_growth_rate': expected_rate
            }
        
        return validation
    
    def validate_single_case(self, agent_type: str, entry_id: str, 
                             run_id: str = 'run_1') -> Dict[str, Any]:
        """Validate a single baseline case."""
        result_dir = self.baseline_dir / agent_type / 'results' / entry_id / run_id
        
        # Find output file
        output_txt = result_dir / '10_output.txt'
        output_json = result_dir / '10_output.json'
        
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
        
        # Read output content
        output_content = self._read_output_file(output_path)
        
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
        
        # Extract results from output
        extracted = self.extractor.extract_from_text(output_content, task_type)
        
        # Validate against expected
        validation = self._validate_result(extracted, expected_results, task_type)
        
        return {
            'entry_id': entry_id,
            'agent_type': agent_type,
            'task_type': task_type,
            'success': True,
            'validation': validation
        }
    
    def validate_all_baselines(self, save_results: bool = True) -> Dict[str, Any]:
        """Validate all baseline results and generate summary statistics."""
        all_results = defaultdict(lambda: defaultdict(list))
        summary = defaultdict(lambda: defaultdict(lambda: {'total': 0, 'match': 0, 'extraction_failed': 0}))
        
        for agent_type in self.agent_types:
            results_dir = self.baseline_dir / agent_type / 'results'
            if not results_dir.exists():
                print(f"Warning: {results_dir} does not exist")
                continue
            
            print(f"\nProcessing {agent_type}...")
            
            for entry_dir in results_dir.iterdir():
                if not entry_dir.is_dir():
                    continue
                
                entry_id = entry_dir.name
                run_dir = entry_dir / 'run_1'
                
                if not run_dir.exists():
                    continue
                
                # Validate
                result = self.validate_single_case(agent_type, entry_id)
                all_results[agent_type][entry_id] = result
                
                # Update summary
                task_type = result.get('task_type', 'Unknown')
                summary[agent_type][task_type]['total'] += 1
                
                if result.get('success') and result.get('validation'):
                    if result['validation'].get('match'):
                        summary[agent_type][task_type]['match'] += 1
                    if not result['validation'].get('extraction_success'):
                        summary[agent_type][task_type]['extraction_failed'] += 1
                
                # Save individual validation result
                if save_results:
                    validation_file = run_dir / '08_validation.json'
                    with open(validation_file, 'w', encoding='utf-8') as f:
                        json.dump(result.get('validation', {}), f, indent=2)
        
        # Calculate match rates
        final_summary = {}
        for agent_type in self.agent_types:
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
        
        return {
            'summary': final_summary,
            'details': dict(all_results),
            'timestamp': datetime.now().isoformat()
        }
    
    def print_summary(self, results: Dict[str, Any]):
        """Print formatted summary of validation results."""
        print("\n" + "=" * 100)
        print("Baseline Validation Summary")
        print("=" * 100)
        
        summary = results.get('summary', {})
        
        # Print by agent type
        for agent_type in self.agent_types:
            if agent_type not in summary:
                continue
            
            agent_summary = summary[agent_type]
            overall = agent_summary['overall']
            
            print(f"\n{agent_type}")
            print("-" * 60)
            print(f"{'Task Type':<25} {'Total':<8} {'Match':<8} {'Rate':<10}")
            print("-" * 60)
            
            for task_type, stats in agent_summary['by_task'].items():
                print(f"{task_type:<25} {stats['total']:<8} {stats['match']:<8} {stats['match_rate']:.2f}%")
            
            print("-" * 60)
            print(f"{'Overall':<25} {overall['total']:<8} {overall['match']:<8} {overall['match_rate']:.2f}%")
        
        # Print comparison table
        print("\n" + "=" * 100)
        print("Agent Comparison (Overall Match Rate)")
        print("=" * 100)
        print(f"{'Agent':<15} {'Total':<8} {'Match':<8} {'Match Rate':<12}")
        print("-" * 50)
        
        for agent_type in self.agent_types:
            if agent_type not in summary:
                continue
            overall = summary[agent_type]['overall']
            print(f"{agent_type:<15} {overall['total']:<8} {overall['match']:<8} {overall['match_rate']:.2f}%")


def main():
    """Main entry point for baseline validation."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Validate baseline results')
    parser.add_argument('--agent', type=str, help='Specific agent type to validate')
    parser.add_argument('--entry-id', type=str, help='Specific entry ID to validate')
    parser.add_argument('--no-save', action='store_true', help='Do not save validation results')
    parser.add_argument('--output', type=str, default='baseline_validation_summary.json',
                        help='Output file for summary')
    
    args = parser.parse_args()
    
    validator = BaselineValidator()
    
    if args.entry_id and args.agent:
        # Validate single case
        result = validator.validate_single_case(args.agent, args.entry_id)
        print(json.dumps(result, indent=2))
    else:
        # Validate all baselines
        results = validator.validate_all_baselines(save_results=not args.no_save)
        validator.print_summary(results)
        
        # Save summary
        output_path = Path('TestStruct/BaseLine') / args.output
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results['summary'], f, indent=2)
        print(f"\nSummary saved to: {output_path}")


if __name__ == '__main__':
    main()

