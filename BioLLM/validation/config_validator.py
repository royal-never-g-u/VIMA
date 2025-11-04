#!/usr/bin/env python3
"""
Configuration Validator - Validates FBA configuration extraction
"""

import re
from typing import Dict, Any, List


class ConfigValidator:
    """Validate FBA configuration parameters"""
    
    def validate_fba_config(self, config_params: Dict[str, Any], 
                           core_table_content: str) -> Dict[str, Any]:
        """
        Validate FBA configuration against CoreTable
        
        Args:
            config_params: Extracted configuration parameters
            core_table_content: Content of CoreTable.txt
            
        Returns:
            Dict with validation results
        """
        validation = {
            'success': True,
            'warnings': [],
            'errors': [],
            'suggestions': []
        }
        
        # Check 1: Carbon source extraction
        self._validate_carbon_source(config_params, core_table_content, validation)
        
        # Check 2: Oxygen availability
        self._validate_oxygen(config_params, core_table_content, validation)
        
        # Check 3: Forced constraints
        self._validate_constraints(config_params, core_table_content, validation)
        
        # Check 4: Parameter reasonableness
        self._validate_parameter_values(config_params, validation)
        
        # Print validation results
        self._print_validation_results(validation)
        
        return validation
    
    def _validate_carbon_source(self, config_params: Dict, core_table: str, 
                                validation: Dict):
        """Validate carbon source extraction"""
        
        # Check if CoreTable mentions carbon source
        carbon_patterns = [
            r'carbon[_ ]source[:\s]+([^\n]+)',
            r'carbon_source_exchange[:\s]+([^\n]+)',
            r'Carbon source[:\s]+([^\n]+)'
        ]
        
        core_carbon = None
        for pattern in carbon_patterns:
            match = re.search(pattern, core_table, re.IGNORECASE)
            if match:
                core_carbon = match.group(1).strip()
                break
        
        if core_carbon:
            config_carbon = config_params.get('CARBON_SOURCE_EXCHANGE', 'EX_glc__D_e')
            
            # Check if extracted carbon matches CoreTable
            if core_carbon.lower() not in config_carbon.lower() and config_carbon == 'EX_glc__D_e':
                # CoreTable mentions specific carbon but config uses default glucose
                if 'glucose' not in core_carbon.lower() and 'glc' not in core_carbon.lower():
                    validation['warnings'].append(
                        f"⚠️  CoreTable specifies carbon source '{core_carbon}' "
                        f"but configuration uses default 'EX_glc__D_e'. "
                        f"LLM may have failed to extract carbon source correctly."
                    )
                    validation['suggestions'].append(
                        f"Expected: CARBON_SOURCE_EXCHANGE containing '{core_carbon}'"
                    )
    
    def _validate_oxygen(self, config_params: Dict, core_table: str, 
                        validation: Dict):
        """Validate oxygen availability extraction"""
        
        # Check for anaerobic conditions
        if 'anaerobic' in core_table.lower():
            if config_params.get('OXYGEN_AVAILABILITY', 'aerobic').lower() != 'anaerobic':
                validation['errors'].append(
                    "❌ CoreTable specifies anaerobic conditions but config is aerobic!"
                )
                validation['success'] = False
        
        # Check for specific oxygen uptake rates
        oxygen_pattern = r'oxygen.*?([0-9.]+)\s*mmol'
        match = re.search(oxygen_pattern, core_table, re.IGNORECASE)
        if match:
            expected_o2 = float(match.group(1))
            actual_o2 = config_params.get('OXYGEN_UPTAKE_RATE', 18.5)
            
            if abs(expected_o2 - actual_o2) > 1.0:
                validation['warnings'].append(
                    f"⚠️  CoreTable suggests oxygen uptake {expected_o2} mmol/gDW/h "
                    f"but config uses {actual_o2} mmol/gDW/h"
                )
    
    def _validate_constraints(self, config_params: Dict, core_table: str,
                            validation: Dict):
        """Validate forced constraints extraction"""
        
        if 'forced_zero_flux' in core_table.lower() or 'force' in core_table.lower():
            forced_rxns = config_params.get('FORCED_ZERO_FLUX_REACTIONS', [])
            if not forced_rxns:
                validation['warnings'].append(
                    "⚠️  CoreTable mentions forced constraints but none extracted"
                )
    
    def _validate_parameter_values(self, config_params: Dict, validation: Dict):
        """Validate parameter value reasonableness"""
        
        # Check carbon uptake rate
        uptake_rate = config_params.get('CARBON_UPTAKE_RATE', 10.0)
        if isinstance(uptake_rate, (int, float)):
            if uptake_rate > 50:
                validation['warnings'].append(
                    f"⚠️  Carbon uptake rate {uptake_rate} mmol/gDW/h seems very high (typical: 3-20)"
                )
            elif uptake_rate < 0.1:
                validation['warnings'].append(
                    f"⚠️  Carbon uptake rate {uptake_rate} mmol/gDW/h seems very low"
                )
        
        # Check oxygen uptake rate
        o2_rate = config_params.get('OXYGEN_UPTAKE_RATE', 18.5)
        if isinstance(o2_rate, (int, float)) and o2_rate > 100:
            validation['warnings'].append(
                f"⚠️  Oxygen uptake rate {o2_rate} mmol/gDW/h seems unrealistically high"
            )
    
    def _print_validation_results(self, validation: Dict):
        """Print validation results"""
        
        if validation['errors']:
            print("\n❌ Configuration Validation Errors:")
            for error in validation['errors']:
                print(f"   {error}")
        
        if validation['warnings']:
            print("\n⚠️  Configuration Validation Warnings:")
            for warning in validation['warnings']:
                print(f"   {warning}")
        
        if validation['suggestions']:
            print("\n💡 Suggestions:")
            for suggestion in validation['suggestions']:
                print(f"   {suggestion}")
        
        if not validation['errors'] and not validation['warnings']:
            print("\n✅ Configuration validation passed - all parameters look correct")


def get_config_validator() -> ConfigValidator:
    """Get config validator instance"""
    return ConfigValidator()

