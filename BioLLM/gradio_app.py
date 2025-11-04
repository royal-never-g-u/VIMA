#!/usr/bin/env python3
"""
Standalone Gradio App Launcher for BioLLM Agent System
Simple launcher script to run the Gradio web interface directly
"""

import os
import sys
import warnings

# Suppress warnings for cleaner output
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", category=ResourceWarning)

# Add current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

def main():
    """Launch the Gradio interface directly"""
    try:
        print("🚀 Launching BioLLM Gradio Interface...")
        
        # Import and create the interface
        from ui import create_gradio_interface
        
        gradio_interface = create_gradio_interface()
        
        print("✅ Interface created successfully")
        print("🌐 Starting web server...")
        
        # Launch with custom settings
        gradio_interface.launch(
            server_name="0.0.0.0",
            server_port=7860,
            share=False,
            show_error=True,
            quiet=False,
            inbrowser=True  # Automatically open browser
        )
        
    except KeyboardInterrupt:
        print("\n👋 Gradio interface stopped by user")
    except Exception as e:
        print(f"❌ Error launching interface: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
