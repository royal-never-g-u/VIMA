"""
Experiment Part Baseline - Ablation study of experiment execution component.

This baseline tests the effectiveness of the experiment execution part:
1. Uses LLM to generate config.py from input + config template
2. Executes experiment using ExperimentExecutor
3. Validates results using ResultValidationPart
"""

from .agent import ExperimentPartAgent

__all__ = ["ExperimentPartAgent"]

