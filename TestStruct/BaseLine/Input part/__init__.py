"""
Input Part Baseline - Ablation study of input processing component.

This baseline tests the effectiveness of the input processing part:
1. Uses InputProcessor to generate CoreTable and config files
2. Combines processed output with original input
3. Sends to LLM (using default GPT)
4. Validates results using baseline_result_processor.py
"""

from .agent import InputPartAgent

__all__ = ["InputPartAgent"]

