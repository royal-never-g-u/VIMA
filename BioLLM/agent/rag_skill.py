#!/usr/bin/env python3
"""
RAG Skill - Retrieval-Augmented Generation Skill Module

This module provides a reusable RAG (Retrieval-Augmented Generation) skill that can be
integrated into any agent to enhance their responses with knowledge from a local knowledge base.

Features:
- Vector similarity search with diversity filtering
- Automatic citation generation
- Configurable search parameters
- Error handling and fallback mechanisms
- Support for multiple knowledge base types

Usage:
    from BioLLM.agent.rag_skill import RAGSkill
    
    # Initialize RAG skill
    rag_skill = RAGSkill(
        knowledge_base_path="path/to/knowledge_base",
        embedding_model="text-embedding-3-small"
    )
    
    # Enhance user input with knowledge
    enhanced_input = rag_skill.enhance_input(user_input)
    
    # Or get search results directly
    results = rag_skill.search(query, top_k=5)

Author: AI Assistant
Date: 2025-01-27
"""

import os
import warnings
from typing import List, Dict, Any, Optional, Union
from langchain_community.vectorstores import Chroma
from langchain.schema import Document

# Suppress warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", category=ResourceWarning)


class RAGSkill:
    """
    RAG (Retrieval-Augmented Generation) Skill
    
    A reusable skill that provides knowledge base search and enhancement capabilities
    for any agent. This skill can be easily integrated into different agent types
    to provide RAG functionality.
    """
    
    def __init__(self, 
                 knowledge_base_path: Optional[str] = None,
                 embedding_model: str = "text-embedding-3-small",
                 api_key: Optional[str] = None,
                 base_url: Optional[str] = None,
                 max_results: int = 6,
                 max_per_source: int = 3,
                 enable_citations: bool = True,
                 citation_format: str = "KB",
                 enabled: Optional[bool] = None):
        """
        Initialize RAG Skill
        
        Args:
            knowledge_base_path: Path to the knowledge base directory
            embedding_model: Name of the embedding model to use
            api_key: API key for embedding model (if not provided, will try to load from config)
            base_url: Base URL for embedding API (if not provided, will try to load from config)
            max_results: Maximum number of search results to return
            max_per_source: Maximum number of results per source file
            enable_citations: Whether to enable citation generation
            citation_format: Format for citation identifiers (e.g., "KB", "REF", "DOC")
            enabled: Whether RAG functionality is enabled (if None, will try to load from config.RAG_ENABLED)
        """
        # Load enabled status from config if not explicitly provided
        if enabled is None:
            try:
                from BioLLM.config import RAG_ENABLED
                enabled = RAG_ENABLED
            except (ImportError, AttributeError):
                enabled = True  # Default to enabled if config not available
        
        self.knowledge_base_path = knowledge_base_path
        self.embedding_model = embedding_model
        self.max_results = max_results
        self.max_per_source = max_per_source
        self.enable_citations = enable_citations
        self.citation_format = citation_format
        self.enabled = enabled  # Master switch for RAG functionality
        
        # Initialize components
        self.vectorstore = None
        self.embeddings = None
        self.is_initialized = False
        
        # Only initialize if enabled
        if self.enabled:
            # Load configuration
            self._load_configuration(api_key, base_url)
            
            # Initialize knowledge base
            self._initialize_knowledge_base()
        else:
            print("⚠️ RAG functionality is disabled - all RAG calls will be bypassed")
    
    def _load_configuration(self, api_key: Optional[str] = None, base_url: Optional[str] = None):
        """Load configuration from config.py or environment variables"""
        try:
            # Try to load from config.py
            from BioLLM.config import OPENAI_API_KEY, OPENAI_BASE_URL, EMBEDDING_MODEL_NAME
            self.api_key = api_key or OPENAI_API_KEY
            self.base_url = base_url or OPENAI_BASE_URL
            self.embedding_model = EMBEDDING_MODEL_NAME or self.embedding_model
        except ImportError:
            # Fallback to environment variables or provided values
            import os
            self.api_key = api_key or os.getenv('OPENAI_API_KEY', '')
            self.base_url = base_url or os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1')
    
    def _initialize_knowledge_base(self):
        """Initialize knowledge base components"""
        try:
            # Initialize embeddings using unified BioLLM client
            from BioLLM.llm_client import get_embedding_client
            self.embeddings = get_embedding_client(
                api_key=self.api_key,
                base_url=self.base_url,
                model=self.embedding_model
            )
            
            # Determine knowledge base path
            if not self.knowledge_base_path:
                # Try to find default knowledge base path
                possible_paths = [
                    os.path.join(os.path.dirname(__file__), '..', 'knowledge_base'),
                    os.path.join(os.path.dirname(__file__), '..', '..', 'BioLLM', 'knowledge_base'),
                    'BioLLM/knowledge_base',
                    'knowledge_base'
                ]
                
                for path in possible_paths:
                    if os.path.exists(path):
                        self.knowledge_base_path = path
                        break
            
            # Initialize vector store if knowledge base exists
            if self.knowledge_base_path and os.path.exists(self.knowledge_base_path):
                self.vectorstore = Chroma(
                    persist_directory=self.knowledge_base_path,
                    embedding_function=self.embeddings
                )
                self.is_initialized = True
                print(f"✅ RAG Skill initialized successfully")
                print(f"📚 Knowledge base: {self.knowledge_base_path}")
                print(f"🔗 Embedding model: {self.embedding_model}")
            else:
                print(f"⚠️ Knowledge base not found at {self.knowledge_base_path}")
                print("RAG functionality will be disabled")
                self.is_initialized = False
                
        except Exception as e:
            print(f"❌ Failed to initialize RAG Skill: {e}")
            self.is_initialized = False
            self.vectorstore = None
            self.embeddings = None
    
    def is_available(self) -> bool:
        """Check if RAG skill is available and ready to use"""
        if not self.enabled:
            return False
        return self.is_initialized and self.vectorstore is not None
    
    def get_status(self) -> Dict[str, Any]:
        """Get RAG skill status information"""
        status = {
            'enabled': self.enabled,
            'initialized': self.is_initialized,
            'available': self.is_available(),
            'knowledge_base_path': self.knowledge_base_path,
            'embedding_model': self.embedding_model,
            'max_results': self.max_results,
            'max_per_source': self.max_per_source,
            'enable_citations': self.enable_citations,
            'citation_format': self.citation_format
        }
        
        if self.is_available():
            try:
                collection = self.vectorstore._collection
                document_count = collection.count()
                status['document_count'] = document_count
                status['vector_store'] = 'ChromaDB'
            except Exception as e:
                status['error'] = str(e)
        
        return status
    
    def search(self, query: str, top_k: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Search the knowledge base for relevant documents
        
        Args:
            query: Search query
            top_k: Number of results to return (uses default if not specified)
            
        Returns:
            List of search results with diversity filtering applied
        """
        # If RAG is disabled, return empty results without any API calls
        if not self.enabled:
            return []
        
        if not self.is_available():
            return []
        
        if top_k is None:
            top_k = self.max_results
        
        try:
            # Search more documents initially to ensure diversity
            initial_search_count = min(top_k * 3, 20)
            docs = self.vectorstore.similarity_search(query, k=initial_search_count)
            
            # Apply diversity filtering
            results = self._apply_diversity_filter(docs, top_k)
            
            print(f"📚 RAG search: {len(results)} results from {len(set(r['source'] for r in results))} unique sources")
            return results
            
        except Exception as e:
            print(f"❌ Error searching knowledge base: {e}")
            return []
    
    def _apply_diversity_filter(self, docs: List[Document], max_results: int = None, max_per_source: int = None) -> List[Dict[str, Any]]:
        """
        Apply diversity filtering to ensure results come from different sources
        
        Args:
            docs: List of documents from vector search
            max_results: Maximum number of results to return
            max_per_source: Maximum number of results per source file
            
        Returns:
            List of diverse search results
        """
        if max_results is None:
            max_results = self.max_results
        if max_per_source is None:
            max_per_source = self.max_per_source
            
        if not docs:
            return []
        
        # Convert to result dictionaries
        all_results = []
        for doc in docs:
            result = {
                'content': doc.page_content,
                'source': doc.metadata.get('source', 'Unknown'),
                'type': doc.metadata.get('type', 'Unknown'),
                'title': doc.metadata.get('title', 'Unknown')
            }
            all_results.append(result)
        
        # Group by source file
        source_groups = {}
        for result in all_results:
            source = result['source']
            if source not in source_groups:
                source_groups[source] = []
            source_groups[source].append(result)
        
        # Select diverse results
        diverse_results = []
        source_counts = {source: 0 for source in source_groups.keys()}
        
        # First pass: select one result from each source (if available)
        for source, results in source_groups.items():
            if len(diverse_results) >= max_results:
                break
            if source_counts[source] < max_per_source:
                diverse_results.append(results[0])  # Take the first (most relevant) result
                source_counts[source] += 1
        
        # Second pass: fill remaining slots with additional results from different sources
        for source, results in source_groups.items():
            if len(diverse_results) >= max_results:
                break
            if source_counts[source] < max_per_source:
                # Add more results from this source
                remaining_slots = max_results - len(diverse_results)
                available_from_source = min(
                    max_per_source - source_counts[source],
                    len(results) - source_counts[source],
                    remaining_slots
                )
                
                for i in range(1, available_from_source + 1):  # Start from 1 since we already took the first
                    if i < len(results):
                        diverse_results.append(results[i])
                        source_counts[source] += 1
                        if len(diverse_results) >= max_results:
                            break
        
        return diverse_results
    
    def run(self, user_input: str, top_k: Optional[int] = None) -> str:
        """
        Run RAG enhancement on user input (alias for enhance_input)
        
        Args:
            user_input: Original user input
            top_k: Number of search results to use (uses default if not specified)
            
        Returns:
            Enhanced input with knowledge base context and citation instructions
        """
        return self.enhance_input(user_input, top_k)
    
    def enhance_input(self, user_input: str, top_k: Optional[int] = None) -> str:
        """
        Enhance user input with knowledge base search results
        
        Args:
            user_input: Original user input
            top_k: Number of search results to use (uses default if not specified)
            
        Returns:
            Enhanced input with knowledge base context and citation instructions
        """
        # If RAG is disabled, return original input without any API calls
        if not self.enabled:
            return user_input
        
        if not self.is_available():
            return user_input
        
        if top_k is None:
            top_k = self.max_results
        
        try:
            # Search knowledge base
            search_results = self.search(user_input, top_k=top_k)
            
            if not search_results:
                return user_input
            
            # Build context from search results
            context_parts = []
            source_info = []
            
            for i, result in enumerate(search_results, 1):
                source_id = f"{self.citation_format}_{i}"
                content = result['content']
                source = result['source']
                title = result['title']
                doc_type = result['type']
                
                # Add to context
                context_parts.append(f"[{source_id}] {content}")
                
                # Track source info
                source_info.append({
                    'id': source_id,
                    'title': title,
                    'source': source,
                    'type': doc_type
                })
            
            # Create enhanced input
            context = '\n\n'.join(context_parts)
            
            if self.enable_citations:
                citation_instructions = self._create_citation_instructions(source_info)
                enhanced_input = f"""Relevant Knowledge from Local Knowledge Base:
{context}

User Question: {user_input}

{citation_instructions}"""
            else:
                enhanced_input = f"""Relevant Knowledge from Local Knowledge Base:
{context}

User Question: {user_input}"""
            
            return enhanced_input
            
        except Exception as e:
            print(f"⚠️ Warning: Knowledge base enhancement failed: {e}")
            return user_input
    
    def _create_citation_instructions(self, source_info: List[Dict[str, Any]]) -> str:
        """
        Create citation instructions for the LLM
        
        Args:
            source_info: List of source information
            
        Returns:
            Citation instructions string
        """
        if not source_info:
            return ""
        
        instructions = f"""IMPORTANT CITATION INSTRUCTIONS:
When using information from the knowledge base, you MUST cite the sources using the provided identifiers [{self.citation_format}_X].

Available Sources:"""
        
        for source in source_info:
            source_id = source['id']
            title = source['title']
            source_path = source['source']
            doc_type = source['type']
            
            instructions += f"\n[{source_id}] {title}"
            instructions += f"\n   Type: {doc_type}"
            instructions += f"\n   Source: {source_path}"
        
        instructions += f"""

CITATION FORMAT:
- When referencing information, use the format: [source_id]
- Example: "According to [{self.citation_format}_1], FBA is a constraint-based modeling approach..."
- Always include citations for any factual information you use
- At the end of your response, provide a "References" section with full source details

Example response format:
[Your answer with citations like [{self.citation_format}_1] and [{self.citation_format}_2]]

References:
[{self.citation_format}_1] [Title] - [Source path]
[{self.citation_format}_2] [Title] - [Source path]"""
        
        return instructions
    
    def get_search_results_only(self, query: str, top_k: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Get search results without enhancing input (for custom processing)
        
        Args:
            query: Search query
            top_k: Number of results to return
            
        Returns:
            List of search results
        """
        return self.search(query, top_k)
    
    def update_configuration(self, **kwargs):
        """
        Update RAG skill configuration
        
        Args:
            **kwargs: Configuration parameters to update
        """
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
                print(f"✅ Updated {key}: {value}")
            else:
                print(f"⚠️ Unknown configuration parameter: {key}")
    
    def reinitialize(self):
        """Reinitialize the RAG skill (useful after configuration changes)"""
        print("🔄 Reinitializing RAG Skill...")
        self._initialize_knowledge_base()


# Convenience function for quick initialization
def create_rag_skill(knowledge_base_path: Optional[str] = None, **kwargs) -> RAGSkill:
    """
    Convenience function to create a RAG skill instance
    
    Args:
        knowledge_base_path: Path to knowledge base
        **kwargs: Additional configuration parameters
        
    Returns:
        RAGSkill instance
    """
    return RAGSkill(knowledge_base_path=knowledge_base_path, **kwargs)


# Example usage
if __name__ == "__main__":
    # Example usage
    print("🤖 RAG Skill Example")
    print("=" * 50)
    
    # Create RAG skill
    rag_skill = RAGSkill()
    
    # Check status
    status = rag_skill.get_status()
    print(f"Status: {status}")
    
    if rag_skill.is_available():
        # Example search
        results = rag_skill.search("metabolic modeling", top_k=3)
        print(f"Search results: {len(results)} found")
        
        # Example enhancement
        enhanced = rag_skill.enhance_input("What is FBA?")
        print(f"Enhanced input length: {len(enhanced)} characters")
    else:
        print("RAG skill not available")
