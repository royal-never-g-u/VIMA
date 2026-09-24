#!/usr/bin/env python3
"""
Clean startup script for BioLLM webapp without warnings
"""

import os
import sys
import warnings
import asyncio

# Suppress all warnings before importing anything
warnings.filterwarnings("ignore")

# Suppress specific warning categories
warnings.filterwarnings("ignore", category=ResourceWarning)
warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", category=FutureWarning)

# Suppress asyncio warnings
if hasattr(asyncio, '_set_running_loop'):
    asyncio._set_running_loop(None)

# Suppress specific module warnings
warnings.filterwarnings("ignore", module="gradio")
warnings.filterwarnings("ignore", module="uvicorn")
warnings.filterwarnings("ignore", module="websockets")
warnings.filterwarnings("ignore", module="streamlit")

# Add project root to path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(current_dir, 'BioLLM'))

def main():
    """Start the webapp with clean output"""
    try:
        print("🚀 Starting BioLLM Web Interface (Clean Mode)...")
        
        # Import and create interface
        from BioLLM.ui.gradio_interface import create_gradio_interface
        
        # Create interface
        interface = create_gradio_interface()
        
        # Launch with clean output
        print("🌐 Interface will be available at: http://localhost:7860")
        print("🚀 Browser will open automatically...")
        
        interface.launch(
            server_name="0.0.0.0",
            server_port=7860,
            share=False,
            quiet=True,  # Suppress Gradio startup messages
            show_error=True
        )
        
    except KeyboardInterrupt:
        print("\n👋 Shutting down BioLLM Web Interface...")
    except Exception as e:
        print(f"❌ Error starting webapp: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
