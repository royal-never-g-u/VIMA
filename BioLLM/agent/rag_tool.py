"""
RAG Tool - Compatibility wrapper for RAGSkill
This module provides backward compatibility by aliasing RAGTool to RAGSkill
"""

from BioLLM.agent.rag_skill import RAGSkill

# RAGTool is now an alias for RAGSkill
RAGTool = RAGSkill

# For backward compatibility with code that instantiates RAGTool without arguments
class RAGToolCompat:
    """Compatibility wrapper that handles RAGTool() without arguments"""
    def __init__(self, **kwargs):
        try:
            # Try to initialize with default knowledge base
            import os
            from BioLLM.config import API_KEY
            
            if 'knowledge_base_path' not in kwargs:
                # Default to project knowledge_base
                default_kb_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "knowledge_base")
                if os.path.exists(default_kb_path):
                    kwargs['knowledge_base_path'] = default_kb_path
            
            if 'api_key' not in kwargs and API_KEY:
                kwargs['api_key'] = API_KEY
            
            # Initialize RAGSkill
            self._skill = RAGSkill(**kwargs)
            self.is_initialized = True
        except Exception as e:
            print(f"⚠️  RAGTool initialization failed: {e}, using stub mode")
            self._skill = None
            self.is_initialized = False
    
    def __call__(self, *args, **kwargs):
        if self._skill:
            return self._skill(*args, **kwargs)
        return ""
    
    def run(self, *args, **kwargs):
        if self._skill:
            return self._skill.run(*args, **kwargs) if hasattr(self._skill, 'run') else ""
        return ""
    
    def search(self, *args, **kwargs):
        if self._skill:
            return self._skill.search(*args, **kwargs)
        return []
    
    def is_available(self):
        return self._skill.is_available() if self._skill else False
    
    def enhance_input(self, *args, **kwargs):
        if self._skill:
            return self._skill.enhance_input(*args, **kwargs)
        return args[0] if args else ""
    
    def get_saved_biosimulation_models(self):
        # This method might be from old RAGTool - provide stub
        return []
