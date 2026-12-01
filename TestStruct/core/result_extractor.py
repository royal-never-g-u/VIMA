#!/usr/bin/env python3
"""
Result Extractor - Extract results from BioLLM experiment outputs

This module extracts structured results from various BioLLM experiment types:
- FBA: growth_rate, can_grow
- Gene Knockout: essentiality, growth_rate
- Phenotype Prediction: phenotype, confidence
- Pathway Analysis: active_pathways, flux_values
- Constraint-Based Analysis: feasible, optimal_flux
"""

import csv
import re
import json
from pathlib import Path
from typing import Dict, Any, Optional, List


class ResultExtractor:
    """Extract results from BioLLM experiment outputs."""
    
    def __init__(self):
        """Initialize result extractor."""
        self.extraction_methods = {
            "FBA": self._extract_fba_results,
            "GeneKnockout": self._extract_gene_knockout_results,
            "PhenotypePrediction": self._extract_phenotype_prediction_results,
            "PathwayAnalysis": self._extract_pathway_analysis_results,
            "ConstraintBasedAnalysis": self._extract_constraint_based_results,
        }
    
    def extract(self, experiment_type: str, result_dir: Path, **kwargs) -> Dict[str, Any]:
        """
        Extract results based on experiment type.
        
        Args:
            experiment_type: Type of experiment
            result_dir: Directory containing experiment results
            **kwargs: Additional arguments passed to extraction method (e.g., expected_gene_id for GeneKnockout)
            
        Returns:
            Dict containing extracted results
        """
        extraction_method = self.extraction_methods.get(experiment_type)
        if not extraction_method:
            return {
                "success": False,
                "error": f"Unsupported experiment type: {experiment_type}"
            }
        
        try:
            return extraction_method(result_dir, **kwargs)
        except Exception as e:
            return {
                "success": False,
                "error": f"Extraction failed: {str(e)}"
            }
    
    def _extract_fba_results(self, result_dir: Path) -> Dict[str, Any]:
        """Extract FBA results (growth_rate, can_grow)."""
        # Ensure result_dir is a Path object
        result_dir = Path(result_dir) if isinstance(result_dir, str) else result_dir
        
        print(f"\n🔍 Extracting FBA results from: {result_dir}")
        
        result = {
            "success": False,
            "result_type": "growth_rate",
            "value": {},
            "extraction_method": None
        }
        
        # Method 1: Extract from flux_distribution.csv
        flux_file = result_dir / "07_experiment_outputs" / "flux_distribution.csv"
        print(f"   Checking flux file: {flux_file}")
        print(f"   File exists: {flux_file.exists()}")
        
        if flux_file.exists():
            growth_rate = self._extract_growth_rate_from_csv(flux_file)
            if growth_rate is not None:
                result["value"] = {
                    "growth_rate": growth_rate,
                    "can_grow": growth_rate > 0.01,
                    "units": "1/h"
                }
                result["success"] = True
                result["extraction_method"] = "flux_distribution.csv"
                print(f"✅ Successfully extracted: growth_rate={growth_rate:.6f}, can_grow={growth_rate > 0.01}")
                return result
            else:
                print(f"⚠️  Flux file exists but could not extract growth rate")
        
        # Method 2: Extract from experiment_result report
        exp_result_file = result_dir / "05_experiment_result.json"
        print(f"   Checking experiment result file: {exp_result_file}")
        print(f"   File exists: {exp_result_file.exists()}")
        
        if exp_result_file.exists():
            with open(exp_result_file, 'r', encoding='utf-8') as f:
                exp_data = json.load(f)
            
            # Try comprehensive_report first
            report = exp_data.get("analysis_results", {}).get("comprehensive_report", "")
            if report:
                print(f"   Report length: {len(report)} characters")
                growth_rate = self._extract_growth_rate_from_text(report)
                if growth_rate is not None:
                    result["value"] = {
                        "growth_rate": growth_rate,
                        "can_grow": growth_rate > 0.01,
                        "units": "1/h"
                    }
                    result["success"] = True
                    result["extraction_method"] = "comprehensive_report"
                    print(f"✅ Extracted from report: growth_rate={growth_rate:.6f}")
                    return result
            else:
                print(f"⚠️  No comprehensive_report found in experiment_result.json")
            
            # Method 2b: Try to extract from execution_result.json if available
            exec_result_file = result_dir / "execution_result.json"
            if exec_result_file.exists():
                with open(exec_result_file, 'r', encoding='utf-8') as f:
                    exec_data = json.load(f)
                
                # Check stages.experiment.outputs.experiment_result
                exp_stage = exec_data.get("stages", {}).get("experiment", {})
                exp_outputs = exp_stage.get("outputs", {})
                exp_result_data = exp_outputs.get("experiment_result", {})
                report = exp_result_data.get("analysis_results", {}).get("comprehensive_report", "")
                
                if report:
                    print(f"   Found report in execution_result.json, length: {len(report)} characters")
                    growth_rate = self._extract_growth_rate_from_text(report)
                    if growth_rate is not None:
                        result["value"] = {
                            "growth_rate": growth_rate,
                            "can_grow": growth_rate > 0.01,
                            "units": "1/h"
                        }
                        result["success"] = True
                        result["extraction_method"] = "execution_result_comprehensive_report"
                        print(f"✅ Extracted from execution_result: growth_rate={growth_rate:.6f}")
                        return result
        
        print(f"❌ Could not extract FBA results from any source")
        return result
    
    def _extract_gene_knockout_results(self, result_dir: Path,
                                       expected_gene_id: Optional[str] = None,
                                       gene_knockout_list: Optional[List[str]] = None) -> Dict[str, Any]:
        """Extract Gene Knockout results (essentiality, growth_rate).
        
        Args:
            result_dir: Path to the result directory
            expected_gene_id: Optional expected gene ID from dataset (used as fallback)
            gene_knockout_list: Optional list of gene IDs from test entry (single-gene mode)
        """
        # Ensure result_dir is a Path object
        result_dir = Path(result_dir) if isinstance(result_dir, str) else result_dir
        
        result = {
            "success": False,
            "result_type": "essentiality",
            "value": {},
            "extraction_method": None
        }
        
        # Extract target gene ID with improved logic
        target_gene_id = None
        entry_id = result_dir.parent.name  # Get entry_id from directory name
        
        # Method 0 (Highest Priority): Use expected_gene_id if provided (from dataset)
        if expected_gene_id:
            target_gene_id = expected_gene_id
        elif gene_knockout_list and len(gene_knockout_list) == 1:
            target_gene_id = gene_knockout_list[0]
        
        # Method 1 (Priority): Try to extract from parse_result config first
        parse_file = result_dir / "04_parse_result.json"
        if parse_file.exists():
            try:
                with open(parse_file, 'r', encoding='utf-8') as f:
                    parse_data = json.load(f)
                    # Check config for gene specification
                    config = parse_data.get('corrected_config', parse_data.get('config', {}))
                    # Priority: GENE_KNOCKOUT_LIST > TEST_GENES > GENE_ID
                    if 'GENE_KNOCKOUT_LIST' in config:
                        gene_list = config['GENE_KNOCKOUT_LIST']
                        if isinstance(gene_list, list) and len(gene_list) > 0:
                            target_gene_id = gene_list[0]
                        elif isinstance(gene_list, str):
                            target_gene_id = gene_list
                    elif 'TEST_GENES' in config and isinstance(config['TEST_GENES'], list) and len(config['TEST_GENES']) > 0:
                        target_gene_id = config['TEST_GENES'][0]
                    elif 'GENE_ID' in config:
                        target_gene_id = config['GENE_ID']
            except Exception:
                pass
        
        # Method 2: Extract from entry_id pattern (e.g., MODEL_GK_GENEID)
        # Only use this if config extraction failed
        if not target_gene_id:
            if '_GK_' in entry_id:
                potential_id = entry_id.split('_GK_')[-1]
                # Check if it looks like a gene ID (not just a number)
                # Gene IDs typically start with letters (e.g., 'b0720', 'YAL001C')
                if potential_id and (potential_id[0].isalpha() or len(potential_id) > 3):
                    target_gene_id = potential_id
            elif '_GK' in entry_id:
                # Handle pattern like MODEL_GKGENEID
                parts = entry_id.split('_GK')
                if len(parts) > 1:
                    potential_id = parts[-1]
                    if potential_id and (potential_id[0].isalpha() or len(potential_id) > 3):
                        target_gene_id = potential_id
        
        # Method 3: Try to extract from comprehensive_report in experiment_result.json
        if not target_gene_id:
            exp_result_file = result_dir / "05_experiment_result.json"
            if exp_result_file.exists():
                try:
                    with open(exp_result_file, 'r', encoding='utf-8') as f:
                        exp_data = json.load(f)
                    
                    report = exp_data.get("analysis_results", {}).get("comprehensive_report", "")
                    if report:
                        # Try multiple patterns to extract gene ID from report
                        patterns = [
                            r'single-gene[:\s]+([a-zA-Z0-9_]+)',  # "single-gene: b0116"
                            r'Gene tested[:\s]+\*\*([a-zA-Z0-9_]+)\*\*',  # "Gene tested: **b0116**"
                            r'gene[:\s]+\*\*([a-zA-Z0-9_]+)\*\*',  # "gene **b0432**"
                            r'evaluate the essentiality of \*\*gene ([a-zA-Z0-9_]+)\*\*',  # "evaluate the essentiality of **gene b0432**"
                            r'knockout analysis.*?gene[:\s]+([a-zA-Z0-9_]+)',  # "knockout analysis ... gene b0116"
                        ]
                        
                        for pattern in patterns:
                            match = re.search(pattern, report, re.IGNORECASE)
                            if match:
                                potential_id = match.group(1)
                                # Validate: should look like a gene ID (not common words)
                                if potential_id and potential_id.lower() not in ['deletion', 'analysis', 'tested', 'report']:
                                    target_gene_id = potential_id
                                    break
                except Exception:
                    pass
        
        # Method 4: Try to infer from CSV file (before parsing)
        # If entry_id suffix is a number, try to find matching gene in CSV
        if not target_gene_id:
            outputs_dir = result_dir / "07_experiment_outputs"
            if outputs_dir.exists():
                # Look for gene_knockout_results.csv
                csv_files = list(outputs_dir.glob("gene_knockout_results.csv"))
                if not csv_files:
                    csv_files = list(outputs_dir.glob("*knockout*.csv"))
                
                for csv_file in csv_files:
                    try:
                        with open(csv_file, 'r', encoding='utf-8') as f:
                            reader = csv.DictReader(f)
                            rows = list(reader)
                        
                        if not rows:
                            continue
                        
                        # If only one gene, use it
                        if len(rows) == 1:
                            gene_col = None
                            for col in reader.fieldnames:
                                if col.lower() in ['gene_id', 'gene']:
                                    gene_col = col
                                    break
                            
                            if gene_col:
                                target_gene_id = rows[0].get(gene_col)
                                if target_gene_id:
                                    break
                        
                        # If multiple genes and entry_id has numeric suffix, try to match
                        elif '_GK_' in entry_id:
                            suffix = entry_id.split('_GK_')[-1]
                            if suffix.isdigit():
                                # Find gene IDs containing this number (e.g., "045" -> "b0452")
                                gene_col = None
                                for col in reader.fieldnames:
                                    if col.lower() in ['gene_id', 'gene']:
                                        gene_col = col
                                        break
                                
                                if gene_col:
                                    matching = [r for r in rows if suffix in str(r.get(gene_col, ''))]
                                    if matching:
                                        target_gene_id = matching[0].get(gene_col)
                                        break
                    except Exception:
                        continue
        
        # Try to find gene deletion results
        outputs_dir = result_dir / "07_experiment_outputs"
        if outputs_dir.exists():
            # Look for files with deletion/knockout/essentiality keywords
            # Priority: gene_deletion_results.csv > gene_knockout_results.csv > other files
            priority_files = []
            other_files = []
            
            for file in outputs_dir.glob("*.csv"):
                if any(keyword in file.name.lower() for keyword in ["deletion", "knockout", "essential"]):
                    if "gene_deletion" in file.name.lower() or "gene_knockout" in file.name.lower():
                        priority_files.append(file)
                    else:
                        other_files.append(file)
            
            # Try priority files first
            for file in priority_files + other_files:
                essentiality_data = self._parse_essentiality_csv(file, target_gene_id=target_gene_id)
                if essentiality_data:
                    result["value"] = essentiality_data
                    result["success"] = True
                    result["extraction_method"] = file.name
                    if target_gene_id:
                        result["target_gene_id"] = target_gene_id
                    return result
        
        # Fallback: extract from report
        exp_result_file = result_dir / "05_experiment_result.json"
        if exp_result_file.exists():
            with open(exp_result_file, 'r', encoding='utf-8') as f:
                exp_data = json.load(f)
            
            report = exp_data.get("analysis_results", {}).get("comprehensive_report", "")
            essentiality_data = self._extract_essentiality_from_text(report)
            if essentiality_data:
                result["value"] = essentiality_data
                result["success"] = True
                result["extraction_method"] = "comprehensive_report"
        
        return result
    
    def _extract_phenotype_prediction_results(self, result_dir: Path) -> Dict[str, Any]:
        """Extract Phenotype Prediction results."""
        # Ensure result_dir is a Path object
        result_dir = Path(result_dir) if isinstance(result_dir, str) else result_dir
        
        result = {
            "success": False,
            "result_type": "phenotype",
            "value": {},
            "extraction_method": None
        }
        
        outputs_dir = result_dir / "07_experiment_outputs"
        
        # PRIORITY 1: If there's gene knockout, use gene_knockout_results.csv
        # This contains the actual KO results, not WT
        gene_ko_file = outputs_dir / "gene_knockout_results.csv" if outputs_dir.exists() else None
        if gene_ko_file and gene_ko_file.exists():
            ko_data = self._parse_gene_knockout_csv_for_phenotype(gene_ko_file)
            if ko_data:
                result["value"] = ko_data
                result["success"] = True
                result["extraction_method"] = "gene_knockout_results.csv (KO phenotype)"
                print(f"   ✅ Extracted from gene KO results: can_grow={ko_data.get('can_grow')}")
                return result
        
        # PRIORITY 2: phenotype_prediction_results.csv (for non-KO tests)
        if outputs_dir and outputs_dir.exists():
            for file in outputs_dir.glob("*.csv"):
                if "phenotype" in file.name.lower():
                    phenotype_data = self._parse_phenotype_csv(file)
                    if phenotype_data:
                        result["value"] = phenotype_data
                        result["success"] = True
                        result["extraction_method"] = file.name
                        return result
        
        # PRIORITY 3: Extract from report (fallback)
        exp_result_file = result_dir / "05_experiment_result.json"
        if exp_result_file.exists():
            with open(exp_result_file, 'r', encoding='utf-8') as f:
                exp_data = json.load(f)
            
            report = exp_data.get("analysis_results", {}).get("comprehensive_report", "")
            phenotype_data = self._extract_phenotype_from_text(report)
            if phenotype_data:
                result["value"] = phenotype_data
                result["success"] = True
                result["extraction_method"] = "comprehensive_report"
        
        return result
    
    def _extract_pathway_analysis_results(self, result_dir: Path) -> Dict[str, Any]:
        """Extract Pathway Analysis results."""
        # Ensure result_dir is a Path object
        result_dir = Path(result_dir) if isinstance(result_dir, str) else result_dir
        
        result = {
            "success": False,
            "result_type": "pathway_activity",
            "value": {},
            "extraction_method": None
        }
        
        # Look for pathway analysis files
        outputs_dir = result_dir / "07_experiment_outputs"
        if outputs_dir.exists():
            for file in outputs_dir.glob("*.csv"):
                if "pathway" in file.name.lower():
                    pathway_data = self._parse_pathway_csv(file)
                    if pathway_data:
                        result["value"] = pathway_data
                        result["success"] = True
                        result["extraction_method"] = file.name
                        return result
        
        # Extract from report
        exp_result_file = result_dir / "05_experiment_result.json"
        if exp_result_file.exists():
            with open(exp_result_file, 'r', encoding='utf-8') as f:
                exp_data = json.load(f)
            
            report = exp_data.get("analysis_results", {}).get("comprehensive_report", "")
            pathway_data = self._extract_pathway_from_text(report)
            if pathway_data:
                result["value"] = pathway_data
                result["success"] = True
                result["extraction_method"] = "comprehensive_report"
        
        return result
    
    def _extract_constraint_based_results(self, result_dir: Path) -> Dict[str, Any]:
        """
        Extract Constraint-Based Analysis results.
        PRIMARY OUTPUT: effect_direction and parameter_varied
        """
        # Ensure result_dir is a Path object
        result_dir = Path(result_dir) if isinstance(result_dir, str) else result_dir
        
        print(f"\n🔍 Extracting Constraint-Based Analysis results from: {result_dir}")
        
        result = {
            "success": False,
            "result_type": "constraint_effect",
            "value": {},
            "extraction_method": None
        }
        
        # Method 1: Extract from constraint_effect_results.csv (PRIMARY METHOD)
        constraint_csv = result_dir / "07_experiment_outputs" / "constraint_effect_results.csv"
        print(f"   Checking constraint effect CSV: {constraint_csv}")
        print(f"   File exists: {constraint_csv.exists()}")
        
        if constraint_csv.exists():
            constraint_data = self._parse_constraint_effect_csv(constraint_csv)
            if constraint_data:
                result["value"] = constraint_data
                result["success"] = True
                result["extraction_method"] = "constraint_effect_results.csv"
                print(f"   ✅ Extracted constraint effect: {constraint_data.get('effect_direction')}")
                return result
        
        # Method 2: Fallback - extract growth rates and infer direction
        flux_file = result_dir / "07_experiment_outputs" / "flux_distribution.csv"
        if flux_file.exists():
            growth_rate = self._extract_growth_rate_from_csv(flux_file)
            if growth_rate is not None:
                result["value"] = {
                    "growth_rate": growth_rate,
                    "feasible": growth_rate > 0,
                    "units": "1/h",
                    "note": "Fallback extraction - effect_direction not available"
                }
                result["success"] = True
                result["extraction_method"] = "flux_distribution.csv (fallback)"
                print(f"   ⚠️  Using fallback method - growth rate only")
                return result
        
        print(f"   ❌ Could not extract constraint effect results")
        return result
    
    def _parse_constraint_effect_csv(self, csv_file: Path) -> Optional[Dict[str, Any]]:
        """
        Parse constraint_effect_results.csv.
        Expected columns: model_name, constraint_parameter, parameter_varied, 
                         baseline_value, test_value, baseline_growth_rate,
                         test_growth_rate, growth_change, growth_change_percent,
                         effect_direction, baseline_status, test_status
        """
        try:
            with open(csv_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                if len(lines) <= 1:
                    return None
                
                # Parse header
                header = lines[0].strip().split(',')
                
                # Find column indices
                effect_direction_idx = None
                parameter_varied_idx = None
                baseline_growth_idx = None
                test_growth_idx = None
                growth_change_idx = None
                growth_change_percent_idx = None
                baseline_value_idx = None
                test_value_idx = None
                
                for i, col in enumerate(header):
                    col_lower = col.lower().strip()
                    if 'effect_direction' in col_lower:
                        effect_direction_idx = i
                    elif 'parameter_varied' in col_lower or 'constraint_parameter' in col_lower:
                        if parameter_varied_idx is None:  # Use first match
                            parameter_varied_idx = i
                    elif 'baseline_growth' in col_lower:
                        baseline_growth_idx = i
                    elif 'test_growth' in col_lower:
                        test_growth_idx = i
                    elif 'growth_change_percent' in col_lower:
                        growth_change_percent_idx = i
                    elif 'growth_change' in col_lower and 'percent' not in col_lower:
                        growth_change_idx = i
                    elif 'baseline_value' in col_lower:
                        baseline_value_idx = i
                    elif 'test_value' in col_lower:
                        test_value_idx = i
                
                # Parse data (expecting single row for constraint effect)
                if len(lines) > 1:
                    data_line = lines[1].strip().split(',')
                    
                    constraint_data = {}
                    
                    # Extract effect_direction (PRIMARY OUTPUT)
                    if effect_direction_idx is not None and effect_direction_idx < len(data_line):
                        constraint_data['effect_direction'] = data_line[effect_direction_idx].strip()
                    
                    # Extract parameter_varied
                    if parameter_varied_idx is not None and parameter_varied_idx < len(data_line):
                        constraint_data['parameter_varied'] = data_line[parameter_varied_idx].strip()
                    
                    # Extract growth rates
                    if baseline_growth_idx is not None and baseline_growth_idx < len(data_line):
                        try:
                            constraint_data['baseline_growth_rate'] = float(data_line[baseline_growth_idx].strip())
                        except ValueError:
                            pass
                    
                    if test_growth_idx is not None and test_growth_idx < len(data_line):
                        try:
                            constraint_data['test_growth_rate'] = float(data_line[test_growth_idx].strip())
                        except ValueError:
                            pass
                    
                    # Extract growth change
                    if growth_change_idx is not None and growth_change_idx < len(data_line):
                        try:
                            constraint_data['growth_change'] = float(data_line[growth_change_idx].strip())
                        except ValueError:
                            pass
                    
                    if growth_change_percent_idx is not None and growth_change_percent_idx < len(data_line):
                        try:
                            constraint_data['growth_change_percent'] = float(data_line[growth_change_percent_idx].strip())
                        except ValueError:
                            pass
                    
                    # Extract constraint values
                    if baseline_value_idx is not None and baseline_value_idx < len(data_line):
                        try:
                            constraint_data['baseline_value'] = float(data_line[baseline_value_idx].strip())
                        except ValueError:
                            pass
                    
                    if test_value_idx is not None and test_value_idx < len(data_line):
                        try:
                            constraint_data['test_value'] = float(data_line[test_value_idx].strip())
                        except ValueError:
                            pass
                    
                    # Add verification_output (matching dataset format)
                    if 'effect_direction' in constraint_data:
                        constraint_data['verification_output'] = constraint_data['effect_direction']
                    
                    if constraint_data:
                        return constraint_data
        except Exception as e:
            print(f"Error parsing constraint effect CSV: {e}")
            import traceback
            traceback.print_exc()
        
        return None
    
    # Helper methods for parsing different file formats
    
    def _extract_growth_rate_from_csv(self, csv_file: Path) -> Optional[float]:
        """Extract growth rate from flux distribution CSV."""
        try:
            with open(csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                if not reader.fieldnames:
                    # Fallback to line-by-line parsing
                    f.seek(0)
                    lines = f.readlines()
                    return self._extract_growth_rate_from_csv_lines(lines)
                
                # Use DictReader for structured parsing
                biomass_patterns = ['BIOMASS', 'biomass', 'Biomass']
                
                # Try to find flux column (could be Flux_Value, Flux, flux, etc.)
                flux_col = None
                for col in reader.fieldnames:
                    if 'flux' in col.lower() and 'value' in col.lower():
                        flux_col = col
                        break
                    elif col.lower() == 'flux':
                        flux_col = col
                        break
                
                if not flux_col and len(reader.fieldnames) >= 3:
                    # Assume third column is flux (common format: Reaction_ID, Reaction_Name, Flux_Value)
                    flux_col = reader.fieldnames[2]
                
                # Find reaction ID column
                rxn_id_col = None
                for col in reader.fieldnames:
                    if 'reaction' in col.lower() and 'id' in col.lower():
                        rxn_id_col = col
                        break
                    elif col.lower() in ['reaction_id', 'reaction', 'id']:
                        rxn_id_col = col
                        break
                
                if not rxn_id_col and len(reader.fieldnames) >= 1:
                    rxn_id_col = reader.fieldnames[0]
                
                # Check if all fluxes are zero (infeasible solution = no growth)
                all_fluxes_zero = True
                biomass_flux = None
                
                # Search for biomass reaction and check flux values
                for row in reader:
                    if not rxn_id_col or not flux_col:
                        continue
                    
                    try:
                        flux_value = float(row[flux_col])
                        if abs(flux_value) > 1e-6:
                            all_fluxes_zero = False
                    except (ValueError, KeyError):
                        continue
                    
                    rxn_id = row.get(rxn_id_col, '')
                    if any(pattern in rxn_id for pattern in biomass_patterns):
                        try:
                            flux_value = float(row[flux_col])
                            biomass_flux = abs(flux_value)
                            if abs(flux_value) > 1e-6:
                                print(f"   Found biomass reaction: {rxn_id}, flux: {flux_value}")
                                return abs(flux_value)
                        except (ValueError, KeyError):
                            continue
                
                # If all fluxes are zero, this indicates infeasible solution = no growth
                if all_fluxes_zero:
                    print(f"   All fluxes are zero (infeasible solution) -> growth_rate = 0.0")
                    return 0.0
                
                # If biomass flux was found but is zero, return 0.0
                if biomass_flux is not None and biomass_flux < 1e-6:
                    print(f"   Biomass reaction found with zero flux -> growth_rate = 0.0")
                    return 0.0
                
                # If DictReader didn't work, fallback to line parsing
                f.seek(0)
                lines = f.readlines()
                return self._extract_growth_rate_from_csv_lines(lines)
                            
        except Exception as e:
            print(f"❌ Error reading CSV: {e}")
            import traceback
            traceback.print_exc()
        
        print(f"⚠️  No biomass reaction flux found in CSV")
        return None
    
    def _extract_growth_rate_from_csv_lines(self, lines: List[str]) -> Optional[float]:
        """Fallback method: Extract growth rate from CSV lines."""
        biomass_patterns = ['BIOMASS', 'biomass', 'Biomass']
        
        # Check if all fluxes are zero (infeasible solution = no growth)
        all_fluxes_zero = True
        biomass_flux = None
        
        # Try to find biomass reaction with 'core' first (more specific)
        for line in lines:
            if not line.strip() or line.strip().startswith('Reaction'):
                continue
            
            parts = line.strip().split(',')
            if len(parts) >= 3:
                try:
                    flux_value = float(parts[2])
                    if abs(flux_value) > 1e-6:
                        all_fluxes_zero = False
                except (ValueError, IndexError):
                    continue
            
            contains_biomass = any(pattern in line for pattern in biomass_patterns)
            if contains_biomass and 'core' in line.lower():
                if len(parts) >= 3:
                    try:
                        flux_value = float(parts[2])
                        biomass_flux = abs(flux_value)
                        if abs(flux_value) > 1e-6:
                            return abs(flux_value)
                    except (ValueError, IndexError):
                        continue
        
        # Fallback: Look for any BIOMASS reaction
        for line in lines:
            if not line.strip() or line.strip().startswith('Reaction'):
                continue
            
            if any(pattern in line for pattern in biomass_patterns):
                parts = line.strip().split(',')
                if len(parts) >= 3:
                    try:
                        flux_value = float(parts[2])
                        biomass_flux = abs(flux_value)
                        if abs(flux_value) > 1e-6:
                            print(f"   Using biomass reaction: {parts[0]}")
                            return abs(flux_value)
                    except (ValueError, IndexError):
                        continue
        
        # If all fluxes are zero, this indicates infeasible solution = no growth
        if all_fluxes_zero:
            print(f"   All fluxes are zero (infeasible solution) -> growth_rate = 0.0")
            return 0.0
        
        # If biomass flux was found but is zero, return 0.0
        if biomass_flux is not None and biomass_flux < 1e-6:
            print(f"   Biomass reaction found with zero flux -> growth_rate = 0.0")
            return 0.0
        
        return None
    
    def _extract_growth_rate_from_text(self, text: str) -> Optional[float]:
        """Extract growth rate from text report."""
        patterns = [
            r'growth[_ ]rate[:\s=]+([0-9.]+)',  # Match "growth rate: 0.400305" or "growth rate = 0.000000"
            r'Growth[_ ]rate[:\s=]+([0-9.]+)',
            r'growth rate[:\s=]+([0-9.]+)\s*h⁻¹',  # Match "growth rate: 0.400305 h⁻¹"
            r'growth rate[:\s=]+([0-9.]+)\s*1/h',  # Match "growth rate: 0.400305 1/h"
            r'optimal growth rate[:\s=]+([0-9.]+)',  # Match "optimal growth rate: 0.400305"
            r'objective[_ ]value[:\s=]+([0-9.]+)',
            r'objective value[:\s=]+\([^)]*\)[:\s=]+([0-9.]+)',  # Match "objective value (Growth Rate): 0.400305"
            r'biomass[:\s=]+([0-9.]+)',
            r'maximum growth rate[:\s=]+([0-9.]+)',  # Match "maximum growth rate = 0.400305"
            r'growth rate\s*=\s*([0-9.]+)',  # Match "growth rate = 0.000000"
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                try:
                    value = float(match.group(1))
                    # Validate: growth rate should be reasonable (0 to 10 h^-1)
                    # Accept 0.0 as valid (negative control cases)
                    if 0 <= value <= 10:
                        return value
                except ValueError:
                    continue
        return None
    
    def _parse_essentiality_csv(self, csv_file: Path, target_gene_id: str = None) -> Optional[Dict[str, Any]]:
        """
        Parse gene essentiality CSV file.
        
        Args:
            csv_file: Path to CSV file
            target_gene_id: Optional target gene ID to extract specific gene info
        
        Returns:
            Dict with essentiality data, including specific gene info if target_gene_id provided
        """
        try:
            essentiality_data = {
                "essential_genes": [],
                "non_essential_genes": [],
                "total_tested": 0,
                "knockout_mode": "single_gene",
                "gene_results": [],
            }

            with open(csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                if not reader.fieldnames:
                    return None

                # Normalized column names for lookup with enhanced matching
                field_map = {name.lower(): name for name in reader.fieldnames}
                gene_col = field_map.get('gene_id') or field_map.get('gene')
                
                # Enhanced KO growth rate column matching
                ko_growth_col = (
                    field_map.get('ko_growth_rate')
                    or field_map.get('growth_rate_mutant')
                    or field_map.get('mutant_growth_rate')
                    or field_map.get('knockout_growth_rate')
                    or field_map.get('ko_growth')
                    or field_map.get('growth_ko')
                    or next((name for name in field_map.values() 
                            if 'ko' in name.lower() and 'growth' in name.lower()), None)
                )
                
                # Enhanced WT growth rate column matching
                wt_growth_col = (
                    field_map.get('wt_growth_rate')
                    or field_map.get('growth_rate_wt')
                    or field_map.get('wildtype_growth_rate')
                    or field_map.get('baseline_growth_rate')
                    or field_map.get('wt_growth')
                    or field_map.get('growth_wt')
                    or next((name for name in field_map.values() 
                            if 'wt' in name.lower() and 'growth' in name.lower()), None)
                    or next((name for name in field_map.values() 
                            if 'wildtype' in name.lower() or 'baseline' in name.lower()), None)
                )
                
                essentiality_col = field_map.get('essentiality')
                
                # Also look for growth_ratio which can be used for relative threshold
                growth_ratio_col = (
                    field_map.get('growth_ratio')
                    or field_map.get('growth_reduction')
                )

                # First pass: collect WT growth rate if available (for relative threshold)
                # Also check if we can infer target_gene_id from CSV (if only one gene)
                wt_growth_rate = None
                rows_list = list(reader)  # Convert to list to allow multiple passes
                
                # If target_gene_id is None and CSV has only one gene, use that gene
                if not target_gene_id and gene_col and len(rows_list) == 1:
                    single_gene = rows_list[0].get(gene_col) or rows_list[0].get('gene_id')
                    if single_gene:
                        target_gene_id = single_gene
                
                for row in rows_list:
                    if wt_growth_col and row.get(wt_growth_col) not in (None, ''):
                        try:
                            wt_growth_rate = float(row[wt_growth_col])
                            break  # Use first valid WT growth rate
                        except ValueError:
                            continue
                
                # Second pass: process all rows with adaptive threshold
                target_gene_info = None
                gene_results: List[Dict[str, Any]] = []

                def _append_gene_result(gene_id: str, essentiality: str, ko_gr, wt_gr, ratio,
                                        threshold=None, threshold_type=None, source=None):
                    entry = {
                        "gene_id": gene_id,
                        "essentiality": essentiality,
                    }
                    if ko_gr is not None:
                        entry["ko_growth_rate"] = ko_gr
                    if wt_gr is not None:
                        entry["wt_growth_rate"] = wt_gr
                    if ratio is not None:
                        entry["growth_ratio"] = ratio
                    if threshold is not None:
                        entry["essentiality_threshold_used"] = threshold
                    if threshold_type:
                        entry["threshold_type"] = threshold_type
                    if source:
                        entry["source"] = source
                    gene_results.append(entry)
                
                for row in rows_list:
                    gene = (row.get(gene_col) if gene_col else None) or row.get('gene_id')
                    if not gene:
                        continue

                    growth_value = None
                    # Prefer KO growth rate
                    if ko_growth_col and row.get(ko_growth_col) not in (None, ''):
                        try:
                            growth_value = float(row[ko_growth_col])
                        except ValueError:
                            growth_value = None

                    # Fallback: try to get WT growth rate from this row if not found globally
                    row_wt_growth = None
                    if wt_growth_col and row.get(wt_growth_col) not in (None, ''):
                        try:
                            row_wt_growth = float(row[wt_growth_col])
                            if wt_growth_rate is None:
                                wt_growth_rate = row_wt_growth
                        except ValueError:
                            pass

                    # Get essentiality from column if available (PRIORITY: use this if available)
                    row_essentiality = None
                    if essentiality_col and row.get(essentiality_col) not in (None, ''):
                        row_essentiality = (row.get(essentiality_col) or '').strip().lower()

                    # PRIORITY 1: Use essentiality column if available and valid
                    if row_essentiality and row_essentiality in ['essential', 'lethal', 'non-essential', 'non essential']:
                        # Normalize essentiality value
                        if row_essentiality in ['essential', 'lethal']:
                            is_essential_from_col = True
                            normalized_essentiality = "essential"
                        else:
                            is_essential_from_col = False
                            normalized_essentiality = "non-essential"
                        
                        # Add to appropriate list
                        if is_essential_from_col:
                            essentiality_data["essential_genes"].append(gene)
                        else:
                            essentiality_data["non_essential_genes"].append(gene)
                        essentiality_data["total_tested"] += 1
                        ratio = None
                        if growth_value is not None and (row_wt_growth or wt_growth_rate):
                            denom = row_wt_growth or wt_growth_rate
                            if denom and denom > 0:
                                ratio = growth_value / denom
                        _append_gene_result(
                            gene, normalized_essentiality, growth_value,
                            row_wt_growth or wt_growth_rate, ratio,
                            source="essentiality_column",
                        )
                        
                        # Store target gene info if this is the target
                        if target_gene_id and gene == target_gene_id:
                            target_gene_info = {
                                "gene_id": gene,
                                "essentiality": normalized_essentiality,
                                "ko_growth_rate": growth_value,
                                "wt_growth_rate": row_wt_growth or wt_growth_rate,
                                "growth_ratio": ratio,
                                "source": "essentiality_column"
                            }
                        continue
                    
                    # PRIORITY 2: If no essentiality column or invalid value, use threshold-based calculation
                    # But only if we have growth_value
                    if growth_value is None:
                        # Skip rows we cannot interpret
                        continue

                    # Use adaptive threshold similar to template logic
                    # If WT growth rate is available, use relative threshold (1% of WT)
                    # Otherwise, use absolute threshold (0.01)
                    effective_wt_growth = row_wt_growth if row_wt_growth is not None else wt_growth_rate
                    
                    # Determine essentiality using adaptive threshold
                    if effective_wt_growth is not None and effective_wt_growth >= 0.1:
                        # Use relative threshold (1% of WT) for normal WT growth
                        relative_threshold = effective_wt_growth * 0.01
                        essentiality_threshold = min(0.01, relative_threshold)  # Use more lenient
                    else:
                        # Use absolute threshold for low WT growth or when WT not available
                        essentiality_threshold = 0.01
                    
                    is_essential = growth_value < essentiality_threshold
                    growth_ratio = growth_value / effective_wt_growth if effective_wt_growth and effective_wt_growth > 0 else None
                    
                    if is_essential:
                        essentiality_data["essential_genes"].append(gene)
                    else:
                        essentiality_data["non_essential_genes"].append(gene)
                    essentiality_data["total_tested"] += 1
                    
                    _append_gene_result(
                        gene,
                        "essential" if is_essential else "non-essential",
                        growth_value,
                        effective_wt_growth,
                        growth_ratio,
                        threshold=essentiality_threshold,
                        threshold_type="relative" if (effective_wt_growth and effective_wt_growth >= 0.1) else "absolute",
                        source="calculated_from_growth_rate",
                    )

                    # Store target gene info if this is the target
                    if target_gene_id and gene == target_gene_id:
                        # Use calculated essentiality (since essentiality column was not available)
                        target_gene_info = {
                            "gene_id": gene,
                            "essentiality": "essential" if is_essential else "non-essential",
                            "ko_growth_rate": growth_value,
                            "wt_growth_rate": effective_wt_growth,
                            "growth_ratio": growth_ratio,
                            "essentiality_threshold_used": essentiality_threshold,
                            "threshold_type": "relative" if (effective_wt_growth and effective_wt_growth >= 0.1) else "absolute",
                            "source": "calculated_from_growth_rate"
                        }

            if essentiality_data["total_tested"] > 0:
                essentiality_data["gene_results"] = gene_results
                # If target_gene_id was provided and found, add specific gene info
                if target_gene_id and target_gene_info:
                    essentiality_data["target_gene"] = target_gene_info
                elif len(gene_results) == 1:
                    essentiality_data["target_gene"] = gene_results[0]
                return essentiality_data
        except Exception as e:
            print(f"Error parsing essentiality CSV: {e}")

        return None
    
    def _extract_essentiality_from_text(self, text: str) -> Optional[Dict[str, Any]]:
        """Extract essentiality information from text."""
        # Look for patterns indicating essentiality
        essential_pattern = r'essential[:\s]+(\w+)'
        match = re.search(essential_pattern, text, re.IGNORECASE)
        if match:
            return {
                "essentiality": match.group(1).lower(),
                "source": "text_extraction"
            }
        return None
    
    def _parse_gene_knockout_csv_for_phenotype(self, csv_file: Path) -> Optional[Dict[str, Any]]:
        """
        Parse gene_knockout_results.csv to extract KO phenotype.
        Use KO growth rate, not WT growth rate.
        """
        try:
            with open(csv_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                if len(lines) <= 1:
                    return None
                
            # Parse header
            header = lines[0].strip().split(',')
            
            # Find column indices
            ko_growth_idx = None
            status_idx = None
            essentiality_idx = None
            
            for i, col in enumerate(header):
                col_lower = col.lower().strip()
                if 'ko_growth_rate' in col_lower:
                    ko_growth_idx = i
                elif col_lower == 'status':
                    status_idx = i
                elif 'essentiality' in col_lower:
                    essentiality_idx = i
            
            if len(lines) > 1 and ko_growth_idx is not None:
                data_line = lines[1].strip().split(',')
                
                # Extract KO growth rate
                if ko_growth_idx < len(data_line):
                    try:
                        ko_growth = float(data_line[ko_growth_idx])
                        
                        # Check status
                        status = data_line[status_idx] if status_idx and status_idx < len(data_line) else 'unknown'
                        
                        # Determine phenotype based on KO growth
                        threshold = 1e-6
                        can_grow = ko_growth > threshold
                        
                        if status == 'error':
                            # Gene knockout failed
                            phenotype = 'error'
                            can_grow = None
                        elif can_grow:
                            phenotype = 'growth'
                        else:
                            # Cannot grow - distinguish between auxotroph and no_growth
                            # Check essentiality to determine the specific phenotype
                            essentiality = data_line[essentiality_idx] if essentiality_idx and essentiality_idx < len(data_line) else ''
                            
                            # Normalize phenotype classification
                            # 'auxotroph': Gene knockout causes nutritional deficiency
                            # 'no_growth'/'no growth': Cannot utilize carbon source or other limitation
                            if essentiality.lower() in ['essential', 'lethal']:
                                phenotype = 'auxotroph'
                            else:
                                # Use 'no_growth' as canonical form (handles both 'no_growth' and 'no growth')
                                phenotype = 'no_growth'
                        
                        return {
                            'can_grow': can_grow,
                            'growth_rate': ko_growth,
                            'phenotype': phenotype,
                            'status': status
                        }
                    except (ValueError, IndexError) as e:
                        pass
                
        except Exception as e:
            print(f"Error parsing gene knockout CSV for phenotype: {e}")
        
        return None
    
    def _parse_phenotype_csv(self, csv_file: Path) -> Optional[Dict[str, Any]]:
        """
        Parse phenotype prediction CSV.
        Expected format: columns include 'can_grow', 'growth_rate', 'phenotype'
        """
        try:
            print(f"   📄 Parsing phenotype CSV: {csv_file}")
            
            with open(csv_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                
            if len(lines) < 2:
                print(f"   ⚠️  CSV has insufficient lines: {len(lines)}")
                return None
            
            # Parse header
            header = lines[0].strip().split(',')
            print(f"   📋 CSV columns: {header}")
            
            # Find column indices
            can_grow_idx = None
            growth_rate_idx = None
            phenotype_idx = None
            
            for i, col in enumerate(header):
                col_lower = col.lower()
                if 'can_grow' in col_lower:
                    can_grow_idx = i
                elif 'growth_rate' in col_lower:
                    growth_rate_idx = i
                elif 'phenotype' in col_lower:
                    phenotype_idx = i
            
            # Parse data row (should be only one row for single-condition prediction)
            data_line = lines[1].strip().split(',')
            
            phenotype_data = {}
            
            # Extract can_grow
            if can_grow_idx is not None and can_grow_idx < len(data_line):
                can_grow_str = data_line[can_grow_idx].strip()
                if can_grow_str.lower() in ['true', '1', 'yes']:
                    phenotype_data['can_grow'] = True
                elif can_grow_str.lower() in ['false', '0', 'no']:
                    phenotype_data['can_grow'] = False
                else:
                    try:
                        phenotype_data['can_grow'] = bool(int(can_grow_str))
                    except:
                        phenotype_data['can_grow'] = None
            
            # Extract growth_rate
            if growth_rate_idx is not None and growth_rate_idx < len(data_line):
                try:
                    phenotype_data['growth_rate'] = float(data_line[growth_rate_idx])
                except ValueError:
                    phenotype_data['growth_rate'] = None
            
            # Extract phenotype classification
            if phenotype_idx is not None and phenotype_idx < len(data_line):
                phenotype_data['phenotype'] = data_line[phenotype_idx].strip()
            
            print(f"   ✅ Extracted: can_grow={phenotype_data.get('can_grow')}, growth_rate={phenotype_data.get('growth_rate')}")
            
            if phenotype_data:
                return phenotype_data
                
        except Exception as e:
            print(f"   ❌ Error parsing phenotype CSV: {e}")
        
        return None
    
    def _extract_phenotype_from_text(self, text: str) -> Optional[Dict[str, Any]]:
        """Extract phenotype from text."""
        try:
            phenotype_data = {}
            
            # Look for can_grow pattern
            can_grow_patterns = [
                r'can[_ ]grow[:\s]+(true|false|yes|no)',
                r'growth[:\s]+(yes|no|true|false)',
                r'phenotype[:\s]+(growth|no[_ ]growth)',
            ]
            
            for pattern in can_grow_patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    value = match.group(1).lower()
                    phenotype_data['can_grow'] = value in ['true', 'yes', 'growth']
                    break
            
            # Look for growth_rate
            growth_rate = self._extract_growth_rate_from_text(text)
            if growth_rate is not None:
                phenotype_data['growth_rate'] = growth_rate
            
            if phenotype_data:
                return phenotype_data
                
        except Exception as e:
            print(f"Error extracting phenotype from text: {e}")
        
        return None
    
    def _parse_pathway_csv(self, csv_file: Path) -> Optional[Dict[str, Any]]:
        """
        Parse pathway analysis CSV.
        Expected columns: model_name, pathway_name, carbon_source, oxygen_availability,
                         optimization_status, growth_rate, total_flux, num_active_reactions,
                         num_total_reactions, activity_threshold, pathway_active, activity_status
        """
        try:
            with open(csv_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                if len(lines) <= 1:
                    return None
                
                # Parse header
                header = lines[0].strip().split(',')
                
                # Find column indices
                pathway_active_idx = None
                activity_status_idx = None
                pathway_name_idx = None
                
                for i, col in enumerate(header):
                    col_lower = col.lower().strip()
                    if 'pathway_active' in col_lower:
                        pathway_active_idx = i
                    elif 'activity_status' in col_lower:
                        activity_status_idx = i
                    elif 'pathway_name' in col_lower:
                        pathway_name_idx = i
                
                # Parse data (expecting single row for target pathway)
                if len(lines) > 1:
                    data_line = lines[1].strip().split(',')
                    
                    pathway_data = {}
                    
                    # Extract all available columns for comprehensive comparison
                    for i, col in enumerate(header):
                        if i < len(data_line):
                            col_lower = col.lower().strip()
                            value = data_line[i].strip()
                            
                            # Parse boolean values
                            if 'pathway_active' in col_lower:
                                pathway_data['pathway_active'] = value.lower() in ['true', '1', 'yes']
                            
                            # Parse string values
                            elif 'activity_status' in col_lower:
                                pathway_data['activity_status'] = value
                            
                            elif 'pathway_name' in col_lower:
                                pathway_data['pathway_name'] = value
                            
                            elif 'model_name' in col_lower:
                                pathway_data['model_name'] = value
                            
                            elif 'carbon_source' in col_lower:
                                pathway_data['carbon_source'] = value
                            
                            elif 'oxygen_availability' in col_lower:
                                pathway_data['oxygen_availability'] = value
                            
                            elif 'optimization_status' in col_lower:
                                pathway_data['optimization_status'] = value
                            
                            # Parse numerical values
                            elif 'growth_rate' in col_lower:
                                try:
                                    pathway_data['growth_rate'] = float(value)
                                except ValueError:
                                    pathway_data['growth_rate'] = 0.0
                            
                            elif 'total_flux' in col_lower:
                                try:
                                    pathway_data['total_flux'] = float(value)
                                except ValueError:
                                    pathway_data['total_flux'] = 0.0
                            
                            elif 'activity_threshold' in col_lower:
                                try:
                                    pathway_data['activity_threshold'] = float(value)
                                except ValueError:
                                    pathway_data['activity_threshold'] = 0.01
                            
                            elif 'num_active_reactions' in col_lower:
                                try:
                                    pathway_data['num_active_reactions'] = int(value)
                                except ValueError:
                                    pathway_data['num_active_reactions'] = 0
                            
                            elif 'num_total_reactions' in col_lower:
                                try:
                                    pathway_data['num_total_reactions'] = int(value)
                                except ValueError:
                                    pathway_data['num_total_reactions'] = 0
                    
                    # Add verification_output (matching dataset format)
                    if 'pathway_active' in pathway_data:
                        pathway_data['verification_output'] = pathway_data['pathway_active']
                    
                    if pathway_data:
                        return pathway_data
        except Exception as e:
            print(f"Error parsing pathway CSV: {e}")
            import traceback
            traceback.print_exc()
        
        return None
    
    def _extract_pathway_from_text(self, text: str) -> Optional[Dict[str, Any]]:
        """Extract pathway information from text."""
        return None
