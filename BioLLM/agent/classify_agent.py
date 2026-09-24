#!/usr/bin/env python3
"""
Classify Agent - Determines which Judge Prompt type matches the conversation content
"""

import os
import sys
from typing import Dict, Any, Optional, List
from pathlib import Path

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from .base import BaseAgent
from langchain.chat_models import init_chat_model
from langchain.schema import HumanMessage, SystemMessage
from config import API_KEY, BASE_URL, MODEL_NAME

try:
    from common_types import JUDGE_PROMPT_TYPES, get_judge_prompt_file_path, is_valid_judge_id
except ImportError:
    # Fallback definitions
    JUDGE_PROMPT_TYPES = {
        1: "Analyse",
        2: "Download", 
        3: "Experiment"
    }
    
    def get_judge_prompt_file_path(judge_id: int, base_path: str = "Agent Prompts/Judge Prompts") -> str:
        judge_type = JUDGE_PROMPT_TYPES.get(judge_id)
        if judge_type:
            return f"{base_path}/{judge_type}.txt"
        return ""
    
    def is_valid_judge_id(judge_id: int) -> bool:
        return judge_id in JUDGE_PROMPT_TYPES


class ClassifyAgent(BaseAgent):
    """
    Agent for classifying conversation content to match Judge Prompt types
    """
    
    def __init__(self):
        """Initialize the Classify Agent"""
        super().__init__()
        
        # Initialize unified LLM client
        from BioLLM.llm_client import get_llm_client
        self.llm = get_llm_client(
            api_key=API_KEY,
            base_url=BASE_URL,
            model_name=MODEL_NAME,
            force_new=True  # Create separate instance for this agent
        )
        
        # Load system prompt from file
        self.system_prompt = self._load_system_prompt()
        
        # Load Judge Prompt contents for reference
        self.judge_prompt_contents = self._load_judge_prompt_contents()
    
    def _load_system_prompt(self) -> str:
        """Load system prompt template and dynamically insert Judge Prompt contents"""
        prompt_path = os.path.join(
            os.path.dirname(__file__), 
            '../Agent Prompts/System Prompts/Classify Prompt.txt'
        )
        
        try:
            with open(prompt_path, 'r', encoding='utf-8') as f:
                template = f.read().strip()
                # Generate dynamic prompt with Judge Prompt contents
                return self._generate_dynamic_prompt(template)
        except FileNotFoundError:
            print(f"Warning: Classify Prompt file not found at {prompt_path}")
            return self._get_default_system_prompt()
    
    def _generate_dynamic_prompt(self, template: str) -> str:
        """Generate dynamic system prompt by inserting Judge Prompt contents"""
        # Load individual Judge Prompt contents
        analyse_examples = self._load_judge_prompt_examples(1)  # Analyse
        download_examples = self._load_judge_prompt_examples(2)  # Download
        experiment_examples = self._load_judge_prompt_examples(3)  # Experiment
        
        # Replace individual placeholders
        dynamic_prompt = template
        
        # Replace Analyse examples
        if "[ANALYSE_EXAMPLES_PLACEHOLDER]" in dynamic_prompt:
            dynamic_prompt = dynamic_prompt.replace("[ANALYSE_EXAMPLES_PLACEHOLDER]", analyse_examples)
        
        # Replace Download examples
        if "[DOWNLOAD_EXAMPLES_PLACEHOLDER]" in dynamic_prompt:
            dynamic_prompt = dynamic_prompt.replace("[DOWNLOAD_EXAMPLES_PLACEHOLDER]", download_examples)
        
        # Replace Experiment examples
        if "[EXPERIMENT_EXAMPLES_PLACEHOLDER]" in dynamic_prompt:
            dynamic_prompt = dynamic_prompt.replace("[EXPERIMENT_EXAMPLES_PLACEHOLDER]", experiment_examples)
        
        # Fallback for legacy format
        if "[EXAMPLES_PLACEHOLDER]" in dynamic_prompt:
            # Generate combined examples for legacy format
            judge_examples = self._generate_judge_examples()
            dynamic_prompt = dynamic_prompt.replace("[EXAMPLES_PLACEHOLDER]", judge_examples)
        
        return dynamic_prompt
    
    def _load_judge_prompt_examples(self, judge_id: int) -> str:
        """Load examples from a specific Judge Prompt file"""
        judge_type = JUDGE_PROMPT_TYPES.get(judge_id)
        if not judge_type:
            return ""
        
        file_path = os.path.join(
            os.path.dirname(__file__), 
            f'../Agent Prompts/Judge Prompts/{judge_type}.txt'
        )
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                if content:
                    # Split content by lines and format as examples
                    lines = [line.strip() for line in content.split('\n') if line.strip()]
                    examples = []
                    for line in lines:
                        examples.append(f'- "{line}"')
                    return '\n'.join(examples)
                else:
                    # Use default examples if file is empty
                    return self._get_default_examples_for_type(judge_id)
        except FileNotFoundError:
            print(f"Warning: Judge Prompt file not found: {file_path}")
            # Use default examples
            return self._get_default_examples_for_type(judge_id)
    
    def _get_default_examples_for_type(self, judge_id: int) -> str:
        """Get default examples for a specific judge type as formatted string"""
        default_examples = {
            1: [  # Analyse
                '- "Can you help me understand this metabolic model?"',
                '- "What do these FBA results mean?"',
                '- "I need to interpret the gene knockout analysis"'
            ],
            2: [  # Download
                '- "Where can I get the E. coli model?"',
                '- "I need to download the BiGG database"',
                '- "Can you help me fetch the latest model files?"'
            ],
            3: [  # Experiment
                '- "Let\'s run the flux balance analysis"',
                '- "Start the gene deletion experiment"',
                '- "Execute the pathway optimization"'
            ]
        }
        return '\n'.join(default_examples.get(judge_id, []))
    
    def _generate_judge_examples(self) -> str:
        """Generate examples section from Judge Prompt files"""
        examples = ["## Examples:"]
        
        for judge_id in sorted(JUDGE_PROMPT_TYPES.keys()):
            judge_type = JUDGE_PROMPT_TYPES[judge_id]
            file_path = os.path.join(
                os.path.dirname(__file__), 
                f'../Agent Prompts/Judge Prompts/{judge_type}.txt'
            )
            
            examples.append(f"\n**{judge_type} Type (Return {judge_id}):**")
            
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    if content:
                        # Split content by lines and use as examples
                        lines = [line.strip() for line in content.split('\n') if line.strip()]
                        for line in lines:
                            examples.append(f'- "{line}"')
                    else:
                        # Use default examples if file is empty
                        default_examples = self._get_default_examples(judge_id)
                        examples.extend(default_examples)
            except FileNotFoundError:
                print(f"Warning: Judge Prompt file not found: {file_path}")
                # Use default examples
                default_examples = self._get_default_examples(judge_id)
                examples.extend(default_examples)
        
        # Add no match examples
        examples.append(f"\n**No Match (Return 0):**")
        examples.extend([
            '- "What\'s the weather like?"',
            '- "How are you doing today?"',
            '- "Tell me a joke"'
        ])
        
        return '\n'.join(examples)
    
    def _get_default_examples(self, judge_id: int) -> List[str]:
        """Get default examples for a specific judge type"""
        default_examples = {
            1: [  # Analyse
                '- "Can you help me understand this metabolic model?"',
                '- "What do these FBA results mean?"',
                '- "I need to interpret the gene knockout analysis"'
            ],
            2: [  # Download
                '- "Where can I get the E. coli model?"',
                '- "I need to download the BiGG database"',
                '- "Can you help me fetch the latest model files?"'
            ],
            3: [  # Experiment
                '- "Let\'s run the flux balance analysis"',
                '- "Start the gene deletion experiment"',
                '- "Execute the pathway optimization"'
            ]
        }
        return default_examples.get(judge_id, [])
    
    def _load_judge_prompt_contents(self) -> Dict[int, str]:
        """Load contents of Judge Prompt files for reference"""
        contents = {}
        
        for judge_id in JUDGE_PROMPT_TYPES.keys():
            file_path = os.path.join(
                os.path.dirname(__file__), 
                f'../Agent Prompts/Judge Prompts/{JUDGE_PROMPT_TYPES[judge_id]}.txt'
            )
            
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    contents[judge_id] = content if content else f"Empty {JUDGE_PROMPT_TYPES[judge_id]} prompt"
            except FileNotFoundError:
                contents[judge_id] = f"Missing {JUDGE_PROMPT_TYPES[judge_id]} prompt file"
        
        return contents
    
    def _get_default_system_prompt(self) -> str:
        """Get default system prompt if file is not available"""
        return """You are a conversation classifier agent. Your task is to analyze conversation content and determine which Judge Prompt type it semantically matches.

Available Judge Prompt Types:
1. Analyse - Related to data analysis, model analysis, computational analysis
2. Download - Related to downloading files, models, data, or resources  
3. Experiment - Related to running experiments, executing analysis, performing tests

Your task:
1. Analyze the conversation content and context provided
2. Determine if the conversation semantically matches any of the Judge Prompt types
3. Return ONLY the corresponding integer (1, 2, or 3) if there's a match
4. Return 0 if no semantic match is found

Guidelines:
- Focus on the semantic meaning and intent, not just keywords
- Consider the overall context of the conversation
- Be precise in your classification
- When in doubt, return 0

Response format: Return ONLY a single integer (0, 1, 2, or 3) - no other text."""
    
    def _load_judge_prompt_contents(self) -> Dict[int, str]:
        """Load contents of Judge Prompt files for reference"""
        contents = {}
        
        for judge_id in JUDGE_PROMPT_TYPES.keys():
            file_path = os.path.join(
                os.path.dirname(__file__), 
                f'../Agent Prompts/Judge Prompts/{JUDGE_PROMPT_TYPES[judge_id]}.txt'
            )
            
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    contents[judge_id] = content if content else f"Empty {JUDGE_PROMPT_TYPES[judge_id]} prompt"
            except FileNotFoundError:
                contents[judge_id] = f"Missing {JUDGE_PROMPT_TYPES[judge_id]} prompt file"
        
        return contents
    
    def classify_conversation(self, conversation: str, context: str = "") -> int:
        """
        Classify conversation content to determine matching Judge Prompt type
        
        Args:
            conversation (str): The conversation content to classify
            context (str): Additional context for the conversation
            
        Returns:
            int: Judge Prompt type ID (1-3) if match found, 0 if no match
        """
        try:
            # Prepare the input for LLM
            full_input = self._prepare_input(conversation, context)
            
            # Call LLM for classification
            result = self._call_llm(full_input)
            
            # Parse and validate result
            return self._parse_result(result)
            
        except Exception as e:
            print(f"Error in classify_conversation: {e}")
            return 0
    
    def _prepare_input(self, conversation: str, context: str = "") -> str:
        """Prepare input text for LLM classification"""
        input_parts = []
        
        if context:
            input_parts.append(f"Context: {context}")
        
        input_parts.append(f"Conversation: {conversation}")
        
        # Add reference information about Judge Prompt types
        input_parts.append("\nReference Information:")
        for judge_id, judge_type in JUDGE_PROMPT_TYPES.items():
            content = self.judge_prompt_contents.get(judge_id, "No content available")
            input_parts.append(f"{judge_id}. {judge_type}: {content}")
        
        return "\n\n".join(input_parts)
    
    def _call_llm(self, input_text: str) -> str:
        """Call LLM for classification"""
        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=input_text)
        ]
        
        response = self.llm.invoke(messages)
        return response.content.strip() if hasattr(response, 'content') else str(response).strip()
    
    def _parse_result(self, llm_result: str) -> int:
        """Parse LLM result and validate it"""
        try:
            # Extract integer from response
            result = int(llm_result.strip())
            
            # Validate result is in expected range
            if result == 0 or is_valid_judge_id(result):
                return result
            else:
                print(f"Warning: Invalid result {result} from LLM, returning 0")
                return 0
                
        except ValueError:
            print(f"Warning: Could not parse LLM result '{llm_result}', returning 0")
            return 0
    
    def get_classification_with_details(self, conversation: str, context: str = "") -> Dict[str, Any]:
        """
        Get detailed classification result
        
        Args:
            conversation (str): The conversation content to classify
            context (str): Additional context for the conversation
            
        Returns:
            Dict containing classification result and details
        """
        classification = self.classify_conversation(conversation, context)
        
        result = {
            'classification': classification,
            'judge_type': JUDGE_PROMPT_TYPES.get(classification, "No match"),
            'is_match': classification > 0,
            'conversation': conversation,
            'context': context
        }
        
        if classification > 0:
            result['file_path'] = get_judge_prompt_file_path(classification)
        
        return result
    
    def get_available_types(self) -> Dict[int, str]:
        """Get all available Judge Prompt types"""
        return JUDGE_PROMPT_TYPES.copy()
    
    def get_confidence_threshold(self) -> float:
        """
        Get confidence threshold for classification
        
        Returns:
            float: Confidence threshold (default 0.7)
        """
        # Return default confidence threshold
        return 0.7


# Global instance
classify_agent = ClassifyAgent()

def get_classify_agent() -> ClassifyAgent:
    """Get the global classify agent instance"""
    return classify_agent

def classify_conversation_content(conversation: str, context: str = "") -> int:
    """
    Convenience function to classify conversation content
    
    Args:
        conversation (str): The conversation content to classify
        context (str): Additional context for the conversation
        
    Returns:
        int: Judge Prompt type ID (1-3) if match found, 0 if no match
    """
    return classify_agent.classify_conversation(conversation, context)

def get_detailed_classification(conversation: str, context: str = "") -> Dict[str, Any]:
    """
    Convenience function to get detailed classification result
    
    Args:
        conversation (str): The conversation content to classify
        context (str): Additional context for the conversation
        
    Returns:
        Dict containing classification result and details
    """
    return classify_agent.get_classification_with_details(conversation, context)


# Test function
if __name__ == "__main__":
    print("=== Classify Agent Test ===")
    
    # Test cases
    test_cases = [
        {
            'conversation': "Can you help me analyze the metabolic model?",
            'context': "User is working with biological data",
            'expected': 1  # Analyse
        },
        {
            'conversation': "I need to download the E. coli model",
            'context': "User wants to get model files",
            'expected': 2  # Download
        },
        {
            'conversation': "Let's run the FBA experiment now",
            'context': "User is ready to execute analysis",
            'expected': 3  # Experiment
        },
        {
            'conversation': "What's the weather like today?",
            'context': "General conversation",
            'expected': 0  # No match
        }
    ]
    
    agent = get_classify_agent()
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n--- Test Case {i} ---")
        print(f"Conversation: {test_case['conversation']}")
        print(f"Context: {test_case['context']}")
        print(f"Expected: {test_case['expected']}")
        
        result = agent.get_classification_with_details(
            test_case['conversation'], 
            test_case['context']
        )
        
        print(f"Result: {result['classification']}")
        print(f"Judge Type: {result['judge_type']}")
        print(f"Is Match: {result['is_match']}")
        
        if result['classification'] == test_case['expected']:
            print("✅ Test PASSED")
        else:
            print("❌ Test FAILED")
