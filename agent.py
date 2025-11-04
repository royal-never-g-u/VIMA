#!/usr/bin/env python3
"""
AI Agent Web Application
Web interface built with Streamlit, allowing users to interact with AI agent through web pages
- All user input is submitted to agent through web pages
- All agent output is displayed through web pages
- Supports chat history and memory management

=== AGENT ARCHITECTURE ===
This application implements a modular agent system with the following structure:

1. BASE AGENT (Current Implementation)
   - Type: Basic Q&A Agent
   - Priority: Default (Lowest)
   - Trigger: All user inputs (fallback)
   - Function: General conversation and question answering
   - Processing: Direct LLM call with memory context

2. FUTURE AGENT TYPES (Planned Extensions)
   - Specialized Agents: Code analysis, data processing, etc.
   - Priority System: Higher priority agents can override base agent
   - Trigger Conditions: Keywords, file types, specific patterns
   - Agent Routing: Intelligent routing based on input analysis

=== AGENT PROCESSING FLOW ===
1. Input Analysis: Analyze user input for agent routing
2. Agent Selection: Choose appropriate agent based on priority and triggers
3. Processing: Execute selected agent's processing logic
4. Response: Return agent response to user interface

=== EXTENSION FRAMEWORK ===
To add new agents:
1. Define agent class with priority and trigger conditions
2. Implement agent processing logic
3. Register agent in the routing system
4. Test agent integration and priority handling
"""

import streamlit as st
import sys
import os
import warnings
from typing import Optional, Dict, Any
import traceback
from datetime import datetime

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Suppress warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", category=ResourceWarning)

# Import AI Agent
try:
    from main import SimpleAIAgent, SimpleMemory
except ImportError as e:
    st.error(f"❌ Unable to import AI Agent module: {e}")
    st.error("Please ensure main.py file exists and can be imported normally")
    st.stop()

# Import experiment workflow utilities
try:
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'BioLLM'))
    from experiment_workflow import clean_all_results
except ImportError:
    clean_all_results = None  # Function not available

# Page configuration
st.set_page_config(
    page_title="AI Agent Web Interface",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS styles
st.markdown("""
<style>
    .main-header {
        text-align: center;
        color: #1f77b4;
        margin-bottom: 30px;
    }
    .chat-message {
        padding: 10px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .user-message {
        background-color: #e3f2fd;
        border-left: 4px solid #2196f3;
    }
    .assistant-message {
        background-color: #f3e5f5;
        border-left: 4px solid #9c27b0;
    }
    .error-message {
        background-color: #ffebee;
        border-left: 4px solid #f44336;
        color: #d32f2f;
    }
    .success-message {
        background-color: #e8f5e8;
        border-left: 4px solid #4caf50;
        color: #2e7d32;
    }
    .info-message {
        background-color: #fff3e0;
        border-left: 4px solid #ff9800;
        color: #ef6c00;
    }
    .memory-stats {
        background-color: #f5f5f5;
        padding: 15px;
        border-radius: 8px;
        border: 1px solid #ddd;
    }
    .sidebar-section {
        margin-bottom: 20px;
        padding: 15px;
        background-color: #fafafa;
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize Streamlit session state"""
    if 'agent' not in st.session_state:
        st.session_state.agent = None
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    if 'initialized' not in st.session_state:
        st.session_state.initialized = False
    if 'error_count' not in st.session_state:
        st.session_state.error_count = 0
    if 'last_response_time' not in st.session_state:
        st.session_state.last_response_time = None
    if 'is_processing' not in st.session_state:
        st.session_state.is_processing = False
    if 'results_cleaned' not in st.session_state:
        st.session_state.results_cleaned = False
        # Clean results directories on first initialization
        if clean_all_results is not None:
            try:
                clean_all_results()
                st.session_state.results_cleaned = True
                print("✅ Results directories cleaned on startup")
            except Exception as e:
                print(f"⚠️ Could not clean results on startup: {e}")

def create_agent() -> Optional[SimpleAIAgent]:
    """Create AI Agent instance"""
    try:
        agent = SimpleAIAgent()
        return agent
    except Exception as e:
        st.error(f"❌ Failed to create AI Agent: {str(e)}")
        st.error("Please check configuration file and API settings")
        return None

def display_chat_message(role: str, content: str, timestamp: Optional[str] = None):
    """Display chat message"""
    if role == "user":
        st.markdown(f"""
        <div class="chat-message user-message">
            <strong>🧑 User</strong>{f" ({timestamp})" if timestamp else ""}
            <br><br>
            {content}
        </div>
        """, unsafe_allow_html=True)
    elif role == "assistant":
        st.markdown(f"""
        <div class="chat-message assistant-message">
            <strong>🤖 AI Assistant</strong>{f" ({timestamp})" if timestamp else ""}
            <br><br>
            {content}
        </div>
        """, unsafe_allow_html=True)
    elif role == "error":
        st.markdown(f"""
        <div class="chat-message error-message">
            <strong>❌ Error</strong>{f" ({timestamp})" if timestamp else ""}
            <br><br>
            {content}
        </div>
        """, unsafe_allow_html=True)


def main():
    """Main application"""
    
    # Initialize session state
    initialize_session_state()
    
    # Page title
    st.markdown('<h1 class="main-header">🤖 AI Agent Web Interface</h1>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.markdown("## ⚙️ System Control")
        
        # Initialize button
        if st.button("🚀 Initialize/Reinitialize Agent", use_container_width=True):
            with st.spinner("Initializing AI Agent..."):
                agent = create_agent()
                if agent:
                    st.session_state.agent = agent
                    st.session_state.initialized = True
                    st.session_state.chat_history = []
                    st.session_state.error_count = 0
                    st.success("✅ AI Agent initialized successfully!")
                else:
                    st.session_state.initialized = False
                    st.error("❌ AI Agent initialization failed")
        
        # Clear conversation button
        if st.button("🧹 Clear conversation history", use_container_width=True):
            if st.session_state.agent:
                st.session_state.agent.clear_memory()
                st.session_state.chat_history = []
                st.session_state.error_count = 0
                st.success("✅ Conversation history cleared")
            else:
                st.warning("⚠️ Please initialize Agent first")
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Core Table Display Section
        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.markdown("## 📋 Core Table")
        
        if st.session_state.agent:
            # Get current core table content
            core_table_content = st.session_state.agent.get_core_table()
            
            if core_table_content:
                st.markdown("**Current Table Content:**")
                # Display the core table content in a scrollable text area
                st.text_area(
                    "Core Table",
                    value=core_table_content,
                    height=200,
                    disabled=True,
                    key="core_table_display"
                )
                
                # Add download button for the core table
                st.download_button(
                    label="📥 Download Core Table",
                    data=core_table_content,
                    file_name="CoreTable.txt",
                    mime="text/plain",
                    use_container_width=True
                )
            else:
                st.info("No table content available yet. Start a conversation to generate a table.")
        else:
            st.warning("⚠️ Please initialize Agent first")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Main content area
    # Check initialization status
    if not st.session_state.initialized or not st.session_state.agent:
        st.markdown("""
            <div class="info-message">
                <h3>👋 Welcome to AI Agent Web Interface</h3>
                <p>This is a Streamlit-based web application that allows you to interact with AI assistant through web pages.</p>
                <p><strong>Getting started:</strong></p>
                <ol>
                    <li>Click the "🚀 Initialize Agent" button on the left</li>
                    <li>Wait for system initialization to complete</li>
                    <li>Enter your question in the input box below</li>
                    <li>Press Enter or click send button to start conversation</li>
                </ol>
                <p><strong>Features:</strong></p>
                <ul>
                    <li>💬 Intelligent conversation: Natural language communication with AI assistant</li>
                    <li>🧠 Memory function: AI remembers previous conversation content</li>
                    <li>📊 Statistics: Real-time view of conversation statistics and memory status</li>
                    <li>📤 Export function: Can export complete chat history</li>
                    <li>🎨 Beautiful interface: Modern web interface design</li>
                </ul>
            </div>
        """, unsafe_allow_html=True)
    else:
        # Chat interface
        st.markdown("## 💬 Conversation area")
        
        # Display chat history
        chat_container = st.container()
        with chat_container:
            for message in st.session_state.chat_history:
                display_chat_message(
                    message['role'], 
                    message['content'], 
                    message.get('timestamp')
                )
        
        # User input
        st.markdown("---")
        
        # Apply CSS to hide input box when processing
        if st.session_state.is_processing:
            st.markdown("""
            <style>
            .stChatInput, [data-testid="stChatInput"] {
                display: none !important;
                visibility: hidden !important;
            }
            </style>
            """, unsafe_allow_html=True)
        
        # Show input box only when not processing
        if not st.session_state.is_processing:
            user_input = st.chat_input("💭 Please enter your question...")
            
            # Process new user input
            if user_input:
                # Set processing state and store input
                st.session_state.is_processing = True
                st.session_state.new_user_input = user_input
                # Rerun to apply CSS hiding immediately
                st.rerun()
        else:
            # Show processing indicator when processing
            st.info("🤔 AI is processing your request, please wait...")
        
        # Check if we have a new user input to process
        if hasattr(st.session_state, 'new_user_input') and st.session_state.new_user_input:
            # Get the new input
            user_input = st.session_state.new_user_input
            # Clear it immediately
            st.session_state.new_user_input = None
            
            timestamp = datetime.now().strftime("%H:%M:%S")
            
            # Add user message to history
            st.session_state.chat_history.append({
                'role': 'user',
                'content': user_input,
                'timestamp': timestamp
            })
            
            # Display user message
            display_chat_message('user', user_input, timestamp)
            
            # ========================================
            # AGENT ROUTING SYSTEM (Future Extension)
            # ========================================
            # TODO: Implement agent routing logic here
            # 1. Analyze user input for keywords/patterns
            # 2. Check trigger conditions for specialized agents
            # 3. Select agent based on priority and triggers
            # 4. Route to appropriate agent processing
            
            # ========================================
            # BASE AGENT PROCESSING (Current Default)
            # ========================================
            # Agent Type: Basic Q&A Agent
            # Priority: Default (Lowest - fallback for all inputs)
            # Trigger: All user inputs (no specific conditions)
            # Function: General conversation and question answering
            
            # Generate AI response using BASE AGENT
            with st.spinner("🤔 AI is thinking..."):
                try:
                    # ========================================
                    # BASE AGENT LLM CALL
                    # ========================================
                    # This is the core processing of the BASE AGENT
                    # - Uses SimpleAIAgent from main.py
                    # - Includes memory context from conversation history
                    # - Returns general-purpose response
                    # - Can be overridden by specialized agents in future
                    response = st.session_state.agent.chat(user_input)
                    response_timestamp = datetime.now().strftime("%H:%M:%S")
                    
                    # ========================================
                    # BASE AGENT RESPONSE HANDLING
                    # ========================================
                    # Check if response should be displayed (display control interface)
                    if response:  # Non-empty response means display control returned True
                        # Add AI response to history
                        st.session_state.chat_history.append({
                            'role': 'assistant',
                            'content': response,
                            'timestamp': response_timestamp
                        })
                        
                        # Update session state
                        st.session_state.last_response_time = response_timestamp
                        
                        # Display AI response
                        display_chat_message('assistant', response, response_timestamp)
                    else:
                        # Display control interface returned False - skip display
                        # Still update timestamp for processing completion
                        st.session_state.last_response_time = response_timestamp
                        
                        # Optional: Show a message that processing completed but no response to display
                        st.info("🤖 Processing completed. No response to display at this time.")
                    
                    # If response contains error information, increase error count
                    if "❌ Chat error" in response:
                        st.session_state.error_count += 1
                        
                except Exception as e:
                    error_message = f"Error occurred while processing request: {str(e)}"
                    error_timestamp = datetime.now().strftime("%H:%M:%S")
                    
                    # Add error message to history
                    st.session_state.chat_history.append({
                        'role': 'error',
                        'content': error_message,
                        'timestamp': error_timestamp
                    })
                    
                    # Display error message
                    display_chat_message('error', error_message, error_timestamp)
                    
                    st.session_state.error_count += 1
                    
                    # Display detailed error information (expandable)
                    with st.expander("🔍 Detailed error information"):
                        st.code(traceback.format_exc())
            
            # Reset processing state after completion - this will show input box again
            st.session_state.is_processing = False
            
            # Auto scroll to bottom (by rerunning)
            st.rerun()
    

    # Footer information
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; font-size: 0.8em;">
        🤖 AI Agent Web Interface | Built with Streamlit | 
        <a href="https://github.com/streamlit/streamlit" target="_blank">Streamlit Documentation</a>
    </div>
    """, unsafe_allow_html=True)

# ========================================
# AGENT EXTENSION FRAMEWORK (Future Implementation)
# ========================================
# This section will contain the framework for adding specialized agents

# TODO: Implement Agent Base Class
# class BaseAgent:
#     def __init__(self, priority: int, triggers: list, name: str):
#         self.priority = priority  # Higher number = higher priority
#         self.triggers = triggers  # List of trigger conditions
#         self.name = name
#     
#     def should_trigger(self, user_input: str) -> bool:
#         # Check if this agent should handle the input
#         pass
#     
#     def process(self, user_input: str, context: dict) -> str:
#         # Process the input and return response
#         pass

# TODO: Implement Specialized Agents
# class CodeAnalysisAgent(BaseAgent):
#     def __init__(self):
#         super().__init__(
#             priority=10,  # Higher than base agent (priority=0)
#             triggers=["analyze code", "debug", "explain function"],
#             name="Code Analysis Agent"
#         )
#     
#     def should_trigger(self, user_input: str) -> bool:
#         return any(trigger in user_input.lower() for trigger in self.triggers)
#     
#     def process(self, user_input: str, context: dict) -> str:
#         # Specialized code analysis logic
#         pass

# class DataProcessingAgent(BaseAgent):
#     def __init__(self):
#         super().__init__(
#             priority=5,
#             triggers=["process data", "analyze dataset", "visualize"],
#             name="Data Processing Agent"
#         )

# TODO: Implement Agent Router
# class AgentRouter:
#     def __init__(self):
#         self.agents = []
#         self.base_agent = None  # Fallback agent
#     
#     def register_agent(self, agent: BaseAgent):
#         self.agents.append(agent)
#         self.agents.sort(key=lambda x: x.priority, reverse=True)
#     
#     def route(self, user_input: str, context: dict) -> str:
#         # Check agents in priority order
#         for agent in self.agents:
#             if agent.should_trigger(user_input):
#                 return agent.process(user_input, context)
#         
#         # Fallback to base agent
#         return self.base_agent.process(user_input, context)

# ========================================
# CURRENT IMPLEMENTATION STATUS
# ========================================
# - BASE AGENT: ✅ Implemented (SimpleAIAgent from main.py)
# - AGENT ROUTING: ❌ Not implemented (uses base agent for all inputs)
# - SPECIALIZED AGENTS: ❌ Not implemented (framework ready)
# - PRIORITY SYSTEM: ❌ Not implemented (framework ready)
# - TRIGGER CONDITIONS: ❌ Not implemented (framework ready)

if __name__ == "__main__":
    main()
