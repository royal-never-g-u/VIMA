"""
Simple Agent Node for BioLLM Agent System
Default entry point node that handles user input with RAG enhancement
Uses Table Filling Prompt as system prompt and provides core table analysis
"""

import os
import re
import sys
from typing import Dict, Any, Optional
from langchain.chat_models import init_chat_model
from langchain.schema import HumanMessage, SystemMessage

# Add project root to path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
biollm_root = os.path.dirname(os.path.dirname(current_dir))  # BioLLM directory
sys.path.insert(0, biollm_root)

from config import API_KEY, BASE_URL, MODEL_NAME
from agent.rag_tool import RAGTool
from agent.memory import SimpleMemory
from graph.state import AgentState, add_processing_step, add_error


class SimpleAgentNode:
    """
    Simple Agent Node - Default entry point for user interactions
    
    This node serves as the primary interface for user interactions:
    1. Enhances user input with RAG knowledge base content
    2. Calls LLM with Table Filling Prompt as system prompt
    3. Analyzes response for core table information
    4. Sets up state for subsequent classification
    """
    
    def __init__(self):
        """
        Initialize Simple Agent Node with LLM, RAG tool, and system prompt
        """
        # Debug: Print actual API key being used
        print(f"🔍 Simple Agent Node - API Key being used: {API_KEY[:20]}...{API_KEY[-10:] if len(API_KEY) > 30 else API_KEY}")
        print(f"🔍 Simple Agent Node - Base URL: {BASE_URL}")
        print(f"🔍 Simple Agent Node - Model Name: {MODEL_NAME}")
        
        # Initialize LLM for conversation
        self.llm = init_chat_model(
            MODEL_NAME,
            model_provider="openai",
            api_key=API_KEY,
            base_url=BASE_URL
        )
        
        # Initialize RAG tool for knowledge enhancement
        try:
            from BioLLM.agent.rag_skill import RAGSkill
            import os
            
            knowledge_base_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "knowledge_base")
            if os.path.exists(knowledge_base_path):
                self.rag_tool = RAGSkill(
                    knowledge_base_path=knowledge_base_path,
                    api_key=API_KEY  # API_KEY from outer scope
                )
            else:
                self.rag_tool = None
        except Exception as e:
            print(f"⚠️  RAG initialization failed: {e}")
            self.rag_tool = None
        
        # Initialize memory system
        self.memory = SimpleMemory()
        
        # Load Table Filling Prompt as system prompt
        self.system_prompt = self._load_table_filling_prompt()
        
        # Clear CoreTable.txt on startup
        self._clear_core_table_on_startup()
        
        print("✅ Simple Agent Node initialized")
        print(f"📚 RAG available: {self.rag_tool.is_available()}")
        print(f"📋 System prompt loaded: {bool(self.system_prompt)}")
    
    def _load_table_filling_prompt(self) -> Optional[str]:
        """
        Load Table Filling Prompt from the legacy prompts directory
        This prompt guides the agent in computational biology conversations
        
        Returns:
            Table Filling Prompt content or default prompt if not found
        """
        try:
            # Try to load from legacy prompts directory
            prompt_path = os.path.join(os.path.dirname(__file__), '..', '..', 'Agent Prompts', 'System Prompts', 'Table Filling Prompt.txt')
            
            if os.path.exists(prompt_path):
                with open(prompt_path, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    if content:
                        print(f"📋 Table Filling Prompt loaded from: {prompt_path}")
                        return content
            
            print("⚠️ Table Filling Prompt not found, using default system prompt")
            return self._get_default_system_prompt()
            
        except Exception as e:
            print(f"❌ Error loading Table Filling Prompt: {str(e)}")
            return self._get_default_system_prompt()
    
    def _get_default_system_prompt(self) -> str:
        """
        Get default system prompt if Table Filling Prompt is not available
        
        Returns:
            Default system prompt for computational biology conversations
        """
        return """You are an expert agent in the field of computational biology, specializing in genome-scale metabolic modeling. 

Your mission is to help users with:
- Metabolic modeling and analysis
- Flux Balance Analysis (FBA)
- Gene knockout analysis
- Phenotype prediction
- Pathway analysis
- Evolutionary analysis
- Constraint-based analysis

You should provide clear, helpful responses based on your expertise in computational biology. If users ask about topics outside of biological research, politely redirect them back to computational biology topics.

Always be helpful, informative, and professional in your responses."""
    
    def _extract_core_table_info(self, llm_response: str) -> Optional[Dict[str, Any]]:
        """
        Extract core table information from LLM response
        Looks for structured experimental plan information in the response
        Also saves the checklist to CoreTable.txt file
        
        Args:
            llm_response: Response from LLM
            
        Returns:
            Dictionary containing core table information or None
        """
        try:
            # Look for system checklist section (from Table Filling Prompt format)
            system_delimiters = [
                '---SYSTEM CHECKLIST---',
                'Part 2 (System-Facing Checklist)',
                'Part 2:',
                'SYSTEM CHECKLIST',
                '## System Checklist',
                '# System Checklist'
            ]
            
            checklist_content = None
            
            # Find system checklist content
            for delimiter in system_delimiters:
                if delimiter in llm_response:
                    parts = llm_response.split(delimiter, 1)
                    if len(parts) > 1:
                        checklist_content = parts[1].strip()
                        break
            
            if checklist_content:
                # Save checklist to CoreTable.txt file
                self._save_core_table_to_file(checklist_content)
                
                # Extract key information from checklist
                core_table_info = {
                    'has_checklist': True,
                    'checklist_content': checklist_content,
                    'task_identified': 'Section 1:' in checklist_content,
                    'model_identified': 'Section 2:' in checklist_content,
                    'parameters_specified': 'Section 3:' in checklist_content,
                    'algorithms_specified': 'Section 4:' in checklist_content,
                    'report_mapping': 'Section 5:' in checklist_content
                }
                
                # Try to extract specific task type
                task_patterns = [
                    r'Flux Balance Analysis|FBA',
                    r'Gene Knockout Analysis',
                    r'Phenotype Prediction',
                    r'Pathway Analysis',
                    r'Evolutionary Analysis',
                    r'Constraint-Based Analysis'
                ]
                
                identified_tasks = []
                for pattern in task_patterns:
                    if re.search(pattern, checklist_content, re.IGNORECASE):
                        identified_tasks.append(pattern.split('|')[0])  # Take first part if multiple options
                
                core_table_info['identified_tasks'] = identified_tasks
                
                return core_table_info
            
            # If no formal checklist, check for any structured content
            if any(keyword in llm_response.lower() for keyword in ['task', 'model', 'analysis', 'experiment']):
                return {
                    'has_checklist': False,
                    'has_structured_content': True,
                    'content_summary': llm_response[:200] + "..." if len(llm_response) > 200 else llm_response
                }
            
            return None
            
        except Exception as e:
            print(f"⚠️ Error extracting core table info: {e}")
            return None
    
    def _format_response_with_context(self, llm_response: str, rag_used: bool) -> str:
        """
        Format the final response with additional context information
        Hide Part 1/Part 2 identifiers and system sections from user
        
        Args:
            llm_response: Raw LLM response
            rag_used: Whether RAG enhancement was used
            
        Returns:
            Formatted response string (only Part 1 - user-facing content)
        """
        # Extract only Part 1 (user-facing dialogue) from the response
        formatted_response = self._extract_user_facing_content(llm_response)
        
        # RAG enhancement is used internally but not shown to user
        
        return formatted_response
    
    def _extract_user_facing_content(self, llm_response: str) -> str:
        """
        Extract only the user-facing content (Part 1) from LLM response
        Hide system checklist and internal formatting
        
        Args:
            llm_response: Full LLM response with both parts
            
        Returns:
            Only the user-facing dialogue content
        """
        try:
            # Look for system checklist delimiter
            system_delimiters = [
                '---SYSTEM CHECKLIST---',
                'Part 2 (System-Facing Checklist)',
                'Part 2 — System Checklist (current form)',
                'Part 2 — System Checklist',
                'Part 2 —',  # Generic Part 2 with em dash
                'Part 2:',
                'SYSTEM CHECKLIST',
                '## System Checklist',
                '# System Checklist',
                '====SPLIT====',  # Split delimiter
                '====split====',  # Case insensitive variant
                '==SPLIT==',     # Alternative format
                '== SPLIT =='    # Alternative format with spaces
            ]
            
            response_content = llm_response
            
            # Find the first system delimiter and cut everything after it
            for delimiter in system_delimiters:
                if delimiter in response_content:
                    response_content = response_content.split(delimiter)[0].strip()
                    break
            
            # Also remove Part 1 headers if present
            part1_headers = [
                'Part 1 — Conversation and guidance (your visible dialogue)',
                'Part 1 — Conversation and questions',
                'Part 1 (User-Facing Dialogue):',
                'Part 1:',
                '## Part 1',
                '# Part 1',
                'Part 1 —'
            ]
            
            for header in part1_headers:
                if response_content.startswith(header):
                    response_content = response_content[len(header):].strip()
                    break
            
            # Additional cleaning for Part 1 patterns anywhere in text
            import re
            part1_patterns = [
                r'^Part 1[^\n]*\n',  # Remove Part 1 lines at start
                r'\nPart 1[^\n]*\n',  # Remove Part 1 lines in middle
                r'Part 1[^\n]*',  # Remove remaining Part 1 references
            ]
            
            for pattern in part1_patterns:
                response_content = re.sub(pattern, '', response_content, flags=re.IGNORECASE)
            
            # Additional cleaning for Part 2 patterns anywhere in text
            # Handle Part 2 lines that are in the middle of text specially
            response_content = re.sub(r'\nPart 2[^\n]*\n', '\n\n', response_content, flags=re.IGNORECASE)
            response_content = re.sub(r'\nPart 2 —[^\n]*\n', '\n\n', response_content, flags=re.IGNORECASE)
            
            # Handle other Part 2 patterns
            part2_patterns = [
                r'^Part 2[^\n]*\n',  # Remove Part 2 lines at start
                r'\nPart 2[^\n]*',  # Remove Part 2 at end of text
                r'Part 2[^\n]*',  # Remove remaining Part 2 references
                r'^Part 2 —[^\n]*\n',  # Remove Part 2 with em dash at start
                r'\nPart 2 —[^\n]*',  # Remove Part 2 with em dash at end
                r'Part 2 —[^\n]*',  # Remove remaining Part 2 with em dash references
            ]
            
            for pattern in part2_patterns:
                response_content = re.sub(pattern, '', response_content, flags=re.IGNORECASE)
            
            # Clean up any remaining formatting artifacts
            response_content = response_content.strip()
            
            # Clean up multiple consecutive newlines (more than 2)
            response_content = re.sub(r'\n{3,}', '\n\n', response_content)
            
            # If we ended up with empty content, return original (fallback)
            if not response_content:
                print("⚠️ Warning: User-facing content extraction resulted in empty response")
                return llm_response
                
            return response_content
            
        except Exception as e:
            print(f"⚠️ Error extracting user-facing content: {e}")
            return llm_response  # Fallback to original response
    
    def _clear_core_table_on_startup(self) -> None:
        """
        Clear CoreTable.txt on project startup
        Called during initialization to ensure clean state
        """
        try:
            # Use direct path to config
            core_table_path = os.path.join(os.path.dirname(__file__), '..', '..', 'BaseText', 'CoreTable.txt')
            
            # Ensure the directory exists
            os.makedirs(os.path.dirname(core_table_path), exist_ok=True)
            
            # Clear the file content
            with open(core_table_path, 'w', encoding='utf-8') as f:
                f.write("")
            
            print(f"📋 CoreTable.txt cleared on startup: {core_table_path}")
            
        except Exception as e:
            print(f"⚠️ Error clearing CoreTable.txt on startup: {e}")

    def _save_core_table_to_file(self, checklist_content: str) -> None:
        """
        Save the system checklist content to CoreTable.txt file
        ALWAYS overwrites existing content - no protection mechanism
        
        Args:
            checklist_content: The checklist content to save
        """
        try:
            # Get the path to CoreTable.txt in the legacy BioLLM BaseText directory
            # Use direct path to config
            core_table_path = os.path.join(os.path.dirname(__file__), '..', '..', 'BaseText', 'CoreTable.txt')
            
            # Ensure the directory exists
            os.makedirs(os.path.dirname(core_table_path), exist_ok=True)
            
            # Prepare the content with timestamp
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            content_to_save = f"""# Experimental Plan Checklist (current state)
# Last updated: {timestamp}

{checklist_content.strip()}

---
Once you reply with those details I will update this checklist and produce a detailed experimental plan (in Markdown) that maps model choice, parameter settings, algorithms, and expected code outputs.
"""
            
            # Write to file - ALWAYS overwrite existing content
            with open(core_table_path, 'w', encoding='utf-8') as f:
                f.write(content_to_save)
            
            print(f"📋 Core table updated and saved to: {core_table_path}")
            
        except Exception as e:
            print(f"⚠️ Error saving core table to file: {e}")
    
    def __call__(self, state: AgentState) -> AgentState:
        """
        Execute Simple Agent Node processing
        
        This is the main entry point that:
        1. Enhances input with RAG if available
        2. Calls LLM with Table Filling Prompt
        3. Extracts core table information
        4. Sets up state for classification
        
        Args:
            state: Current agent state
            
        Returns:
            Updated agent state with LLM response and core table info
        """
        try:
            user_input = state["user_input"]
            if not user_input:
                return add_error(state, "Empty user input provided", "SimpleAgentNode")
            
            print(f"🤖 Simple Agent processing: '{user_input[:100]}...'")
            
            # Step 1: Enhance input with RAG knowledge base
            enhanced_input = user_input
            rag_used = False
            
            if self.rag_tool.is_available():
                try:
                    enhanced_input = self.rag_tool.run(user_input)
                    rag_used = True
                    print("📚 Input enhanced with knowledge base content")
                except Exception as e:
                    print(f"⚠️ RAG enhancement failed, using original input: {e}")
                    enhanced_input = user_input
            else:
                print("📚 Knowledge base not available, using original input")
            
            # Update state with enhanced input
            state["enhanced_input"] = enhanced_input
            
            # Step 2: Prepare memory context
            memory_context = ""
            if state.get("conversation_history"):
                # Format recent conversation history for context
                recent_history = state["conversation_history"][-3:]  # Last 3 turns
                memory_parts = []
                for turn in recent_history:
                    memory_parts.append(f"User: {turn['user']}")
                    memory_parts.append(f"Assistant: {turn['ai']}")
                memory_context = "\n".join(memory_parts)
            
            state["memory_context"] = memory_context
            
            # Step 3: Call LLM with Table Filling Prompt
            messages = []
            
            # Add system prompt
            if self.system_prompt:
                messages.append(SystemMessage(content=self.system_prompt))
            
            # Add memory context if available
            if memory_context:
                context_message = f"Previous conversation context:\n{memory_context}\n\nCurrent question:"
                messages.append(HumanMessage(content=f"{context_message}\n{enhanced_input}"))
            else:
                messages.append(HumanMessage(content=enhanced_input))
            
            # Get LLM response
            print("🧠 Calling LLM with Table Filling Prompt...")
            response = self.llm.invoke(messages)
            llm_response = response.content if hasattr(response, 'content') else str(response)
            
            print("✅ LLM response received")
            
            # Step 4: Extract core table information
            core_table_info = self._extract_core_table_info(llm_response)
            if core_table_info:
                print("📋 Core table information extracted")
            
            # Step 5: Format final response
            formatted_response = self._format_response_with_context(llm_response, rag_used)
            
            # Step 6: Update state with results
            state["llm_response"] = formatted_response
            state["core_table_info"] = core_table_info
            state["should_classify"] = True  # Always trigger classification after Simple Agent
            
            # Add processing step
            state["processing_steps"].append("SimpleAgentNode: LLM response generated with RAG enhancement")
            
            print("✅ Simple Agent Node processing complete")
            
            return state
            
        except Exception as e:
            error_msg = f"Error in Simple Agent Node: {str(e)}"
            print(f"❌ {error_msg}")
            return add_error(state, error_msg, "SimpleAgentNode")
    
    def get_node_info(self) -> Dict[str, Any]:
        """
        Get information about this node for debugging and monitoring
        
        Returns:
            Dictionary containing node information
        """
        return {
            'node_name': 'SimpleAgentNode',
            'node_type': 'primary_agent',
            'llm_model': MODEL_NAME,
            'rag_available': self.rag_tool.is_available(),
            'system_prompt_loaded': bool(self.system_prompt),
            'capabilities': [
                'RAG enhancement',
                'Table Filling Prompt processing',
                'Core table extraction',
                'Memory context integration'
            ]
        }
