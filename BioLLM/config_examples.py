# BioLLM Agentsystem - LLMConfigurationexample
# copyConfiguration config.py 

# =============================================================================
# Configuration1: OpenAIservice (default)
# =============================================================================
OPENAI_CONFIG = """
# API Configuration
PROVIDER = "openai"

# OpenAI Configuration
OPENAI_API_KEY = "your-openai-api-key-here"
OPENAI_MODEL_NAME = "gpt-4"
OPENAI_EMBEDDING_MODEL_NAME = "text-embedding-3-small"
OPENAI_BASE_URL = "https://api.openai.com/v1""""

# =============================================================================
# Configuration2: DashScope (Qwen)
# =============================================================================
QWEN_CONFIG = """
# API Configuration
PROVIDER = "qwen"

# Qwen Configuration
QWEN_API_KEY = "your-dashscope-api-key-here"
QWEN_MODEL_NAME = "qwen-plus-2025-07-28"
QWEN_EMBEDDING_MODEL_NAME = "text-embedding-v2"
QWEN_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1""""

# =============================================================================
# Configuration3: vLLMlocal
# =============================================================================
VLLM_CONFIG = """
# API Configuration
PROVIDER = "vllm"

# vLLM localConfiguration
VLLM_API_KEY = "dummy-key" # vLLMlocalservicenotneedTrueAPI Key
VLLM_MODEL_NAME = "qwen2.5-1.5b" # vLLMserviceserved-model-name
VLLM_EMBEDDING_MODEL_NAME = "text-embedding-3-small" # useOpenAI embedding
VLLM_BASE_URL = "http://100.86.45.33:8005" # vLLMserviceaddress
"""

# =============================================================================
# Configuration4: vLLM DeepSeekModel
# =============================================================================
VLLM_DEEPSEEK_CONFIG = """
# API Configuration
PROVIDER = "vllm_deepseek"

# vLLM DeepSeekModelConfiguration
VLLM_DEEPSEEK_API_KEY = "dummy-key" # vLLMlocalservicenotneedTrueAPI Key
VLLM_DEEPSEEK_MODEL_NAME = "deepseek-ai/DeepSeek-V3.1" # DeepSeekModelName
VLLM_DEEPSEEK_EMBEDDING_MODEL_NAME = "text-embedding-3-small" # useOpenAI embedding
VLLM_DEEPSEEK_BASE_URL = "http://100.86.45.33:8000" # DeepSeekModelserviceaddress
"""

# =============================================================================
# Configuration5: customvLLMservice
# =============================================================================
CUSTOM_VLLM_CONFIG = """
# API Configuration
PROVIDER = "vllm"

# customvLLMConfiguration
VLLM_API_KEY = "dummy-key"
VLLM_MODEL_NAME = "your-model-name" # replaceforModelName
VLLM_EMBEDDING_MODEL_NAME = "text-embedding-3-small"
VLLM_BASE_URL = "http://your-server:port" # replaceforserviceaddress
"""

# =============================================================================
# usedescription
# =============================================================================
USAGE_INSTRUCTIONS = """
usedescription:
1. selectConfiguration
2. copyConfigurationcontent BioLLM/config.py File
3. Based onmodifyAPI Keyandserviceaddress
4. agentsystem

supportLLMservice:
- OpenAI: OpenAI API
- Qwen: DashScopeservice
- vLLM: localvLLMservice (QwenModel)
- vLLM DeepSeek: localvLLMservice (DeepSeekModel)

performance:
- OpenAI: , functionalityfull, has
- Qwen: , support
- vLLM: , safe, 
- vLLM DeepSeek: , safe, , 
"""

