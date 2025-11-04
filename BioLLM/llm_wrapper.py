#!/usr/bin/env python3
"""
Custom LLM wrapper to fix LangChain compatibility issues with vLLM
"""

import requests
import json
from typing import List, Dict, Any, Optional
from langchain.schema import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain.callbacks.manager import CallbackManagerForLLMRun

class VLLMWrapper:
    """Custom wrapper for vLLM API to work with LangChain"""

    def __init__(self, base_url: str, model_name: str, api_key: str = "dummy-key"):
        self.base_url = base_url
        self.model_name = model_name
        self.api_key = api_key
        self.headers = {
        "Content-Type": "application/json"
        }
        if api_key != "dummy-key":
            self.headers["Authorization"] = f"Bearer {api_key}"

            def invoke(self, messages: List[BaseMessage], **kwargs) -> Any:
                """Invoke the LLM with messages"""
                try:
                    # Convert LangChain messages to vLLM format
                    formatted_messages = []
                    for message in messages:
                        if isinstance(message, HumanMessage):
                            formatted_messages.append({"role": "user", "content": message.content})
                        elif isinstance(message, AIMessage):
                            formatted_messages.append({"role": "assistant", "content": message.content})
                        elif isinstance(message, SystemMessage):
                            formatted_messages.append({"role": "system", "content": message.content})
                        else:
                            formatted_messages.append({"role": "user", "content": str(message.content)})

                            # Prepare payload
                            payload = {
                            "model": self.model_name,
                            "messages": formatted_messages,
                            "max_tokens": kwargs.get("max_tokens", 1000),
                            "temperature": kwargs.get("temperature", 0.7)
                            }

                            # Make request
                            response = requests.post(
                            f"{self.base_url}/v1/chat/completions",
                            headers=self.headers,
                            json=payload,
                            timeout=30
                            )

                            if response.status_code == 200:
                                result = response.json()
                                content = result["choices"][0]["message"]["content"]

                                # Return a mock response object that mimics LangChain's response
                                class MockResponse:
                                    def __init__(self, content):
                                        self.content = content

                                        return MockResponse(content)
                                else:
                                    raise Exception(f"API call failed: {response.status_code} - {response.text}")

                                except Exception as e:
                                    raise Exception(f"VLLM wrapper error: {str(e)}")

                                    def __call__(self, messages: List[BaseMessage], **kwargs) -> Any:
                                        """Make the wrapper callable"""
                                        return self.invoke(messages, **kwargs)

                                    def create_vllm_llm(base_url: str, model_name: str, api_key: str = "dummy-key"):
                                        """Create a vLLM LLM instance that works with LangChain"""
                                        return VLLMWrapper(base_url, model_name, api_key)

                                    def test_vllm_wrapper():
                                        """Test the vLLM wrapper"""
                                        print("🧪 TestVLLMPackage...")

                                        try:
                                            # Import config
                                            import sys
                                            import os
                                            sys.path.append(os.path.dirname(__file__))

                                            from config import API_KEY, MODEL_NAME, BASE_URL

                                            # Create wrapper
                                            llm = create_vllm_llm(BASE_URL, MODEL_NAME, API_KEY)

                                            # Test with LangChain messages
                                            messages = [HumanMessage(content="Hello! Please respond with 'VLLM wrapper test successful!'")]

                                            response = llm.invoke(messages)
                                            print(f"✅ VLLMPackageTestsuccess: {response.content}")
                                            return True

                                    except Exception as e:
                                        print(f"❌ VLLMPackageTestFailed: {e}")
                                        return False

                                    if __name__ == "__main__":
                                        test_vllm_wrapper()
