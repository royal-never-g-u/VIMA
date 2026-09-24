#!/usr/bin/env python3
"""
Main.py - Simple AI Agent with real LLM integration
Restored version for testing
"""

import os
import signal
from typing import Optional, List
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.schema import HumanMessage, SystemMessage

# Load environment variables
load_dotenv()


class TimeoutError(Exception):
    """Custom timeout exception"""
    pass


def timeout_handler(signum, frame):
    """Signal handler for timeout"""
    raise TimeoutError("LLM call timed out")


class SimpleMemory:
    """Simple memory system"""
    
    def __init__(self):
        self.history = []
    
    def add(self, user_input: str, ai_output: str):
        """Add conversation record to history"""
        self.history.append({"user": user_input, "ai": ai_output})
    
    def get_history(self) -> List[dict]:
        """Get conversation history"""
        return self.history
    
    def get_recent_history(self, num_messages: int = 5) -> List[dict]:
        """Get recent conversation history"""
        return self.history[-num_messages:] if len(self.history) > num_messages else self.history
    
    def clear_history(self):
        """Clear conversation history"""
        self.history = []
    
    def format_history_for_context(self, num_messages: int = 3) -> str:
        """Format history records into context string"""
        recent_history = self.get_recent_history(num_messages)
        if not recent_history:
            return ""
        
        context = "\nRecent conversation history:\n"
        for entry in recent_history:
            context += f"User: {entry['user']}\n"
            context += f"AI: {entry['ai']}\n\n"
        return context


class SimpleAIAgent:
    """
    Simple AI Agent with real LLM integration
    """
    
    def __init__(self, 
                 api_key: Optional[str] = None,
                 base_url: Optional[str] = None,
                 model_name: Optional[str] = None,
                 system_prompt: Optional[str] = None):
        """Initialize AI Agent"""
        # Try to load configuration from config.py
        try:
            from BioLLM.config import API_KEY, BASE_URL, MODEL_NAME
            self.api_key = api_key or API_KEY
            self.base_url = base_url or BASE_URL
            self.model_name = model_name or MODEL_NAME
        except ImportError:
            # If unable to import config.py, use environment variables
            self.api_key = api_key or os.getenv('API_KEY', '')
            self.base_url = base_url or os.getenv('BASE_URL', 'https://dashscope.aliyuncs.com/compatible-mode/v1')
            self.model_name = model_name or os.getenv('MODEL_NAME', 'qwen-plus-2025-07-28')
        
        # Initialize unified LLM client
        from BioLLM.llm_client import get_llm_client
        self.llm = get_llm_client(
            api_key=self.api_key,
            base_url=self.base_url,
            model_name=self.model_name,
            force_new=True  # Create separate instance for this agent
        )
        
        # Load system prompt if provided
        if system_prompt:
            self.system_prompt = system_prompt
        else:
            # Try to load Table Filling Prompt
            try:
                prompt_path = "BioLLM/Agent Prompts/System Prompts/Table Filling Prompt.txt"
                if os.path.exists(prompt_path):
                    with open(prompt_path, 'r', encoding='utf-8') as f:
                        self.system_prompt = f.read()
                else:
                    self.system_prompt = "You are a helpful AI assistant for biological research."
            except:
                self.system_prompt = "You are a helpful AI assistant."
        
        self.memory = SimpleMemory()
    
    def chat(self, user_input: str, timeout: int = 120, max_retries: int = 3) -> str:
        """
        Chat with LLM and save CoreTable with timeout and retry mechanism
        
        Args:
            user_input: User input text
            timeout: Timeout in seconds (default: 120)
            max_retries: Maximum number of retries (default: 3)
        """
        last_error = None
        
        for attempt in range(max_retries):
            try:
                # Prepare messages
                messages = []
                
                if self.system_prompt:
                    messages.append(SystemMessage(content=self.system_prompt))
                
                # Add conversation history context
                history_context = self.memory.format_history_for_context(num_messages=2)
                full_input = history_context + user_input if history_context else user_input
                
                messages.append(HumanMessage(content=full_input))
                
                # Set up timeout alarm (Unix only)
                signal.signal(signal.SIGALRM, timeout_handler)
                signal.alarm(timeout)
                
                try:
                    # Call LLM using unified client
                    response = self.llm.invoke(messages)
                    ai_output = response.content if hasattr(response, 'content') else str(response)
                    
                    # Cancel alarm
                    signal.alarm(0)
                    
                    # Extract and save CoreTable content from response
                    self._save_core_table_from_response(ai_output, user_input)
                    
                    # Save to memory
                    self.memory.add(user_input, ai_output)
                    
                    return ai_output
                    
                except TimeoutError as te:
                    # Cancel alarm
                    signal.alarm(0)
                    last_error = f"LLM call timed out after {timeout}s"
                    print(f"⚠️ Attempt {attempt + 1}/{max_retries}: {last_error}")
                    if attempt < max_retries - 1:
                        print(f"🔄 Retrying...")
                        continue
                    raise
                
            except TimeoutError:
                last_error = f"LLM call timed out after {timeout}s on attempt {attempt + 1}"
                if attempt == max_retries - 1:
                    error_msg = f"Error: All {max_retries} attempts timed out after {timeout}s each"
                    self.memory.add(user_input, error_msg)
                    return error_msg
                    
            except Exception as e:
                # Cancel alarm in case of other errors
                signal.alarm(0)
                last_error = str(e)
                print(f"⚠️ Attempt {attempt + 1}/{max_retries}: Error calling LLM: {last_error}")
                if attempt < max_retries - 1:
                    print(f"🔄 Retrying...")
                    continue
                error_msg = f"Error calling LLM after {max_retries} attempts: {last_error}"
                self.memory.add(user_input, error_msg)
                return error_msg
        
        # Should not reach here, but just in case
        error_msg = f"Error calling LLM: {last_error}"
        self.memory.add(user_input, error_msg)
        return error_msg
    
    def _save_core_table_from_response(self, response: str, original_input: str = "") -> None:
        """Extract and save CoreTable from LLM response - strict LLM-only version"""
        try:
            # Look for system checklist using multiple delimiters (from simple_agent_node.py)
            system_delimiters = [
                '---SYSTEM CHECKLIST---',
                'Part 2 (System-Facing Checklist)',
                'Part 2 — System Checklist (current form)',
                'Part 2 — System Checklist',
                'Part 2 —',  
                'Part 2:',
                'SYSTEM CHECKLIST',
                '## System Checklist',
                '# System Checklist',
                '====SPLIT====',
                '====split====',
                '==SPLIT==',
                '== SPLIT ==',
                '---SPLIT----'  # Another variant seen in TEST_FBA_012
            ]
            
            checklist_content = None
            
            # Try to find checklist after delimiter
            for delimiter in system_delimiters:
                if delimiter in response:
                    parts = response.split(delimiter, 1)
                    if len(parts) > 1:
                        checklist_content = parts[1].strip()
                        print(f"📋 Found checklist after delimiter: '{delimiter}'")
                        break
            
            # If no delimiter found, look for checklist by header at start
            if not checklist_content and response.strip().startswith("# Experimental Plan Checklist"):
                checklist_content = response.strip()
                print("📋 Response is checklist format (starts with header)")
            
            # If still no checklist, fail with clear message
            if not checklist_content or "Section 2:" not in checklist_content:
                print(f"❌ LLM did not return proper checklist format")
                print(f"   Response length: {len(response)}")
                print(f"   Response preview: {response[:200]}")
                print(f"   WARNING: CoreTable.txt will not be saved - test will fail")
                return
            
            # Save to CoreTable.txt
            main_py_dir = os.path.dirname(os.path.abspath(__file__))
            coretable_path = os.path.join(main_py_dir, "BioLLM", "BaseText", "CoreTable.txt")
            os.makedirs(os.path.dirname(coretable_path), exist_ok=True)
            
            with open(coretable_path, 'w', encoding='utf-8') as f:
                f.write(checklist_content)
            
            print(f"✅ CoreTable.txt saved ({len(checklist_content)} chars)")
            
            # Verify checklist contains key sections
            if "Section 1:" in checklist_content and "Section 2:" in checklist_content:
                print("✅ Checklist has required Sections 1 and 2")
            else:
                print("⚠️ Checklist may be incomplete")
                
        except Exception as e:
            print(f"⚠️ Error saving CoreTable: {e}")


def main():
    """Main function"""
    print("SimpleAIAgent initialized with real LLM")
    agent = SimpleAIAgent()
    print(f"Model: {agent.model_name}")
    print("Agent ready")


if __name__ == "__main__":
    main()
