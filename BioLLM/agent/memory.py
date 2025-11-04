"""
Simple Memory System for BioLLM Agent
Handles conversation history and context management
Based on the original SimpleMemory class from main.py
"""

from typing import List, Dict, Any, Optional


class SimpleMemory:
    """
    Simple memory system for maintaining conversation history
    Provides functionality to store, retrieve, and format conversation context
    """
    
    def __init__(self):
        """Initialize empty conversation history"""
        self.history: List[Dict[str, str]] = []
    
    def add(self, user_input: str, ai_output: str) -> None:
        """
        Add a conversation record to history
        
        Args:
            user_input: The user's input message
            ai_output: The AI's response message
        """
        self.history.append({
            "user": user_input, 
            "ai": ai_output
        })
    
    def get_history(self) -> List[Dict[str, str]]:
        """
        Get complete conversation history
        
        Returns:
            List of conversation records with 'user' and 'ai' keys
        """
        return self.history
    
    def get_recent_history(self, num_messages: int = 5) -> List[Dict[str, str]]:
        """
        Get recent conversation history
        
        Args:
            num_messages: Number of recent messages to retrieve
            
        Returns:
            List of recent conversation records
        """
        if len(self.history) > num_messages:
            return self.history[-num_messages:]
        return self.history
    
    def clear_history(self) -> None:
        """Clear all conversation history"""
        self.history = []
    
    def format_history_for_context(self, num_messages: int = 3) -> str:
        """
        Format conversation history into a context string for LLM
        
        Args:
            num_messages: Number of recent messages to include in context
            
        Returns:
            Formatted string containing recent conversation history
        """
        recent_history = self.get_recent_history(num_messages)
        if not recent_history:
            return ""
        
        context = "\nRecent conversation history:\n"
        for entry in recent_history:
            context += f"User: {entry['user']}\n"
            context += f"AI: {entry['ai']}\n\n"
        
        return context
    
    def get_conversation_count(self) -> int:
        """
        Get total number of conversation turns
        
        Returns:
            Number of conversation records
        """
        return len(self.history)
    
    def has_history(self) -> bool:
        """
        Check if there is any conversation history
        
        Returns:
            True if history exists, False otherwise
        """
        return len(self.history) > 0
