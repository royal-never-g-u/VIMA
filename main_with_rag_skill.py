"""
Simple AI Agent System with RAG Skill Integration
A simplified AI Agent system with chat, memory, and RAG functionality
- Uses the new RAGSkill module for knowledge base integration
- Maintains backward compatibility with existing functionality
- Provides clean separation of concerns between agent logic and RAG functionality
"""

import os
import warnings
from typing import Optional, List, Dict, Any
from langchain.chat_models import init_chat_model
from langchain.prompts import (
    ChatPromptTemplate,
    SystemMessagePromptTemplate,
    HumanMessagePromptTemplate,
    AIMessagePromptTemplate
)
from langchain.memory import ConversationBufferMemory
from dotenv import load_dotenv

# Import the new RAG skill
try:
    from BioLLM.agent.rag_skill import RAGSkill
except ImportError:
    print("⚠️ RAGSkill not found, RAG functionality will be disabled")
    RAGSkill = None

# Suppress related warnings
warnings.filterwarnings("ignore", category=DeprecationWarning, module="langchain.memory")
warnings.filterwarnings("ignore", category=ResourceWarning, message=".*unclosed event loop.*")

# Load environment variables
load_dotenv()

class SimpleMemory:
    """
    Simple memory system, implemented referencing the Memory class in main_reference.py
    """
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
    Simplified AI Agent system with RAG Skill integration
    - Contains chat and memory functionality
    - Uses RAGSkill for knowledge base integration
    - Maintains clean separation of concerns
    """
    
    def __init__(self, 
                 api_key: Optional[str] = None,
                 base_url: Optional[str] = None,
                 model_name: Optional[str] = None,
                 system_prompt: Optional[str] = None,
                 enable_rag: bool = True,
                 rag_config: Optional[Dict[str, Any]] = None):
        """
        Initialize AI Agent with RAG Skill integration
        
        Args:
            api_key: API key, if not provided, read from config.py or environment variables
            base_url: API base URL, if not provided, read from config.py or environment variables
            model_name: Model name, if not provided, read from config.py or environment variables
            system_prompt: System prompt, not used in current version, but interface reserved
            enable_rag: Whether to enable RAG functionality
            rag_config: Configuration for RAG skill
        """
        # Try to load configuration from config.py
        try:
            from BioLLM.config import API_KEY, BASE_URL, MODEL_NAME
            self.api_key = api_key or API_KEY
            self.base_url = base_url or BASE_URL
            self.model_name = model_name or MODEL_NAME
        except ImportError:
            # If unable to import config.py, use environment variables or default values
            self.api_key = api_key or os.getenv('API_KEY', '')
            self.base_url = base_url or os.getenv('BASE_URL', 'https://dashscope.aliyuncs.com/compatible-mode/v1')
            self.model_name = model_name or os.getenv('MODEL_NAME', 'qwen-plus-2025-07-28')
        
        # Load system prompt - try to load Table Filling Prompt by default
        if system_prompt:
            self.system_prompt = system_prompt
        else:
            # Try to load Table Filling Prompt from System Prompts folder
            self.system_prompt = self._load_table_filling_prompt()
        
        # Initialize LLM
        self.llm = init_chat_model(
            self.model_name,
            model_provider="openai",
            api_key=self.api_key,
            base_url=self.base_url
        )
        
        # Initialize memory system
        self.memory = SimpleMemory()
        
        # Initialize RAG skill
        self.rag_skill = None
        self.enable_rag = enable_rag
        if enable_rag and RAGSkill is not None:
            try:
                # Default RAG configuration
                default_rag_config = {
                    'max_results': 6,
                    'max_per_source': 3,
                    'enable_citations': True,
                    'citation_format': 'KB'
                }
                
                # Merge with provided config
                if rag_config:
                    default_rag_config.update(rag_config)
                
                # Initialize RAG skill
                self.rag_skill = RAGSkill(
                    api_key=self.api_key,
                    base_url=self.base_url,
                    **default_rag_config
                )
                
                if self.rag_skill.is_available():
                    print("✅ RAG Skill initialized successfully")
                else:
                    print("⚠️ RAG Skill initialized but knowledge base not available")
                    
            except Exception as e:
                print(f"⚠️ Failed to initialize RAG Skill: {e}")
                self.rag_skill = None
        else:
            if not enable_rag:
                print("📚 RAG functionality disabled by user")
            else:
                print("⚠️ RAG functionality disabled - RAGSkill not available")
        
        print("✅ Simple AI Agent initialized successfully")
        print(f"📱 Model: {self.model_name}")
        print(f"🔗 API URL: {self.base_url}")
        print(f"🧠 Memory function: Enabled")
        print(f"⚙️ System prompt: {'Set' if self.system_prompt else 'Not set'}")
        print(f"📚 RAG functionality: {'Enabled' if self.rag_skill and self.rag_skill.is_available() else 'Disabled'}")
    
    def _load_table_filling_prompt(self) -> Optional[str]:
        """
        Load Table Filling Prompt from System Prompts folder
        
        Returns:
            str: Table Filling Prompt content, or None if not found
        """
        try:
            # Try multiple possible paths
            possible_paths = [
                os.path.join(os.path.dirname(__file__), 'BioLLM', 'Agent Prompts', 'System Prompts', 'Table Filling Prompt.txt'),
                os.path.join(os.path.dirname(__file__), 'Agent Prompts', 'System Prompts', 'Table Filling Prompt.txt'),
                os.path.join(os.path.dirname(__file__), 'System Prompts', 'Table Filling Prompt.txt')
            ]
            
            for prompt_path in possible_paths:
                if os.path.exists(prompt_path):
                    with open(prompt_path, 'r', encoding='utf-8') as f:
                        content = f.read().strip()
                        if content:
                            print(f"📋 Table Filling Prompt loaded from: {prompt_path}")
                            return content
            
            print("⚠️ Table Filling Prompt not found, using default behavior")
            return None
            
        except Exception as e:
            print(f"❌ Error loading Table Filling Prompt: {str(e)}")
            return None
    
    def set_system_prompt(self, system_prompt: str):
        """
        Set system prompt
        
        Args:
            system_prompt: System prompt
        """
        self.system_prompt = system_prompt
    
    def _build_prompt_with_memory(self, user_input: str) -> ChatPromptTemplate:
        """
        Build prompt template with memory and system prompt
        
        Args:
            user_input: User input
            
        Returns:
            ChatPromptTemplate: Built prompt template
        """
        messages = []
        
        # Add system prompt if available
        if self.system_prompt:
            messages.append(SystemMessagePromptTemplate.from_template(self.system_prompt))
        
        # Add historical conversation as context (if any)
        history_context = self.memory.format_history_for_context(num_messages=3)
        if history_context:
            # Include historical context as part of user message
            enhanced_input = f"{history_context}\nCurrent user input: {user_input}"
        else:
            enhanced_input = user_input
        
        # Only use HumanMessagePromptTemplate
        messages.append(HumanMessagePromptTemplate.from_template("{input}"))
        
        chat_prompt = ChatPromptTemplate.from_messages(messages)
        return chat_prompt.format_prompt(input=enhanced_input)
    
    def chat(self, user_input: str) -> str:
        """
        Chat with AI with RAG skill integration
        
        Args:
            user_input: User input
            
        Returns:
            str: AI response
        """
        try:
            # Enhance input with RAG skill if available
            enhanced_input = self._enhance_input_with_rag(user_input)
            
            # Build prompt with memory and knowledge
            full_prompt = self._build_prompt_with_memory(enhanced_input)
            
            # Call LLM
            result = self.llm.invoke(full_prompt.to_messages())
            ai_output = getattr(result, "content", str(result))
            
            # Add conversation to memory
            self.memory.add(user_input, ai_output)
            
            return ai_output
            
        except Exception as e:
            error_message = f"❌ Chat error: {str(e)}"
            # Record to memory even if error occurs
            self.memory.add(user_input, error_message)
            return error_message
    
    def _enhance_input_with_rag(self, user_input: str) -> str:
        """
        Enhance user input with RAG skill
        
        Args:
            user_input: Original user input
            
        Returns:
            str: Enhanced input with knowledge base context
        """
        if not self.rag_skill or not self.rag_skill.is_available():
            return user_input
        
        try:
            # Use RAG skill to enhance input
            enhanced_input = self.rag_skill.enhance_input(user_input)
            return enhanced_input
            
        except Exception as e:
            print(f"⚠️ Warning: RAG enhancement failed: {e}")
            return user_input
    
    def get_memory_summary(self) -> str:
        """
        Get memory summary
        
        Returns:
            str: Memory summary
        """
        history = self.memory.get_history()
        if not history:
            return "No conversation history"
        
        summary = f"Conversation history ({len(history)} messages):\n"
        for i, entry in enumerate(history[-5:], 1):  # Show last 5 messages
            summary += f"{i}. User: {entry['user'][:50]}...\n"
            summary += f"   AI: {entry['ai'][:50]}...\n\n"
        
        return summary
    
    def clear_memory(self):
        """Clear conversation memory"""
        self.memory.clear_history()
        print("🧹 Memory cleared")
    
    def export_memory(self, filename: str):
        """
        Export conversation memory to file
        
        Args:
            filename: Output filename
        """
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("Conversation History Export\n")
                f.write("=" * 50 + "\n\n")
                
                for i, entry in enumerate(self.memory.get_history(), 1):
                    f.write(f"Message {i}:\n")
                    f.write(f"User: {entry['user']}\n")
                    f.write(f"AI: {entry['ai']}\n")
                    f.write("-" * 30 + "\n\n")
            
            print(f"📄 Memory exported to: {filename}")
            
        except Exception as e:
            print(f"❌ Error exporting memory: {e}")
    
    def get_rag_status(self) -> str:
        """
        Get RAG skill status information
        
        Returns:
            str: RAG status information
        """
        if not self.rag_skill:
            return "RAG Skill: Not initialized"
        
        status = self.rag_skill.get_status()
        
        if status['available']:
            return f"""RAG Skill: Available
  - Knowledge base: {status['knowledge_base_path']}
  - Documents: {status.get('document_count', 'Unknown')}
  - Embedding model: {status['embedding_model']}
  - Max results: {status['max_results']}
  - Citations: {'Enabled' if status['enable_citations'] else 'Disabled'}"""
        else:
            return f"RAG Skill: Not available - {status.get('error', 'Unknown error')}"
    
    def update_rag_config(self, **kwargs):
        """
        Update RAG skill configuration
        
        Args:
            **kwargs: Configuration parameters to update
        """
        if self.rag_skill:
            self.rag_skill.update_configuration(**kwargs)
        else:
            print("⚠️ RAG skill not available")
    
    def reinitialize_rag(self):
        """Reinitialize RAG skill"""
        if self.rag_skill:
            self.rag_skill.reinitialize()
        else:
            print("⚠️ RAG skill not available")


# Example usage and testing
if __name__ == "__main__":
    print("🤖 Simple AI Agent with RAG Skill Integration")
    print("=" * 60)
    
    # Create agent
    agent = SimpleAIAgent()
    
    # Show status
    print(f"\n📊 Agent Status:")
    print(f"Memory: {agent.get_memory_summary()}")
    print(f"RAG: {agent.get_rag_status()}")
    
    # Example conversation
    print(f"\n💬 Example Conversation:")
    response = agent.chat("Hello, can you help me with metabolic modeling?")
    print(f"User: Hello, can you help me with metabolic modeling?")
    print(f"AI: {response[:100]}...")
    
    print(f"\n✅ Agent ready for use!")
