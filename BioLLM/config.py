import os

# API Configuration
# Model provider selection: "openai" or "qwen"
PROVIDER = "openai"  # Options: "openai", "qwen"

# OpenAI Configuration
# Set OPENAI_API_KEY environment variable or update this value
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "your-openai-api-key-here")
OPENAI_MODEL_NAME = "gpt-5-mini"
OPENAI_EMBEDDING_MODEL_NAME = "text-embedding-3-small"
OPENAI_BASE_URL = "https://api.openai.com/v1"

# Qwen Configuration
# Set QWEN_API_KEY environment variable or update this value
QWEN_API_KEY = os.getenv("QWEN_API_KEY", "your-qwen-api-key-here")
QWEN_MODEL_NAME = "qwen-plus-2025-07-28"
QWEN_EMBEDDING_MODEL_NAME = "text-embedding-v2"  # Qwen embedding model
QWEN_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"

# Auto-select configuration based on PROVIDER
if PROVIDER == "openai":
    API_KEY = OPENAI_API_KEY
    MODEL_NAME = OPENAI_MODEL_NAME
    EMBEDDING_MODEL_NAME = OPENAI_EMBEDDING_MODEL_NAME
    BASE_URL = OPENAI_BASE_URL
elif PROVIDER == "qwen":
    API_KEY = QWEN_API_KEY
    MODEL_NAME = QWEN_MODEL_NAME
    EMBEDDING_MODEL_NAME = QWEN_EMBEDDING_MODEL_NAME
    BASE_URL = QWEN_BASE_URL
else:
    raise ValueError(f"Unsupported provider: {PROVIDER}. Please choose 'openai' or 'qwen'")
