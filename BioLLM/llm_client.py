"""
Unified LLM Client for BioLLM

This module provides a unified interface for all LLM calls in the BioLLM project.
All LLM interactions should go through this client instead of directly calling
OpenAI/LangChain APIs.

API Key Configuration:
    - LLM Chat (BioLLMClient): Uses OpenRouter API key (API_KEY from config)
    - Embeddings (BioLLMEmbeddings): Uses OpenAI API key (OPENAI_API_KEY from config)
    
    This separation is necessary because OpenRouter doesn't support embedding API,
    so embeddings must use OpenAI directly.

Usage:
    from BioLLM.llm_client import get_llm_client, get_embedding_client
    
    # Chat completion (uses OpenRouter)
    client = get_llm_client()
    response = client.chat(
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Hello!"}
        ]
    )
    
    # Embeddings (uses OpenAI directly)
    embedding_client = get_embedding_client()
    vectors = embedding_client.embed_documents(["text1", "text2"])
"""

from typing import Optional, List, Dict, Any, Union
import time
from openai import OpenAI


class BioLLMClient:
    """
    Unified LLM client for BioLLM project using OpenRouter.
    
    This client provides a single interface for all LLM chat calls in the project.
    Uses OpenRouter API key (API_KEY from config, which is OPENROUTER_API_KEY when PROVIDER="openrouter").
    
    For embeddings, use BioLLMEmbeddings instead (which uses OpenAI API key).
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = "https://openrouter.ai/api/v1",
        model_name: Optional[str] = None,
        default_headers: Optional[Dict[str, str]] = None,
    ):
        """
        Initialize BioLLM client for chat completions.
        
        Args:
            api_key: OpenRouter API key. If None, loads API_KEY from config (OpenRouter key).
            base_url: API base URL (default: OpenRouter endpoint)
            model_name: Default model name. If None, loads MODEL_NAME from config.
            default_headers: Optional default headers for requests
        """
        # Load from config if not provided (uses OpenRouter API key)
        if api_key is None or model_name is None:
            try:
                from BioLLM.config import API_KEY, MODEL_NAME, BASE_URL
                api_key = api_key or API_KEY  # OpenRouter API key
                model_name = model_name or MODEL_NAME
                base_url = BASE_URL or base_url
            except ImportError:
                raise RuntimeError(
                    "Cannot initialize LLM client: API key and model name must be provided, "
                    "or BioLLM/config.py must be available"
                )
        
        if not api_key:
            raise RuntimeError("OpenRouter API key is required")
        
        if not model_name:
            raise RuntimeError("Model name is required")
        
        self.api_key = api_key
        self.base_url = base_url
        self.model_name = model_name
        
        # Set default headers for OpenRouter attribution (optional)
        self.default_headers = default_headers or {
            "HTTP-Referer": "https://github.com/your-org/biollm",  # Optional: your site URL
            "X-Title": "BioLLM",  # Optional: your app name
        }
        
        # Initialize OpenAI client (works with OpenRouter)
        self.client = OpenAI(
            base_url=self.base_url,
            api_key=self.api_key,
        )
        
        # Rate limiting: minimum 0.1 seconds between API calls
        self.last_call_time = 0.0
        self.min_call_interval = 0.1  # 100ms between calls (10 calls/second max)
    
    def chat(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        extra_headers: Optional[Dict[str, str]] = None,
    ) -> str:
        """
        Send a chat completion request and return the response text.
        
        Args:
            messages: List of message dictionaries with 'role' and 'content' keys
            model: Model name override (defaults to self.model_name)
            temperature: Sampling temperature (default: 0.7)
            max_tokens: Maximum tokens in response (default: model default)
            extra_headers: Additional headers to include in request
        
        Returns:
            Response text content as string
        
        Raises:
            RuntimeError: If the API call fails
        """
        try:
            # Rate limiting: ensure minimum interval between calls
            current_time = time.time()
            time_since_last_call = current_time - self.last_call_time
            if time_since_last_call < self.min_call_interval:
                sleep_time = self.min_call_interval - time_since_last_call
                time.sleep(sleep_time)
            self.last_call_time = time.time()
            
            # Merge headers
            headers = {**self.default_headers}
            if extra_headers:
                headers.update(extra_headers)
            
            # Determine model to use
            model_to_use = model or self.model_name
            
            # Prepare request parameters
            request_params = {
                "model": model_to_use,
                "messages": messages,
                "temperature": temperature,
            }
            
            if max_tokens is not None:
                request_params["max_tokens"] = max_tokens
            
            # Add headers if supported (OpenAI SDK may handle this differently)
            # For now, we'll pass them as extra_headers parameter
            completion = self.client.chat.completions.create(
                **request_params,
                extra_headers=headers if headers else None,
            )
            
            # Extract response content
            if hasattr(completion, 'choices') and len(completion.choices) > 0:
                message = completion.choices[0].message
                if hasattr(message, 'content'):
                    return message.content or ""
                return str(message)
            
            raise RuntimeError("No response content in completion result")
            
        except Exception as e:
            raise RuntimeError(f"LLM API call failed: {str(e)}") from e
    
    def invoke(
        self,
        messages: List[Any],
        **kwargs
    ) -> Any:
        """
        LangChain-compatible invoke method.
        
        This method accepts LangChain message objects and converts them to
        the format expected by chat(), providing compatibility with existing
        LangChain-based code.
        
        Args:
            messages: LangChain message objects or dicts with role/content
            **kwargs: Additional parameters passed to chat()
        
        Returns:
            Response object with 'content' attribute (LangChain-compatible)
        """
        # Convert LangChain messages to dict format if needed
        converted_messages = []
        for msg in messages:
            if hasattr(msg, 'content'):
                # LangChain message object
                role = getattr(msg, 'role', None) or getattr(msg, 'type', 'user')
                # Normalize role names
                if role == 'ai' or role == 'assistant':
                    role = 'assistant'
                elif role == 'human' or role == 'user':
                    role = 'user'
                elif role == 'system':
                    role = 'system'
                else:
                    role = 'user'  # Default fallback
                
                converted_messages.append({
                    "role": role,
                    "content": str(msg.content) if msg.content else ""
                })
            elif isinstance(msg, dict):
                # Already in dict format
                converted_messages.append(msg)
            else:
                # Try to convert to string
                converted_messages.append({
                    "role": "user",
                    "content": str(msg)
                })
        
        # Call chat method
        response_text = self.chat(messages=converted_messages, **kwargs)
        
        # Return LangChain-compatible response object
        class LangChainResponse:
            def __init__(self, content: str):
                self.content = content
            
            def __str__(self):
                return self.content
        
        return LangChainResponse(response_text)
    
    def complete(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        **kwargs
    ) -> str:
        """
        Simple completion interface for text prompts.
        
        Args:
            prompt: User prompt text
            system_prompt: Optional system prompt
            **kwargs: Additional parameters passed to chat()
        
        Returns:
            Response text as string
        """
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        return self.chat(messages=messages, **kwargs)


# Global client instance (lazy initialization)
_global_client: Optional[BioLLMClient] = None


def get_llm_client(
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    model_name: Optional[str] = None,
    force_new: bool = False,
) -> BioLLMClient:
    """
    Get or create the global LLM client instance.
    
    This is the recommended way to get an LLM client in the project.
    It returns a singleton instance by default, ensuring consistent
    configuration across all modules.
    
    Args:
        api_key: Optional API key override
        base_url: Optional base URL override
        model_name: Optional model name override
        force_new: If True, create a new instance instead of using singleton
    
    Returns:
        BioLLMClient instance
    """
    global _global_client
    
    if force_new or _global_client is None:
        _global_client = BioLLMClient(
            api_key=api_key,
            base_url=base_url or "https://openrouter.ai/api/v1",
            model_name=model_name,
        )
    
    return _global_client


def reset_llm_client():
    """
    Reset the global LLM client instance.
    
    Useful for testing or when configuration changes.
    """
    global _global_client
    _global_client = None


class BioLLMEmbeddings:
    """
    Unified embedding client for BioLLM project.
    
    This class provides a LangChain-compatible interface for embeddings,
    using OpenAI's embedding API directly (since OpenRouter doesn't support embeddings).
    
    NOTE: This client ALWAYS uses OpenAI API key from config, ignoring any passed api_key,
    because embedding API is only available through OpenAI, not OpenRouter.
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: str = "text-embedding-3-small",
    ):
        """
        Initialize embedding client.
        
        Args:
            api_key: IGNORED - Always uses OPENAI_API_KEY from config
            base_url: IGNORED - Always uses OPENAI_BASE_URL from config
            model: Embedding model name (default: text-embedding-3-small)
        """
        # ALWAYS load from config for embeddings (OpenRouter doesn't support embeddings)
        try:
            from BioLLM.config import OPENAI_API_KEY, OPENAI_BASE_URL, EMBEDDING_MODEL_NAME
            api_key = OPENAI_API_KEY  # Always use OpenAI key, ignore passed value
            base_url = OPENAI_BASE_URL  # Always use OpenAI URL
            model = EMBEDDING_MODEL_NAME or model
        except ImportError:
            raise RuntimeError(
                "Cannot initialize embedding client: BioLLM/config.py must be available "
                "with OPENAI_API_KEY configured"
            )
        
        if not api_key:
            raise RuntimeError("OpenAI API key (OPENAI_API_KEY in config.py) is required for embeddings")
        
        self.api_key = api_key
        self.base_url = base_url or "https://api.openai.com/v1"
        self.model = model
        
        # Initialize OpenAI client for embeddings
        self.client = OpenAI(
            base_url=self.base_url,
            api_key=self.api_key,
        )
        
        # Rate limiting
        self.last_call_time = 0.0
        self.min_call_interval = 0.1
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """
        Embed a list of documents.
        
        Args:
            texts: List of text strings to embed
        
        Returns:
            List of embedding vectors
        """
        if not texts:
            return []
        
        try:
            # Rate limiting
            current_time = time.time()
            time_since_last_call = current_time - self.last_call_time
            if time_since_last_call < self.min_call_interval:
                time.sleep(self.min_call_interval - time_since_last_call)
            self.last_call_time = time.time()
            
            response = self.client.embeddings.create(
                model=self.model,
                input=texts,
            )
            
            return [data.embedding for data in response.data]
            
        except Exception as e:
            raise RuntimeError(f"Embedding API call failed: {str(e)}") from e
    
    def embed_query(self, text: str) -> List[float]:
        """
        Embed a single query text.
        
        Args:
            text: Text string to embed
        
        Returns:
            Embedding vector
        """
        embeddings = self.embed_documents([text])
        return embeddings[0] if embeddings else []


# Global embedding client instance (lazy initialization)
_global_embedding_client: Optional[BioLLMEmbeddings] = None


def get_embedding_client(
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    model: Optional[str] = None,
    force_new: bool = False,
) -> BioLLMEmbeddings:
    """
    Get or create the global embedding client instance.
    
    Args:
        api_key: Optional API key override
        base_url: Optional base URL override
        model: Optional model name override
        force_new: If True, create a new instance instead of using singleton
    
    Returns:
        BioLLMEmbeddings instance
    """
    global _global_embedding_client
    
    if force_new or _global_embedding_client is None:
        _global_embedding_client = BioLLMEmbeddings(
            api_key=api_key,
            base_url=base_url,
            model=model or "text-embedding-3-small",
        )
    
    return _global_embedding_client


def reset_embedding_client():
    """
    Reset the global embedding client instance.
    """
    global _global_embedding_client
    _global_embedding_client = None


__all__ = [
    "BioLLMClient", 
    "get_llm_client", 
    "reset_llm_client",
    "BioLLMEmbeddings",
    "get_embedding_client",
    "reset_embedding_client",
]

