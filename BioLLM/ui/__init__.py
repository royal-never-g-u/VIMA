"""
UI module for BioLLM Agent System
Contains both terminal and web interface components
"""

from .chat_interface import create_terminal_interface, BioLLMTerminalInterface
from .gradio_interface import create_gradio_interface, BioLLMGradioInterface

__all__ = [
    'create_terminal_interface',
    'BioLLMTerminalInterface',
    'create_gradio_interface', 
    'BioLLMGradioInterface'
]
