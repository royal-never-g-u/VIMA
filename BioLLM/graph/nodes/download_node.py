"""
Download Node for BioLLM Agent System
Handles model download requests from BiGG database
Executes only when Classify Node determines high-confidence download intent
"""

import os
import sys
from typing import Dict, Any, Optional

# Add project root to path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(current_dir))
sys.path.insert(0, project_root)

from agent.download_tool import DownloadTool
from graph.state import AgentState, add_processing_step, add_error, add_warning


class DownloadNode:
    """
    Download Node - Handles biological model download requests
    
    This node executes when the Classify Node determines that the user input
    is a download request with sufficient confidence. It:
    1. Processes the download request using DownloadTool
    2. Attempts to download the requested model from BiGG database
    3. Provides feedback on download success/failure
    4. Updates state with download results
    """
    
    def __init__(self):
        """
        Initialize Download Node with DownloadTool
        """
        # Initialize the download tool
        self.download_tool = DownloadTool()
        
        print("✅ Download Node initialized")
        print(f"🌐 BiGG base URL: {self.download_tool.base_url}")
        print(f"📋 Available models: {len(self.download_tool.get_valid_models())}")
    
    def _format_download_success_response(self, download_result: Dict[str, Any], original_response: str) -> str:
        """
        Format successful download response for user
        
        Args:
            download_result: Results from download operation
            original_response: Original Simple Agent response
            
        Returns:
            Formatted response combining original response with download success
        """
        model_name = download_result.get('model_name', 'Unknown')
        file_size = download_result.get('file_size', 0)
        filepath = download_result.get('file_path', '')
        
        # Format file size
        size_str = f"{file_size / 1024:.1f} KB" if file_size > 0 else "Unknown size"
        
        download_summary = f"""
🎉 **Download Successful!**

✅ **Model**: {model_name}
📁 **File**: {os.path.basename(filepath) if filepath else 'Unknown'}
📊 **Size**: {size_str}
📍 **Location**: {filepath if filepath else 'Download directory'}

The model has been successfully downloaded and is ready for use in your metabolic analysis."""
        
        # Combine original response with download summary
        if original_response and not original_response.isspace():
            return f"{original_response}\n\n---\n{download_summary}"
        else:
            return download_summary
    
    def _format_download_failure_response(self, download_result: Dict[str, Any], original_response: str) -> str:
        """
        Format failed download response for user
        
        Args:
            download_result: Results from download operation
            original_response: Original Simple Agent response
            
        Returns:
            Formatted response combining original response with download failure info
        """
        error_type = download_result.get('error', 'unknown_error')
        error_message = download_result.get('message', 'Download failed for unknown reason')
        
        # Handle different error types
        if error_type == 'model_not_found':
            suggestions = download_result.get('suggestions', [])
            valid_models = download_result.get('valid_models', [])
            
            failure_summary = f"""
❌ **Download Failed - Model Not Found**

{error_message}

💡 **Available Models** (showing first 10):
{chr(10).join(f"  • {model}" for model in valid_models[:10])}

🔍 **Try**: Use one of the exact model names listed above."""
            
            if suggestions:
                failure_summary += f"""

🤔 **Did you mean**:
{chr(10).join(f"  • {suggestion}" for suggestion in suggestions[:5])}"""
                
        elif error_type == 'invalid_model':
            identified_model = download_result.get('identified_model', 'Unknown')
            valid_models = download_result.get('valid_models', [])
            
            failure_summary = f"""
❌ **Download Failed - Invalid Model**

The model "{identified_model}" is not available for download.

💡 **Available Models** (showing first 10):
{chr(10).join(f"  • {model}" for model in valid_models[:10])}"""
            
        else:
            # Generic error
            failure_summary = f"""
❌ **Download Failed**

{error_message}

🔧 **Troubleshooting**:
  • Check your internet connection
  • Verify the model name is correct
  • Try again in a few moments"""
        
        # Combine original response with failure summary
        if original_response and not original_response.isspace():
            return f"{original_response}\n\n---\n{failure_summary}"
        else:
            return failure_summary
    
    def _should_execute_download(self, state: AgentState) -> bool:
        """
        Determine if download should be executed based on state
        
        Args:
            state: Current agent state
            
        Returns:
            True if download should proceed, False otherwise
        """
        # Check if we're routed to download
        if state.get("next_node") != "download":
            print("ℹ️ Download Node: Not routed to download")
            return False
        
        # Check if we have classification results indicating download
        classification_result = state.get("classification_result", {})
        classification = classification_result.get("classification", 0)
        
        # Check if classification is download (2)
        if classification != 2:
            print(f"ℹ️ Download Node: Classification is {classification}, not download (2)")
            return False
        
        # Check if we have user input to process
        if not state.get("user_input"):
            print("ℹ️ Download Node: No user input to process")
            return False
        
        print("✅ Download Node: All conditions met for download execution")
        return True
    
    
    def __call__(self, state: AgentState) -> AgentState:
        """
        Execute Download Node processing
        
        This method:
        1. Validates that download should proceed
        2. Processes the download request
        3. Updates the final response with download results
        4. Handles both success and failure cases
        
        Args:
            state: Current agent state with classification results
            
        Returns:
            Updated agent state with download results and final response
        """
        try:
            # Step 1: Validate download execution conditions
            if not self._should_execute_download(state):
                print("ℹ️ Download Node: Conditions not met for download execution")
                state["next_node"] = "end"
                return state
            
            user_input = state["user_input"]
            original_response = state.get("llm_response", "")
            
            print(f"⬇️ Download Node processing: '{user_input[:100]}...'")
            
            # Step 2: Process download request
            print("🔄 Processing download request...")
            
            # Always use CoreTable to get model name (correct approach)
            print("🤖 Using CoreTable to get model name (as per requirements)...")
            download_result = self.download_tool.download_model_from_core_table()
            
            # Step 3: Update state with download results
            state["download_result"] = download_result
            
            # Step 4: Format final response based on download outcome
            if download_result.get("success", False):
                print("✅ Download successful")
                final_response = self._format_download_success_response(download_result, original_response)
                state["processing_steps"].append(f"DownloadNode: Successfully downloaded {download_result.get('model_name', 'model')}")
                
            else:
                print("❌ Download failed")
                final_response = self._format_download_failure_response(download_result, original_response)
                error_msg = download_result.get('message', 'Download failed')
                state["processing_steps"].append(f"DownloadNode: Download failed - {error_msg}")
                
                # Add warning for failed download
                add_warning(state, f"Download failed: {error_msg}", "DownloadNode")
            
            # Step 5: Set final response and complete processing
            state["final_response"] = final_response
            state["next_node"] = "end"  # Complete processing
            
            # Step 6: Add response metadata
            state["response_metadata"] = {
                "download_attempted": True,
                "download_successful": download_result.get("success", False),
                "model_name": download_result.get("model_name"),
                "download_tool_used": True
            }
            
            print("✅ Download Node processing complete")
            
            return state
            
        except Exception as e:
            error_msg = f"Error in Download Node: {str(e)}"
            print(f"❌ {error_msg}")
            
            # Set error response
            original_response = state.get("llm_response", "")
            error_response = f"{original_response}\n\n---\n❌ **Download Error**\n\nAn unexpected error occurred during download: {str(e)}"
            
            state["final_response"] = error_response
            state["next_node"] = "end"
            
            return add_error(state, error_msg, "DownloadNode")
    
    def get_available_models(self) -> Dict[str, Any]:
        """
        Get list of available models for download
        
        Returns:
            Dictionary containing available models information
        """
        return self.download_tool.get_valid_models()
    
    def get_download_statistics(self) -> Dict[str, Any]:
        """
        Get download statistics and tool status
        
        Returns:
            Dictionary containing download statistics
        """
        available_models = self.download_tool.get_valid_models()
        
        return {
            'available_models_count': len(available_models),
            'total_models': len(available_models),
            'bigg_base_url': self.download_tool.base_url
        }
    
    def get_node_info(self) -> Dict[str, Any]:
        """
        Get information about this node for debugging and monitoring
        
        Returns:
            Dictionary containing node information
        """
        return {
            'node_name': 'DownloadNode',
            'node_type': 'specialized_action',
            'execution_trigger': 'high_confidence_download_classification',
            'confidence_threshold': 0.7,
            'download_source': 'BiGG Database',
            'supported_formats': ['MATLAB/MAT', 'SBML/XML'],
            'capabilities': [
                'Model name extraction and matching',
                'Fuzzy string matching for model names',
                'BiGG database integration',
                'Download progress tracking',
                'Error handling and user feedback'
            ],
            'available_models': len(self.download_tool.get_valid_models())
        }
