"""
Simple Terminal Chat Interface for BioLLM Agent System
Lightweight terminal-based interface that integrates with the LangGraph agent workflow
"""

import os
import sys
from typing import List, Dict, Any
import traceback
import json
from datetime import datetime

# Add project root to path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
sys.path.insert(0, project_root)

from graph import create_agent_graph, BioLLMAgentGraph


class BioLLMTerminalInterface:
    """
    BioLLM Terminal Interface - Simple terminal-based chat interface
    
    This class provides a lightweight terminal interface that:
    1. Accepts user input through terminal
    2. Processes input through the LangGraph agent workflow
    3. Displays agent responses directly
    4. Maintains conversation history
    5. Saves results to files when needed
    """
    
    def __init__(self):
        """
        Initialize the terminal interface with agent graph
        """
        print("🖥️ Initializing BioLLM Terminal Interface...")
        
        # Initialize the agent graph
        self.agent_graph = create_agent_graph()
        
        # Conversation history
        self.conversation_history = []
        
        # Interface state
        self.interface_ready = True
        
        print("✅ Terminal Interface initialized successfully")
    
    def process_message(self, message: str) -> Dict[str, Any]:
        """
        Process user message through the agent system
        
        Args:
            message: User's input message
            
        Returns:
            Dict containing response and any generated files info
        """
        try:
            if not message or not message.strip():
                return {"response": "Please enter a message.", "files": [], "success": False}
            
            print(f"🔄 Processing: '{message[:100]}...'")
            
            # Process through agent graph
            result = self.agent_graph.invoke(message, self.conversation_history)
            
            # Format response
            response = result.get("response", "No response generated")
            
            # Add processing information if there were any issues
            errors = result.get("errors", [])
            warnings = result.get("warnings", [])
            
            if errors:
                response += f"\n\n⚠️ Errors ({len(errors)}):\n"
                for error in errors[:3]:
                    response += f"• {error}\n"
            
            if warnings:
                response += f"\n\n💡 Warnings ({len(warnings)}):\n"
                for warning in warnings[:2]:
                    response += f"• {warning}\n"
            
            # Update conversation history
            self.conversation_history.append({"user": message, "ai": response})
            
            # Check for generated files
            generated_files = []
            analysis_results = result.get("analysis_results", {})
            if analysis_results and analysis_results.get("success", False):
                generated_files = analysis_results.get("generated_files", [])
            
            return {
                "response": response,
                "files": generated_files,
                "success": True,
                "result": result
            }
            
        except Exception as e:
            error_msg = f"System Error: {str(e)}"
            print(f"❌ ERROR: {e}")
            print(f"Traceback: {traceback.format_exc()}")
            
            return {
                "response": error_msg,
                "files": [],
                "success": False,
                "error": str(e)
            }
    
    def clear_conversation(self):
        """Clear conversation history"""
        try:
            self.agent_graph.clear_conversation_history()
            self.conversation_history = []
            print("🧹 Conversation cleared")
        except Exception as e:
            print(f"❌ Error clearing conversation: {e}")
    
    def save_conversation(self, filename: str = None):
        """Save conversation history to file"""
        try:
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"conversation_{timestamp}.json"
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.conversation_history, f, indent=2, ensure_ascii=False)
            
            print(f"💾 Conversation saved to: {filename}")
            return filename
        except Exception as e:
            print(f"❌ Error saving conversation: {e}")
            return None
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get current system status information"""
        try:
            graph_info = self.agent_graph.get_graph_info()
            
            return {
                "status": "Ready" if self.interface_ready else "Error",
                "nodes": graph_info.get('total_nodes', 'Unknown'),
                "conversations": len(self.conversation_history),
                "entry_point": graph_info.get('entry_point', 'Unknown')
            }
        except Exception as e:
            return {"status": "Error", "error": str(e)}
    
    def run_terminal(self):
        """Run the terminal interface"""
        print("=" * 60)
        print("🧬 BioLLM Terminal Interface")
        print("Advanced Computational Biology Assistant")
        print("=" * 60)
        print()
        print("💡 Commands:")
        print("  - Type your questions or requests")
        print("  - 'clear' - Clear conversation history")
        print("  - 'save' - Save conversation to file")
        print("  - 'status' - Show system status")
        print("  - 'exit' or 'quit' - Exit the interface")
        print()
        
        while True:
            try:
                # Get user input
                user_input = input("🧬 You: ").strip()
                
                if not user_input:
                    continue
                
                # Handle special commands
                if user_input.lower() in ['exit', 'quit', 'q']:
                    print("👋 Goodbye!")
                    break
                elif user_input.lower() == 'clear':
                    self.clear_conversation()
                    continue
                elif user_input.lower() == 'save':
                    filename = self.save_conversation()
                    if filename:
                        print(f"💾 Conversation saved to: {filename}")
                    continue
                elif user_input.lower() == 'status':
                    status = self.get_system_status()
                    print("📊 System Status:")
                    for key, value in status.items():
                        print(f"   {key}: {value}")
                    continue
                
                # Process user message
                result = self.process_message(user_input)
                
                # Display response
                print(f"\n🤖 BioLLM: {result['response']}")
                
                # Display file information if available
                if result['files']:
                    print(f"\n📁 Generated files ({len(result['files'])}):")
                    for i, file_path in enumerate(result['files'], 1):
                        if os.path.exists(file_path):
                            file_size = os.path.getsize(file_path)
                            print(f"   {i}. {os.path.basename(file_path)} ({file_size:,} bytes)")
                            print(f"      Path: {file_path}")
                        else:
                            print(f"   {i}. {file_path} (file not found)")
                
                print()
                
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except EOFError:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"\n❌ Interface error: {e}")


def create_terminal_interface() -> BioLLMTerminalInterface:
    """
    Factory function to create a new terminal interface
    
    Returns:
        Configured BioLLMTerminalInterface ready to run
    """
    return BioLLMTerminalInterface()
