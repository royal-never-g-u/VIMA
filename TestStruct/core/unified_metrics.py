#!/usr/bin/env python3
"""
Unified Metrics for Constraint-Based Analysis and Phenotype Prediction

This module provides common metrics and validation logic that should be
shared across both experiment types.
"""

from typing import Dict, Any, Optional
from enum import Enum


class OptimizationStatus(Enum):
    """Standard optimization status codes"""
    OPTIMAL = "optimal"
    INFEASIBLE = "infeasible"
    UNBOUNDED = "unbounded"
    TIMEOUT = "timeout"
    ERROR = "error"
    UNKNOWN = "unknown"


class ParameterEquivalence:
    """
    Shared parameter equivalence mapping.
    
    Used by both ConstraintBasedAnalysis and PhenotypePrediction
    to recognize semantically equivalent parameter names.
    """
    
    EQUIVALENCE_MAP = {
        # Oxygen-related parameters
        "oxygen_availability": ["oxygen_availability", "oxygen_uptake", "o2_uptake", "oxygen", "o2", "ex_o2_e"],
        "oxygen_uptake": ["oxygen_availability", "oxygen_uptake", "o2_uptake", "oxygen", "o2", "ex_o2_e"],
        "o2_uptake": ["oxygen_availability", "oxygen_uptake", "o2_uptake", "oxygen", "o2", "ex_o2_e"],
        "ex_o2_e": ["oxygen_availability", "oxygen_uptake", "o2_uptake", "oxygen", "o2", "ex_o2_e"],
        
        # Glucose/Carbon-related parameters
        "glucose_uptake": ["glucose_uptake", "glucose_uptake_rate", "glc_uptake", "glucose", "ex_glc__d_e", "ex_glc_e"],
        "glucose_uptake_rate": ["glucose_uptake", "glucose_uptake_rate", "glc_uptake", "glucose", "ex_glc__d_e", "ex_glc_e"],
        "carbon_source": ["carbon_source", "carbon_uptake", "substrate_uptake", "glucose_uptake"],
        "carbon_uptake": ["carbon_source", "carbon_uptake", "substrate_uptake", "glucose_uptake"],
        
        # Nitrogen-related parameters
        "nitrogen_availability": ["nitrogen_availability", "nitrogen_uptake", "nh4_uptake", "nitrogen", "ex_nh4_e"],
        "nitrogen_uptake": ["nitrogen_availability", "nitrogen_uptake", "nh4_uptake", "nitrogen", "ex_nh4_e"],
        "ex_nh4_e": ["nitrogen_availability", "nitrogen_uptake", "nh4_uptake", "nitrogen", "ex_nh4_e"],
        
        # Phosphate-related parameters
        "phosphate_availability": ["phosphate_availability", "phosphate_uptake", "pi_uptake", "phosphate", "ex_pi_e"],
        "phosphate_uptake": ["phosphate_availability", "phosphate_uptake", "pi_uptake", "phosphate", "ex_pi_e"],
        "pi_uptake": ["phosphate_availability", "phosphate_uptake", "pi_uptake", "phosphate", "ex_pi_e"],
        "ex_pi_e": ["phosphate_availability", "phosphate_uptake", "pi_uptake", "phosphate", "ex_pi_e"],
        
        # Sulfate-related parameters
        "sulfate_availability": ["sulfate_availability", "sulfate_uptake", "so4_uptake", "sulfate", "ex_so4_e"],
        "sulfate_uptake": ["sulfate_availability", "sulfate_uptake", "so4_uptake", "sulfate", "ex_so4_e"],
        "so4_uptake": ["sulfate_availability", "sulfate_uptake", "so4_uptake", "sulfate", "ex_so4_e"],
        "ex_so4_e": ["sulfate_availability", "sulfate_uptake", "so4_uptake", "sulfate", "ex_so4_e"],
    }
    
    # Effect direction equivalence (for CA validation)
    EFFECT_DIRECTION_EQUIVALENCE = {
        "same": ["same", "no_change", "unchanged", "constant"],
        "no_change": ["same", "no_change", "unchanged", "constant"],
        "unchanged": ["same", "no_change", "unchanged", "constant"],
        "constant": ["same", "no_change", "unchanged", "constant"],
    }
    
    @classmethod
    def are_effect_directions_equivalent(cls, dir1: str, dir2: str) -> bool:
        """
        Check if two effect directions are semantically equivalent.
        'same' and 'no_change' should be treated as equivalent.
        
        Args:
            dir1: First effect direction
            dir2: Second effect direction
            
        Returns:
            True if directions are equivalent
        """
        if not dir1 or not dir2:
            return False
        
        dir1_lower = dir1.lower().strip()
        dir2_lower = dir2.lower().strip()
        
        # Direct match
        if dir1_lower == dir2_lower:
            return True
        
        # Check equivalence mapping
        if dir1_lower in cls.EFFECT_DIRECTION_EQUIVALENCE:
            if dir2_lower in cls.EFFECT_DIRECTION_EQUIVALENCE[dir1_lower]:
                return True
        
        return False
    
    @classmethod
    def are_equivalent(cls, param1: str, param2: str) -> bool:
        """
        Check if two parameter names are semantically equivalent.
        
        Args:
            param1: First parameter name
            param2: Second parameter name
            
        Returns:
            True if parameters are equivalent
        """
        # Direct match
        if param1.lower() == param2.lower():
            return True
        
        # Check equivalence mapping
        param1_lower = param1.lower()
        param2_lower = param2.lower()
        
        # Check if param1 has equivalents that include param2
        if param1_lower in cls.EQUIVALENCE_MAP:
            if param2_lower in cls.EQUIVALENCE_MAP[param1_lower]:
                return True
        
        # Check if param2 has equivalents that include param1
        if param2_lower in cls.EQUIVALENCE_MAP:
            if param1_lower in cls.EQUIVALENCE_MAP[param2_lower]:
                return True
        
        return False


class GrowthMetrics:
    """
    Unified growth metrics structure for both experiment types.
    
    All metabolic analysis types should output growth metrics in this format.
    """
    
    @staticmethod
    def create(growth_rate: float, 
               optimization_status: str,
               objective_value: Optional[float] = None,
               unit: str = "h⁻¹") -> Dict[str, Any]:
        """
        Create standardized growth metrics output.
        
        Args:
            growth_rate: Predicted growth rate
            optimization_status: Solver status (optimal, infeasible, etc.)
            objective_value: Objective function value (if different from growth_rate)
            unit: Growth rate unit
            
        Returns:
            Dict with standardized growth metrics
        """
        return {
            "growth_rate": growth_rate,
            "unit": unit,
            "optimization_status": optimization_status,
            "objective_value": objective_value if objective_value is not None else growth_rate,
            "is_feasible": optimization_status == "optimal",
            "is_valid": growth_rate >= 0.0
        }
    
    @staticmethod
    def validate(metrics: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate growth metrics for biological consistency.
        
        Args:
            metrics: Growth metrics dict
            
        Returns:
            Validation result
        """
        validation = {
            "valid": True,
            "warnings": [],
            "errors": []
        }
        
        growth_rate = metrics.get("growth_rate", 0.0)
        status = metrics.get("optimization_status", "unknown")
        
        # Check for negative growth rate
        if growth_rate < 0:
            validation["errors"].append("Negative growth rate is biologically impossible")
            validation["valid"] = False
        
        # Check for unrealistic high growth rate (> 5 h⁻¹)
        if growth_rate > 5.0:
            validation["warnings"].append(f"Unusually high growth rate: {growth_rate:.2f} h⁻¹")
        
        # Check status consistency
        if status == "optimal" and growth_rate == 0:
            validation["warnings"].append("Optimal solution with zero growth - check constraints")
        
        if status != "optimal" and growth_rate > 0:
            validation["errors"].append(f"Non-optimal status ({status}) with positive growth")
            validation["valid"] = False
        
        return validation


class BaseValidator:
    """
    Base validator with shared validation logic for both experiment types.
    """
    
    def __init__(self):
        """Initialize base validator with shared utilities."""
        self.param_equivalence = ParameterEquivalence()
    
    def validate_base_metrics(self, expected: Dict[str, Any], 
                             actual: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate common base metrics present in both experiment types.
        
        Args:
            expected: Expected results
            actual: Actual results
            
        Returns:
            Dict with base validation results
        """
        validation = {
            "execution_success": actual.get("success", False),
            "has_results": bool(actual.get("value")),
            "growth_metrics": {},
            "biological_consistency": {}
        }
        
        actual_value = actual.get("value", {})
        
        # Extract and validate growth rate (both types have this)
        if "growth_rate" in actual_value or "predicted_growth_rate" in actual_value:
            growth_rate = actual_value.get("growth_rate") or actual_value.get("predicted_growth_rate")
            
            validation["growth_metrics"]["has_growth_rate"] = True
            validation["growth_metrics"]["growth_rate"] = growth_rate
            
            # Biological consistency check
            if growth_rate is not None:
                if growth_rate < 0:
                    validation["biological_consistency"]["negative_growth"] = {
                        "status": "ERROR",
                        "message": "Negative growth rate is impossible"
                    }
                elif growth_rate > 5.0:
                    validation["biological_consistency"]["high_growth"] = {
                        "status": "WARNING",
                        "message": f"Unusually high growth rate: {growth_rate:.2f} h⁻¹"
                    }
                else:
                    validation["biological_consistency"]["growth_rate_range"] = {
                        "status": "OK",
                        "message": "Growth rate within normal range"
                    }
        else:
            validation["growth_metrics"]["has_growth_rate"] = False
        
        # Validate optimization status
        optimization_status = actual_value.get("optimization_status", "unknown")
        validation["growth_metrics"]["optimization_status"] = optimization_status
        validation["growth_metrics"]["is_optimal"] = optimization_status == "optimal"
        
        return validation
    
    def are_parameters_equivalent(self, param1: str, param2: str) -> bool:
        """
        Check if two parameters are equivalent using shared mapping.
        
        Args:
            param1: First parameter name
            param2: Second parameter name
            
        Returns:
            True if equivalent
        """
        return self.param_equivalence.are_equivalent(param1, param2)


# Example usage and testing
if __name__ == "__main__":
    print("Testing Unified Metrics Module")
    print("="*60)
    
    # Test parameter equivalence
    pe = ParameterEquivalence()
    
    test_cases = [
        ("oxygen_availability", "oxygen_uptake", True),
        ("glucose_uptake", "glucose_uptake_rate", True),
        ("nitrogen_availability", "nitrogen_uptake", True),
        ("oxygen_availability", "glucose_uptake", False),
    ]
    
    print("\n1. Parameter Equivalence Tests:")
    for p1, p2, expected in test_cases:
        result = pe.are_equivalent(p1, p2)
        icon = "✅" if result == expected else "❌"
        print(f"   {icon} {p1} ≈ {p2}: {result}")
    
    # Test growth metrics
    print("\n2. Growth Metrics Creation:")
    metrics = GrowthMetrics.create(
        growth_rate=0.8739,
        optimization_status="optimal"
    )
    print(f"   Created metrics: {metrics}")
    
    # Test validation
    print("\n3. Growth Metrics Validation:")
    validation = GrowthMetrics.validate(metrics)
    print(f"   Valid: {validation['valid']}")
    print(f"   Warnings: {len(validation['warnings'])}")
    print(f"   Errors: {len(validation['errors'])}")
    
    print("\n" + "="*60)
    print("✅ All tests completed")

