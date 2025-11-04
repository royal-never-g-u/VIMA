#!/usr/bin/env python3
"""
BioLLM Main Application - Unified System Entry Point
Advanced Computational Biology Assistant with Gradio UI and LangGraph Architecture

This is the main entry point for the BioLLM system with modern Gradio web interface.
It provides:
- Modern Gradio-based web interface with chat functionality
- LangGraph agent workflow with specialized nodes
- Real-time conversation display and management
- File generation reporting and system status monitoring
- Unified configuration management
- Enhanced model downloading with CoreTable integration

Usage:
    python main.py

The web interface will be available at http://localhost:7860
"""

import os
import sys
import warnings
from typing import Optional

# Suppress warnings for cleaner output
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", category=ResourceWarning)

# Add current directory and parent directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)  # Project root
sys.path.insert(0, parent_dir)  # Add project root for BioLLM.* imports
sys.path.insert(0, current_dir)  # Add BioLLM/ for relative imports

# Import modules
try:
    from BioLLM.ui import create_gradio_interface
    from BioLLM.config import API_KEY, BASE_URL, MODEL_NAME
except ImportError as e:
    print(f"❌ Import Error: {e}")
    print("Please ensure all dependencies are installed: pip install -r requirements.txt")
    sys.exit(1)


def check_configuration() -> bool:
    """
    Check if the system is properly configured
    
    Returns:
        True if configuration is valid, False otherwise
    """
    print("🔧 Checking system configuration...")
    
    # Check API configuration
    if not API_KEY:
        print("❌ API_KEY not configured. Please set API_KEY in environment or config.py")
        return False
    
    if not BASE_URL:
        print("❌ BASE_URL not configured. Please set BASE_URL in environment or config.py")
        return False
    
    if not MODEL_NAME:
        print("❌ MODEL_NAME not configured. Please set MODEL_NAME in environment or config.py")
        return False
    
    print(f"✅ Configuration check passed:")
    print(f"   Model: {MODEL_NAME}")
    print(f"   API URL: {BASE_URL}")
    print(f"   API Key: {'*' * (len(API_KEY) - 4) + API_KEY[-4:] if len(API_KEY) > 4 else 'Set'}")
    
    return True


def check_dependencies() -> bool:
    """
    Check if required dependencies are available
    
    Returns:
        True if dependencies are available, False otherwise
    """
    print("📦 Checking dependencies...")
    
    required_packages = [
        ('langgraph', 'LangGraph workflow engine'),
        ('langchain', 'LangChain framework'),
        ('langchain_openai', 'OpenAI integration'),
        ('langchain_community', 'Community integrations'),
        ('chromadb', 'Vector database'),
        ('requests', 'HTTP requests'),
        ('bs4', 'HTML parsing')
    ]
    
    missing_packages = []
    
    for package, description in required_packages:
        try:
            __import__(package)
            print(f"   ✅ {package} - {description}")
        except ImportError:
            print(f"   ❌ {package} - {description} (MISSING)")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n❌ Missing packages: {', '.join(missing_packages)}")
        print("Please install missing packages: pip install -r requirements.txt")
        return False
    
    print("✅ All dependencies available")
    return True


def setup_environment() -> None:
    """
    Setup environment and display system information
    """
    print("="*60)
    print("🧬 BioLLM Agent System - Unified Edition")
    print("Advanced Computational Biology Assistant")
    print("="*60)
    print()
    
    # Display system information
    print("📋 System Information:")
    print(f"   Python: {sys.version.split()[0]}")
    print(f"   Platform: {sys.platform}")
    print(f"   Working Directory: {os.getcwd()}")
    print()


def show_interface_info():
    """
    Show information about the Gradio web interface
    """
    print("🌐 Interface Information:")
    print("   This system uses a modern Gradio web interface")
    print("   Accessible through your web browser at http://localhost:7860")
    print("   Browser will open automatically when started")
    print("   Features:")
    print("     • Modern web-based chat interface")
    print("     • Real-time conversation display")
    print("     • LangGraph workflow engine")
    print("     • File generation reporting")
    print("     • Conversation history management")
    print("     • System status monitoring")
    print("     • Conversation save/load functionality")
    print()


def main():
    """
    Main application entry point
    """
    # Setup environment
    setup_environment()
    
    # Show interface information
    show_interface_info()
    
    # Check dependencies
    if not check_dependencies():
        print("\n❌ Dependency check failed. Please install required packages.")
        return
    
    # Check configuration
    if not check_configuration():
        print("\n❌ Configuration check failed. Please update your configuration.")
        return
    
    print("🚀 Starting BioLLM Agent System...")
    print()
    
    try:
        # Create and launch the Gradio web interface
        gradio_interface = create_gradio_interface()
        
        print("✅ System initialized successfully")
        print()
        print("🎯 Features Available:")
        print("   • 🧠 Simple Agent with automatic RAG enhancement")
        print("     - Every query uses knowledge base (745+ documents)")
        print("     - ChromaDB vector store with semantic search")
        print("   • 🔬 Biological research classification")
        print("   • 📥 BiGG model downloads with CoreTable integration")
        print("   • 📋 Table Filling Prompt for metabolic modeling")
        print("   • 💭 Conversation memory and context awareness")
        print("   • 📁 File generation reporting and tracking")
        print("   • 🌐 Modern web-based chat interface")
        print("   • 📊 Real-time system status monitoring")
        print()
        print("💡 Example Queries:")
        print("   • 'What is flux balance analysis?'")
        print("   • 'Download the E.coli core model'")
        print("   • 'Download model' (auto-detects from CoreTable)")
        print("   • 'Explain gene knockout analysis'")
        print("   • 'List available metabolic models'")
        print()
        
        # Launch the Gradio web interface
        gradio_interface.launch()
        
    except KeyboardInterrupt:
        print("\n👋 BioLLM Agent System stopped by user")
        
    except Exception as e:
        print(f"\n❌ Error starting system: {e}")
        print("Please check your configuration and try again.")
        
        # Print detailed error for debugging
        import traceback
        print("\n🔍 Detailed Error Information:")
        traceback.print_exc()


if __name__ == "__main__":
    main()
