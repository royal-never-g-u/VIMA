"""
Text Generator for BioLLM Evaluation System

This module provides functionality to generate natural language text inputs
from dataset entries for testing BioLLM's understanding and execution capabilities.
"""

import json
import os
from typing import Dict, Any, List
from pathlib import Path


class TextGenerator:
    """
    Generates natural language text inputs from dataset entries.
    
    The generated text is designed to be comprehensive and contain all necessary
    information for BioLLM to correctly understand and execute the experiment.
    """
    
    def __init__(self, templates_dir: str = "TestStruct/ContributionPrompts"):
        """
        Initialize the TextGenerator.
        
        Args:
            templates_dir: Directory containing text templates for each task type
        """
        self.templates_dir = Path(templates_dir)
        self.templates_dir.mkdir(parents=True, exist_ok=True)
        
        # Load templates for each task type
        self.templates = self._load_templates()
    
    def _load_templates(self) -> Dict[str, str]:
        """
        Load text templates for each task type.
        
        Returns:
            Dictionary mapping task types to their templates
        """
        templates = {}
        task_types = ["FBA", "GeneKnockout", "PhenotypePrediction", 
                     "PathwayAnalysis", "ConstraintBasedAnalysis"]
        
        for task_type in task_types:
            template_file = self.templates_dir / f"{task_type}_template.txt"
            if template_file.exists():
                with open(template_file, 'r', encoding='utf-8') as f:
                    templates[task_type] = f.read()
            else:
                # Template file not found, raise error
                raise FileNotFoundError(f"Template file not found: {template_file}")
        
        return templates
    
    def _create_default_template(self, task_type: str) -> str:
        """
        Create default template for a task type.
        
        Args:
            task_type: The experiment type
            
        Returns:
            Default template string
        """
        # Load template from file if it exists
        template_file = self.templates_dir / f"{task_type}_template.txt"
        if template_file.exists():
            with open(template_file, 'r', encoding='utf-8') as f:
                return f.read()
        else:
            return f"Default template for {task_type}"
    
    def _save_template(self, task_type: str, template: str) -> None:
        """
        Save template to file.
        
        Args:
            task_type: The experiment type
            template: Template content
        """
        template_file = self.templates_dir / f"{task_type}_template.txt"
        with open(template_file, 'w', encoding='utf-8') as f:
            f.write(template)
    
    def generate_text(self, entry: Dict[str, Any]) -> str:
        """
        Generate natural language text from a dataset entry.
        
        Args:
            entry: Dataset entry dictionary
            
        Returns:
            Generated natural language text
        """
        experiment_type = entry['experiment_type']
        
        if experiment_type == "FBA":
            return self._generate_fba_text(entry)
        elif experiment_type == "GeneKnockout":
            return self._generate_gene_knockout_text(entry)
        elif experiment_type == "PhenotypePrediction":
            return self._generate_phenotype_prediction_text(entry)
        elif experiment_type == "PathwayAnalysis":
            return self._generate_pathway_analysis_text(entry)
        elif experiment_type == "ConstraintBasedAnalysis":
            return self._generate_constraint_based_text(entry)
        else:
            raise ValueError(f"Unknown experiment type: {experiment_type}")
    
    def _generate_fba_text(self, entry: Dict[str, Any]) -> str:
        """
        Generate text for FBA experiments using template.
        
        Args:
            entry: Dataset entry for FBA experiment
            
        Returns:
            Generated text for FBA experiment
        """
        # Extract key information
        model = entry['model']
        setup = entry['experimental_setup']
        params = entry['computational_parameters']
        expected = entry['expected_results']
        
        # Build uptake constraints text
        uptake_constraints_text = ""
        if setup['uptake_constraints']:
            for metabolite, constraint in setup['uptake_constraints'].items():
                if 'rate' in constraint:
                    rate = constraint['rate']
                    units = constraint.get('units', '')
                    description = constraint.get('description', '')
                    if units:
                        uptake_constraints_text += f"- {metabolite}: {rate} {units} ({description})\n"
                    else:
                        uptake_constraints_text += f"- {metabolite}: {rate} ({description})\n"
                else:
                    uptake_constraints_text += f"- {metabolite}: {constraint.get('description', '')}\n"
        else:
            uptake_constraints_text = "No specific uptake constraints specified"
        
        # Build parameters text
        parameters_text = ""
        if 'parameters' in params and params['parameters']:
            for param_name, param_info in params['parameters'].items():
                if isinstance(param_info, dict) and 'value' in param_info:
                    # Standard format with value/units/description
                    parameters_text += f"- {param_name}: {param_info['value']} {param_info.get('units', '')} ({param_info.get('description', '')})\n"
                else:
                    # Simple string value
                    parameters_text += f"- {param_name}: {param_info}\n"
        
        # Build constraints text
        constraints_text = ""
        if 'constraints' in params:
            if 'forced_zero_flux' in params['constraints']:
                constraints_text += f"\nForced Zero Flux Reactions: {', '.join(params['constraints']['forced_zero_flux'])}\n"
            for constraint_type, constraint_value in params['constraints'].items():
                if constraint_type != 'forced_zero_flux':
                    constraints_text += f"- {constraint_type}: {constraint_value}\n"
        
        # Use template
        template = self.templates['FBA']
        return template.format(
            model_name=model['name'],
            organism=model['organism'],
            strain=setup.get('strain', ''),
            carbon_source=setup['carbon_source'],
            oxygen_availability=setup['oxygen_availability'],
            medium_type=setup['medium_type'],
            temperature=setup['temperature'],
            uptake_constraints_text=uptake_constraints_text.strip(),
            objective=params['objective'],
            objective_function=params['objective_function'],
            optimization_method=params['optimization_method'],
            parameters_text=parameters_text.strip(),
            constraints_text=constraints_text.strip(),
            result_type=expected['result_type']
        )
    
    def _generate_gene_knockout_text(self, entry: Dict[str, Any]) -> str:
        """
        Generate text for Gene Knockout experiments using template.
        
        Args:
            entry: Dataset entry for Gene Knockout experiment
            
        Returns:
            Generated text for Gene Knockout experiment
        """
        # Extract key information
        model = entry['model']
        setup = entry['experimental_setup']
        params = entry['computational_parameters']
        expected = entry['expected_results']
        
        # Build gene knockouts text
        gene_knockouts_text = ""
        for gene in setup['gene_knockouts']:
            gene_knockouts_text += f"- {gene}\n"
        
        # Build uptake constraints text
        uptake_constraints_text = ""
        if setup['uptake_constraints']:
            for metabolite, constraint in setup['uptake_constraints'].items():
                if 'rate' in constraint:
                    rate = constraint['rate']
                    units = constraint.get('units', '')
                    description = constraint.get('description', '')
                    if units:
                        uptake_constraints_text += f"- {metabolite}: {rate} {units} ({description})\n"
                    else:
                        uptake_constraints_text += f"- {metabolite}: {rate} ({description})\n"
                else:
                    uptake_constraints_text += f"- {metabolite}: {constraint.get('description', '')}\n"
        else:
            uptake_constraints_text = "No specific uptake constraints specified"
        
        # Build parameters text
        parameters_text = ""
        if 'parameters' in params and params['parameters']:
            for param_name, param_info in params['parameters'].items():
                if isinstance(param_info, dict) and 'value' in param_info:
                    # Standard format with value/units/description
                    parameters_text += f"- {param_name}: {param_info['value']} {param_info.get('units', '')} ({param_info.get('description', '')})\n"
                else:
                    # Simple string value
                    parameters_text += f"- {param_name}: {param_info}\n"
        
        # Build constraints text
        constraints_text = ""
        if 'constraints' in params:
            for constraint_type, constraint_value in params['constraints'].items():
                constraints_text += f"- {constraint_type}: {constraint_value}\n"
        
        # Use template
        template = self.templates['GeneKnockout']
        return template.format(
            model_name=model['name'],
            organism=model['organism'],
            strain=setup.get('strain', ''),
            carbon_source=setup['carbon_source'],
            oxygen_availability=setup['oxygen_availability'],
            medium_type=setup['medium_type'],
            temperature=setup['temperature'],
            gene_knockouts_text=gene_knockouts_text.strip(),
            uptake_constraints_text=uptake_constraints_text.strip(),
            objective=params['objective'],
            objective_function=params['objective_function'],
            optimization_method=params['optimization_method'],
            parameters_text=parameters_text.strip(),
            constraints_text=constraints_text.strip(),
            result_type=expected['result_type']
        )
    
    def _generate_phenotype_prediction_text(self, entry: Dict[str, Any]) -> str:
        """
        Generate text for Phenotype Prediction experiments using template.
        
        Args:
            entry: Dataset entry for Phenotype Prediction experiment
            
        Returns:
            Generated text for Phenotype Prediction experiment
        """
        # Extract key information
        model = entry['model']
        setup = entry['experimental_setup']
        params = entry['computational_parameters']
        expected = entry['expected_results']
        
        # Build uptake constraints text
        uptake_constraints_text = ""
        if setup['uptake_constraints']:
            for metabolite, constraint in setup['uptake_constraints'].items():
                if 'rate' in constraint:
                    rate = constraint['rate']
                    units = constraint.get('units', '')
                    description = constraint.get('description', '')
                    if units:
                        uptake_constraints_text += f"- {metabolite}: {rate} {units} ({description})\n"
                    else:
                        uptake_constraints_text += f"- {metabolite}: {rate} ({description})\n"
                else:
                    uptake_constraints_text += f"- {metabolite}: {constraint.get('description', '')}\n"
        else:
            uptake_constraints_text = "No specific uptake constraints specified"
        
        # Build parameters text
        parameters_text = ""
        if 'parameters' in params and params['parameters']:
            for param_name, param_info in params['parameters'].items():
                if isinstance(param_info, dict) and 'value' in param_info:
                    # Standard format with value/units/description
                    parameters_text += f"- {param_name}: {param_info['value']} {param_info.get('units', '')} ({param_info.get('description', '')})\n"
                else:
                    # Simple string value
                    parameters_text += f"- {param_name}: {param_info}\n"
        
        # Build constraints text
        constraints_text = ""
        if 'constraints' in params:
            for constraint_type, constraint_value in params['constraints'].items():
                constraints_text += f"- {constraint_type}: {constraint_value}\n"
        
        # Use template
        template = self.templates['PhenotypePrediction']
        return template.format(
            model_name=model['name'],
            organism=model['organism'],
            strain=setup.get('strain', ''),
            carbon_source=setup['carbon_source'],
            oxygen_availability=setup['oxygen_availability'],
            medium_type=setup['medium_type'],
            temperature=setup['temperature'],
            uptake_constraints_text=uptake_constraints_text.strip(),
            objective=params['objective'],
            objective_function=params['objective_function'],
            optimization_method=params['optimization_method'],
            parameters_text=parameters_text.strip(),
            constraints_text=constraints_text.strip(),
            result_type=expected['result_type']
        )
    
    def _generate_pathway_analysis_text(self, entry: Dict[str, Any]) -> str:
        """
        Generate text for Pathway Analysis experiments using template.
        
        Args:
            entry: Dataset entry for Pathway Analysis experiment
            
        Returns:
            Generated text for Pathway Analysis experiment
        """
        # Extract key information
        model = entry['model']
        setup = entry['experimental_setup']
        params = entry['computational_parameters']
        expected = entry['expected_results']
        
        # Build uptake constraints text
        uptake_constraints_text = ""
        if setup['uptake_constraints']:
            for metabolite, constraint in setup['uptake_constraints'].items():
                if 'rate' in constraint:
                    rate = constraint['rate']
                    units = constraint.get('units', '')
                    description = constraint.get('description', '')
                    if units:
                        uptake_constraints_text += f"- {metabolite}: {rate} {units} ({description})\n"
                    else:
                        uptake_constraints_text += f"- {metabolite}: {rate} ({description})\n"
                else:
                    uptake_constraints_text += f"- {metabolite}: {constraint.get('description', '')}\n"
        else:
            uptake_constraints_text = "No specific uptake constraints specified"
        
        # Build parameters text
        parameters_text = ""
        if 'parameters' in params and params['parameters']:
            for param_name, param_info in params['parameters'].items():
                if isinstance(param_info, dict) and 'value' in param_info:
                    # Standard format with value/units/description
                    parameters_text += f"- {param_name}: {param_info['value']} {param_info.get('units', '')} ({param_info.get('description', '')})\n"
                else:
                    # Simple string value
                    parameters_text += f"- {param_name}: {param_info}\n"
        
        # Build constraints text
        constraints_text = ""
        if 'constraints' in params:
            for constraint_type, constraint_value in params['constraints'].items():
                constraints_text += f"- {constraint_type}: {constraint_value}\n"
        
        # Use template
        template = self.templates['PathwayAnalysis']
        return template.format(
            model_name=model['name'],
            organism=model['organism'],
            strain=setup.get('strain', ''),
            carbon_source=setup['carbon_source'],
            oxygen_availability=setup['oxygen_availability'],
            medium_type=setup['medium_type'],
            temperature=setup['temperature'],
            uptake_constraints_text=uptake_constraints_text.strip(),
            objective=params['objective'],
            objective_function=params['objective_function'],
            optimization_method=params['optimization_method'],
            parameters_text=parameters_text.strip(),
            constraints_text=constraints_text.strip(),
            result_type=expected['result_type']
        )
    
    def _generate_constraint_based_text(self, entry: Dict[str, Any]) -> str:
        """
        Generate text for Constraint-Based Analysis experiments using template.
        
        Args:
            entry: Dataset entry for Constraint-Based Analysis experiment
            
        Returns:
            Generated text for Constraint-Based Analysis experiment
        """
        # Extract key information
        model = entry['model']
        setup = entry['experimental_setup']
        params = entry['computational_parameters']
        expected = entry['expected_results']
        
        # Build uptake constraints text
        uptake_constraints_text = ""
        if setup['uptake_constraints']:
            for metabolite, constraint in setup['uptake_constraints'].items():
                if 'rate' in constraint:
                    rate = constraint['rate']
                    units = constraint.get('units', '')
                    description = constraint.get('description', '')
                    if units:
                        uptake_constraints_text += f"- {metabolite}: {rate} {units} ({description})\n"
                    else:
                        uptake_constraints_text += f"- {metabolite}: {rate} ({description})\n"
                else:
                    uptake_constraints_text += f"- {metabolite}: {constraint.get('description', '')}\n"
        else:
            uptake_constraints_text = "No specific uptake constraints specified"
        
        # Build parameters text
        parameters_text = ""
        if 'parameters' in params and params['parameters']:
            for param_name, param_info in params['parameters'].items():
                if isinstance(param_info, dict) and 'value' in param_info:
                    # Standard format with value/units/description
                    parameters_text += f"- {param_name}: {param_info['value']} {param_info.get('units', '')} ({param_info.get('description', '')})\n"
                else:
                    # Simple string value
                    parameters_text += f"- {param_name}: {param_info}\n"
        
        # Build constraints text
        constraints_text = ""
        if 'constraints' in params:
            for constraint_type, constraint_value in params['constraints'].items():
                constraints_text += f"- {constraint_type}: {constraint_value}\n"
        
        # Use template
        template = self.templates['ConstraintBasedAnalysis']
        return template.format(
            model_name=model['name'],
            organism=model['organism'],
            strain=setup.get('strain', ''),
            carbon_source=setup['carbon_source'],
            oxygen_availability=setup['oxygen_availability'],
            medium_type=setup['medium_type'],
            temperature=setup['temperature'],
            uptake_constraints_text=uptake_constraints_text.strip(),
            objective=params['objective'],
            objective_function=params['objective_function'],
            optimization_method=params['optimization_method'],
            parameters_text=parameters_text.strip(),
            constraints_text=constraints_text.strip(),
            result_type=expected['result_type']
        )


# Future implementation placeholders
class BioLLMExecutor:
    """
    Executes BioLLM workflow with generated text inputs.
    
    This class will handle the complete BioLLM execution flow:
    1. Simple Agent text understanding and coretable filling
    2. Classify Agent experiment type recognition
    3. Experiment Agent execution
    """
    
    def __init__(self, config_path: str = "BioLLM/config.py"):
        """
        Initialize BioLLM executor.
        
        Args:
            config_path: Path to BioLLM configuration file
        """
        self.config_path = config_path
        # TODO: Load BioLLM configuration and initialize agents
    
    def execute_experiment(self, text_input: str) -> Dict[str, Any]:
        """
        Execute complete BioLLM workflow with text input.
        
        Args:
            text_input: Generated natural language text
            
        Returns:
            Dictionary containing execution results and intermediate states
        """
        # TODO: Implement complete BioLLM execution workflow
        pass


class ResultExtractor:
    """
    Extracts structured results from BioLLM output text.
    
    This class handles extraction of different result types:
    - Numerical values (growth rates, flux values)
    - Categorical values (essentiality, can_grow)
    """
    
    def __init__(self):
        """Initialize result extractor."""
        pass
    
    def extract_result(self, output_text: str, result_type: str) -> Any:
        """
        Extract structured result from BioLLM output.
        
        Args:
            output_text: BioLLM generated output text
            result_type: Type of result to extract
            
        Returns:
            Extracted result value
        """
        # TODO: Implement result extraction logic
        pass


class ResultValidator:
    """
    Validates extracted results against expected results.
    
    This class handles different validation strategies:
    - Numerical results: relative error calculation
    - Categorical results: accuracy calculation
    """
    
    def __init__(self):
        """Initialize result validator."""
        pass
    
    def validate_result(self, predicted: Any, expected: Any, result_type: str) -> Dict[str, Any]:
        """
        Validate predicted result against expected result.
        
        Args:
            predicted: Predicted result from BioLLM
            expected: Expected result from dataset
            result_type: Type of result being validated
            
        Returns:
            Validation results dictionary
        """
        # TODO: Implement validation logic
        pass


class EvaluationReporter:
    """
    Generates comprehensive evaluation reports.
    
    This class creates detailed reports including:
    - Overall accuracy metrics
    - Per-task-type performance
    - Execution time statistics
    - Error analysis
    """
    
    def __init__(self, output_dir: str = "TestStruct/results"):
        """
        Initialize evaluation reporter.
        
        Args:
            output_dir: Directory for output reports
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_report(self, evaluation_results: Dict[str, Any]) -> None:
        """
        Generate comprehensive evaluation report.
        
        Args:
            evaluation_results: Results from evaluation process
        """
        # TODO: Implement report generation
        pass
