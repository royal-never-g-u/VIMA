"""
Gradio Web Interface for BioLLM Agent System
Modern web-based interface that integrates with the LangGraph agent workflow
"""

import os
import sys
import gradio as gr
from typing import List, Dict, Any, Tuple, Optional
import traceback
import json
import re
from datetime import datetime

# Add project root to path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
sys.path.insert(0, project_root)

from graph import create_agent_graph, BioLLMAgentGraph


class BioLLMGradioInterface:
    """
    BioLLM Gradio Interface - Modern web-based chat interface
    
    This class provides a web interface that:
    1. Accepts user input through a modern chat interface
    2. Processes input through the LangGraph agent workflow
    3. Displays agent responses with proper formatting
    4. Maintains conversation history
    5. Shows generated files and analysis results
    6. Provides system status and controls
    """
    
    def __init__(self):
        """
        Initialize the Gradio interface with agent graph
        """
        print("🌐 Initializing BioLLM Gradio Interface...")
        
        # Initialize the agent graph
        self.agent_graph = create_agent_graph()
        
        # Conversation history for display
        self.conversation_history = []
        
        # Interface state
        self.interface_ready = True
        
        print("✅ Gradio Interface initialized successfully")
    
    def _filter_cobrapy_warnings(self, messages: List[str]) -> List[str]:
        """
        Filter out COBRApy warnings that don't affect analysis results
        
        Args:
            messages: List of error/warning messages
            
        Returns:
            List of filtered messages (COBRApy warnings removed)
        """
        if not messages:
            return messages
        
        # COBRApy warning patterns that should be filtered out
        cobrapy_warning_patterns = [
            r"This model seems to have metCharge instead of metCharges field",
            r"No defined compartments in model.*Compartments will be deduced",
            r"Using regular expression found the following compartments",
            r"Warning:.*not found",
            r"UserWarning:",
            r"DeprecationWarning:",
            r"FutureWarning:",
            r"LangChainDeprecationWarning:",
            r"Chroma.*was deprecated"
        ]
        
        filtered_messages = []
        for message in messages:
            # Check if this message matches any COBRApy warning pattern
            is_cobrapy_warning = False
            for pattern in cobrapy_warning_patterns:
                if re.search(pattern, message, re.IGNORECASE):
                    is_cobrapy_warning = True
                    break
            
            # Only keep messages that are not COBRApy warnings
            if not is_cobrapy_warning:
                filtered_messages.append(message)
        
        return filtered_messages
    
    def _extract_system_status(self, response: str) -> str:
        """
        Extract system status information from agent response
        
        Args:
            response: Full agent response
            
        Returns:
            str: Extracted system status information
        """
        if not response:
            return ""
        
        # Look for system status indicators
        status_lines = []
        lines = response.split('\n')
        
        for line in lines:
            line = line.strip()
            # Check for error indicators
            if any(indicator in line for indicator in ['❌', '⚠️', 'Error', 'Failed', 'Successfully', 'Download', 'Model']):
                # Skip lines that are part of the main response content
                if not any(skip in line.lower() for skip in ['welcome', 'ask questions', 'request', 'perform']):
                    status_lines.append(line)
        
        if status_lines:
            return '\n'.join(status_lines)
        
        return ""
    
    def _read_coretable_content(self) -> str:
        """
        Read CoreTable.txt content for display
        
        Returns:
            str: CoreTable content or empty string if not available
        """
        try:
            current_file_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(current_file_dir)
            coretable_path = os.path.join(project_root, "BaseText", "CoreTable.txt")
            
            if os.path.exists(coretable_path):
                with open(coretable_path, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    if content:
                        return content  # Return plain text for Textbox
            
            return ""
        except Exception as e:
            print(f"Error reading CoreTable: {e}")
            return ""
    
    def _read_config_content(self, task_type: int) -> str:
        """
        Read config.py content for display based on task type
        
        Args:
            task_type: Task type number (1-6)
            
        Returns:
            str: Config content or empty string if not available
        """
        try:
            current_file_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(current_file_dir)
            
            # Map task type to config file path
            config_paths = {
                1: os.path.join(project_root, "CodeTemplate", "FBA", "config_code.py"),
                2: os.path.join(project_root, "CodeTemplate", "GeneDeletion", "config_code.py"),
                3: os.path.join(project_root, "CodeTemplate", "PhenotypePrediction", "config_code.py"),
                4: os.path.join(project_root, "CodeTemplate", "PathwayAnalysis", "config_code.py"),
                5: os.path.join(project_root, "CodeTemplate", "EvolutionaryAnalysis", "config_code.py"),
                6: os.path.join(project_root, "CodeTemplate", "Constraint-Based Analysis", "config_code.py")
            }
            
            config_path = config_paths.get(task_type)
            if not config_path:
                return f"Config file not found for task type {task_type}"
            
            if os.path.exists(config_path):
                with open(config_path, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    return content
            
            return f"Config file not found: {config_path}"
        except Exception as e:
            print(f"Error reading config: {e}")
            return f"Error reading config: {e}"
    
    def _should_show_coretable(self, response: str) -> bool:
        """
        Determine if CoreTable should be displayed based on agent response
        
        Args:
            response: Agent response text
            
        Returns:
            bool: Whether to show CoreTable content
        """
        if not response:
            return False
        
        # Show CoreTable when simple agent executes normally (no errors)
        # and response contains normal content (not just errors)
        has_errors = any(indicator in response for indicator in ['❌', 'Error', 'Failed'])
        has_content = len(response.strip()) > 50  # Has substantial content
        
        return has_content and not has_errors
    
    def _handle_analyze_agent_files(self, analysis_results: dict) -> tuple:
        """
        Handle file display for analyze agent results
        
        Args:
            analysis_results: Analysis results from analyze agent
            
        Returns:
            tuple: (show_files, image_files, txt_file, file_status)
        """
        show_files = False
        image_files = []
        txt_file = None
        file_status = ""
        
        if analysis_results and analysis_results.get("success", False):
            generated_files = analysis_results.get("generated_files", [])
            model_name = analysis_results.get("model_name", "Unknown")
            
            if generated_files:
                show_files = True
                print(f"📁 DEBUG: Analyze agent files found for model: {model_name}")
                
                # Separate different file types
                for file_path in generated_files:
                    if os.path.exists(file_path):
                        file_name = os.path.basename(file_path)
                        if file_name.endswith('.png'):
                            image_files.append(file_path)
                        elif file_name.endswith('.txt'):
                            txt_file = file_path
                        elif file_name.endswith('.csv'):
                            # Handle CSV files
                            if not txt_file:  # Use first CSV as main file if no TXT
                                txt_file = file_path
                
                # Create comprehensive file status message
                file_count = len(image_files) + (1 if txt_file else 0)
                file_status = f"📁 **Analysis Results for {model_name}**\n\n"
                file_status += f"**Generated Files:** {file_count}\n"
                if image_files:
                    file_status += f"• **Visualizations:** {len(image_files)} PNG files\n"
                if txt_file:
                    file_status += f"• **Report:** {os.path.basename(txt_file)}\n"
                file_status += f"\n**Storage Location:** `analysis_results_{model_name}/`\n"
                file_status += f"\n*Files will be hidden when you send a new message.*"
                
                print(f"📁 DEBUG: Analyze agent - Found {len(image_files)} images and {1 if txt_file else 0} text files")
        
        return show_files, image_files, txt_file, file_status
    
    def _handle_experiment_agent_files(self, experiment_results: Dict[str, Any]) -> Tuple[bool, list, str, str]:
        """
        Handle file display for experiment agent results.
        
        Args:
            experiment_results: Dictionary containing experiment results, including generated_files.
            
        Returns:
            Tuple of (show_files, image_files, txt_file, file_status)
        """
        show_files = False
        image_files = []
        txt_file = None
        file_status = ""
        
        # Check if this is from experiment node (regardless of success/failure)
        if experiment_results.get("task_type") is not None:
            analysis_results = experiment_results.get("analysis_results", {})
            generated_files = analysis_results.get("generated_files", [])
            output_directory = analysis_results.get("output_directory", "")
            model_name = experiment_results.get("model_name", "Unknown")
            task_type = experiment_results.get("task_type", 0)
            success = experiment_results.get("success", False)
            
            # Try to determine output directory if not provided
            if not output_directory and model_name and task_type:
                task_type_name = {
                    1: "fba",
                    2: "genedeletion",
                    3: "phenotypeprediction",
                    4: "pathwayanalysis",
                    5: "evolutionaryanalysis",
                    6: "constraint-based"
                }.get(task_type, f"task{task_type}")
                output_directory = f"results/{task_type_name}_{model_name.lower()}"
            
            # Check if output directory exists and has files
            if output_directory and os.path.exists(output_directory):
                collected_files = []
                file_set = set()  # Use set to avoid duplicates
                
                # Scan output directory
                for file_name in os.listdir(output_directory):
                    file_path = os.path.join(output_directory, file_name)
                    if os.path.isfile(file_path):
                        file_set.add(file_path)
                
                # Add any explicitly listed generated files (avoid duplicates with set)
                for file_path in generated_files:
                    if os.path.exists(file_path):
                        file_set.add(file_path)
                
                collected_files = list(file_set)  # Convert back to list
                
                if collected_files:
                    show_files = True
                    print(f"📁 DEBUG: Experiment files found for model: {model_name}")
                    
                    # Separate files by type
                    for file_path in collected_files:
                        file_name = os.path.basename(file_path)
                        if file_name.endswith('.png') or file_name.endswith('.jpg') or file_name.endswith('.jpeg'):
                            image_files.append(file_path)
                        elif file_name.endswith('.txt') or file_name.endswith('.csv'):
                            if not txt_file:  # Use first TXT/CSV as main file
                                txt_file = file_path
                    
                    # Create comprehensive file status message
                    file_count = len(image_files) + (1 if txt_file else 0)
                    task_type_name = {
                        1: "FBA (Flux Balance Analysis)",
                        2: "Gene Deletion Analysis", 
                        6: "Constraint-Based Analysis"
                    }.get(task_type, f"Task Type {task_type}")
                    
                    status_icon = "✅" if success else "⚠️"
                    file_status = f"📁 **Experiment Results for {model_name}** {status_icon}\n\n"
                    file_status += f"**Experiment Type:** {task_type_name}\n"
                    file_status += f"**Status:** {'Success' if success else 'Failed but files available'}\n"
                    file_status += f"**Generated Files:** {file_count}\n"
                    if image_files:
                        file_status += f"• **Visualizations:** {len(image_files)} image files\n"
                    if txt_file:
                        file_status += f"• **Report:** {os.path.basename(txt_file)}\n"
                    file_status += f"\n**Storage Location:** `{output_directory}`\n"
                    file_status += f"\n*Files will be hidden when you send a new message.*"
                    
                    print(f"📁 DEBUG: Experiment agent - Found {len(image_files)} images and {1 if txt_file else 0} text files")
        
        return show_files, image_files, txt_file, file_status
    
    def _infer_experiment_task_type(self, agent_result: Dict[str, Any]) -> Optional[int]:
        """
        Read ``task_type`` (1–6, see ``ExperimentCore.task_type_mapping``) for
        experiment flows. Used only when routing Gallery images for experiments.
        """
        if not isinstance(agent_result, dict):
            return None
        er = agent_result.get("experiment_results")
        if isinstance(er, dict):
            tt = er.get("task_type")
            if isinstance(tt, int):
                return tt
            if isinstance(tt, str) and tt.isdigit():
                return int(tt)
        tt_top = agent_result.get("task_type")
        if isinstance(tt_top, int):
            return tt_top
        if isinstance(tt_top, str) and tt_top.isdigit():
            return int(tt_top)
        ar = agent_result.get("analysis_results")
        if isinstance(ar, dict):
            tt_ar = ar.get("task_type")
            if isinstance(tt_ar, int):
                return tt_ar
            if isinstance(tt_ar, str) and tt_ar.isdigit():
                return int(tt_ar)
        return None
    
    def _experiment_gallery_images_task_type_1_fba(
        self,
        *,
        agent_result: Dict[str, Any],
        pipeline_image_paths: List[str],
    ) -> List[str]:
        """
        FBA (task type 1): build top-8 histogram + glucose sensitivity lines
        (ShowFig / ShowFig2 styling) under BioLLM/Experimental Results only.
        """
        try:
            from fba_experiment_gallery_plots import build_fba_gallery_images

            return build_fba_gallery_images(agent_result, pipeline_image_paths)
        except Exception as e:
            print(f"⚠️ FBA gallery images failed: {e}")
            return []
    
    def _experiment_gallery_images_task_type_2_gene_knockout(
        self,
        *,
        agent_result: Dict[str, Any],
        pipeline_image_paths: List[str],
    ) -> List[str]:
        """
        Gene knockout (task type 2): build biomass + top-flux comparison charts
        under BioLLM/Experimental Results only.
        """
        try:
            from gene_knockout_experiment_gallery_plots import build_gene_knockout_gallery_images

            return build_gene_knockout_gallery_images(agent_result, pipeline_image_paths)
        except Exception as e:
            print(f"⚠️ Gene-knockout gallery images failed: {e}")
            return []
    
    def _experiment_gallery_images_task_type_3_phenotype_prediction(
        self,
        *,
        agent_result: Dict[str, Any],
        pipeline_image_paths: List[str],
    ) -> List[str]:
        """
        Phenotype prediction (task type 3): build metabolite production + top-8
        flux histograms under BioLLM/Experimental Results only.
        """
        try:
            from phenotype_experiment_gallery_plots import build_phenotype_gallery_images

            return build_phenotype_gallery_images(agent_result, pipeline_image_paths)
        except Exception as e:
            print(f"⚠️ Phenotype gallery images failed: {e}")
            return []
    
    def _experiment_gallery_images_task_type_4_pathway_analysis(
        self,
        *,
        agent_result: Dict[str, Any],
        pipeline_image_paths: List[str],
    ) -> List[str]:
        """
        Pathway analysis (task type 4): build flux comparison, growth impact and
        compact heatmap under BioLLM/Experimental Results only.
        """
        try:
            from pathway_experiment_gallery_plots import build_pathway_gallery_images

            return build_pathway_gallery_images(agent_result, pipeline_image_paths)
        except Exception as e:
            print(f"⚠️ Pathway gallery images failed: {e}")
            return []
    
    def _experiment_gallery_images_task_type_5_evolutionary_analysis(
        self,
        *,
        agent_result: Dict[str, Any],
        pipeline_image_paths: List[str],
    ) -> List[str]:
        """TODO: Gallery image paths for task type 5 — Evolutionary analysis."""
        return []
    
    def _experiment_gallery_images_task_type_6_constraint_based(
        self,
        *,
        agent_result: Dict[str, Any],
        pipeline_image_paths: List[str],
    ) -> List[str]:
        """
        Constraint-based analysis (task type 6): build flux comparison and
        growth-vs-glucose charts under BioLLM/Experimental Results only.
        """
        try:
            from constraint_based_experiment_gallery_plots import build_constraint_based_gallery_images

            return build_constraint_based_gallery_images(agent_result, pipeline_image_paths)
        except Exception as e:
            print(f"⚠️ Constraint-based gallery images failed: {e}")
            return []
    
    def _experiment_gallery_images_task_type_unknown(
        self,
        *,
        task_type: Optional[int],
        agent_result: Dict[str, Any],
        pipeline_image_paths: List[str],
    ) -> List[str]:
        """Fallback when ``task_type`` is missing or not in 1–6."""
        return []
    
    def _resolve_experiment_gallery_image_paths(
        self,
        *,
        agent_result: Dict[str, Any],
        pipeline_image_paths: List[str],
    ) -> List[str]:
        """
        Dispatch experiment Gallery paths by ``task_type`` (ExperimentCore 1–6).

        Implement the per-type methods above; this function only routes.
        """
        task_type = self._infer_experiment_task_type(agent_result)
        kwargs = {"agent_result": agent_result, "pipeline_image_paths": pipeline_image_paths}
        if task_type == 1:
            return self._experiment_gallery_images_task_type_1_fba(**kwargs)
        if task_type == 2:
            return self._experiment_gallery_images_task_type_2_gene_knockout(**kwargs)
        if task_type == 3:
            return self._experiment_gallery_images_task_type_3_phenotype_prediction(**kwargs)
        if task_type == 4:
            return self._experiment_gallery_images_task_type_4_pathway_analysis(**kwargs)
        if task_type == 5:
            return self._experiment_gallery_images_task_type_5_evolutionary_analysis(**kwargs)
        if task_type == 6:
            return self._experiment_gallery_images_task_type_6_constraint_based(**kwargs)
        return self._experiment_gallery_images_task_type_unknown(
            task_type=task_type,
            agent_result=agent_result,
            pipeline_image_paths=pipeline_image_paths,
        )
    
    def _resolve_ui_gallery_image_paths(
        self,
        *,
        show_files: bool,
        pipeline_image_paths: List[str],
        agent_result: Dict[str, Any],
        gallery_context: str,
    ) -> List[str]:
        """
        Resolve which image paths are shown in the right-hand Gallery only.

        ``show_files`` and the handlers that build ``file_status`` / ``txt_file``
        are unchanged; this hook solely decides ``files_images`` for Gradio.

        Parameters
        ----------
        pipeline_image_paths
            For **analyze**, these are the image paths built by
            :meth:`_handle_analyze_agent_files` from ``analysis_results`` /
            ``generated_files`` (existing files under the analysis output layout).
            For **experiment**, passed into per-``task_type`` resolvers as
            ``pipeline_image_paths`` for optional use (defaults do not use them).
        gallery_context
            ``"analyze"`` | ``"experiment"`` | ``"none"``.
            ``"experiment"`` covers both the Experiment graph node path and the
            ``experiment_core`` direct-result path; use ``agent_result`` if you
            need to tell them apart inside the hook.

        Experiment Gallery routing
        ----------------------------
        :meth:`_resolve_experiment_gallery_image_paths` dispatches by integer
        ``task_type`` (1–6 per ``ExperimentCore``). Override the
        ``_experiment_gallery_images_task_type_*`` methods to implement each
        class of images.
        """
        if not show_files:
            return []
        if gallery_context == "analyze":
            # Same as pre-Gallery-hook behavior: show PNGs from analyze output paths
            # (see _handle_analyze_agent_files: generated_files + exists check).
            return list(pipeline_image_paths)
        if gallery_context == "experiment":
            return self._resolve_experiment_gallery_image_paths(
                agent_result=agent_result,
                pipeline_image_paths=pipeline_image_paths,
            )
        return []
    
    def process_message(self, message: str, history: List[List[str]]) -> Tuple[str, List[List[str]], bool, list, str, str, str, bool, list, str]:
        """
        Process user message through the agent system and return formatted response with file display
        
        Args:
            message: User's input message
            history: Current conversation history from Gradio
            
        Returns:
            Tuple of (response, updated_history, show_files, image_files, txt_file, file_status, coretable_content, show_coretable, files_images, files_download)
        """
        try:
            if not message or not message.strip():
                return "", history
            
            print(f"🔄 Processing: '{message[:100]}...'")
            
            # Convert Gradio history to our format
            conversation_context = []
            for user_msg, ai_msg in history[-3:]:  # Last 3 exchanges for context
                if user_msg and ai_msg:
                    conversation_context.append({"user": user_msg, "ai": ai_msg})
            
            # Process through agent graph
            result = self.agent_graph.invoke(message, conversation_context)
            
            # Debug: Print result type and content
            print(f"🔍 DEBUG: Agent graph result type: {type(result)}")
            if result is not None:
                print(f"🔍 DEBUG: Agent graph result keys: {list(result.keys()) if isinstance(result, dict) else 'Not a dict'}")
            else:
                print("🔍 DEBUG: Agent graph result is None")
            
            # Check if result is None
            if result is None:
                print("⚠️ WARNING: Agent graph returned None, creating fallback result")
                result = {"response": "No response generated", "errors": ["Agent graph returned None"]}
            
            # Format response - prioritize final_response from specialized nodes
            response = result.get("final_response") or result.get("response", "No response generated")
            
            # Check if this is from experiment_core and has comprehensive report
            analysis_results = result.get("analysis_results") if result is not None and isinstance(result, dict) else None
            if analysis_results and isinstance(analysis_results, dict) and analysis_results.get("comprehensive_report"):
                comprehensive_report = analysis_results["comprehensive_report"]
                model_name = result.get("model_name", "Unknown")
                
                # Combine explanation agent response with comprehensive report
                response += f"\n\n---\n\n## 📊 **Comprehensive Analysis Report for {model_name}**\n\n"
                response += comprehensive_report
                response += f"\n\n---\n\n*This comprehensive report was generated using ResultToReport system prompt with scientific literature enhancement.*"
            
            # Add processing information if there were any issues
            errors = result.get("errors", [])
            warnings = result.get("warnings", [])
            
            # Filter out COBRApy warnings that don't affect analysis results
            filtered_errors = self._filter_cobrapy_warnings(errors)
            filtered_warnings = self._filter_cobrapy_warnings(warnings)
            
            if filtered_errors:
                response += f"\n\n⚠️ **Errors ({len(filtered_errors)}):**\n"
                for error in filtered_errors[:3]:
                    response += f"• {error}\n"
            
            if filtered_warnings:
                response += f"\n\n💡 **Warnings ({len(filtered_warnings)}):**\n"
                for warning in filtered_warnings[:2]:
                    response += f"• {warning}\n"
            
            # Check for analysis results and prepare file display
            generated_files = []
            analysis_results = result.get("analysis_results", {})
            experiment_results = result.get("experiment_results", {})
            show_files = False
            image_files = []
            txt_file = None
            file_status = ""
            gallery_context = "none"
            
            # Check for analysis results (from analyse node)
            if analysis_results and analysis_results.get("success", False):
                # Use dedicated method for analyze agent file handling
                show_files, image_files, txt_file, file_status = self._handle_analyze_agent_files(analysis_results)
                gallery_context = "analyze"
            
            # Check for experiment results (from experiment node)
            elif experiment_results and experiment_results.get("success", False):
                # Use dedicated method for experiment agent file handling
                show_files, image_files, txt_file, file_status = self._handle_experiment_agent_files(experiment_results)
                gallery_context = "experiment"
            
            # Check for experiment core results (from experiment_core execution)
            elif result is not None and isinstance(result, dict):
                analysis_results = result.get("analysis_results")
                if analysis_results and isinstance(analysis_results, dict) and analysis_results.get("generated_files"):
                    generated_files = analysis_results["generated_files"]
                    model_name = result.get("model_name", "Unknown")
                    comprehensive_report = analysis_results.get("comprehensive_report", "")
                    
                    # This is from experiment_core execution
                    if generated_files:
                        show_files = True
                        print(f"📁 DEBUG: Experiment Core activated - showing files for model: {model_name}")
                        
                        # Separate PNG and TXT files
                        for file_path in generated_files:
                            if os.path.exists(file_path):
                                file_name = os.path.basename(file_path)
                                if file_name.endswith('.png'):
                                    image_files.append(file_path)
                                elif file_name.endswith('.txt'):
                                    txt_file = file_path
                        
                        # Create file status message
                        file_count = len(image_files) + (1 if txt_file else 0)
                        file_status = f"📁 **Experiment Core Results for {model_name}**\n\n"
                        file_status += f"**Generated Files:** {file_count}\n"
                        if image_files:
                            file_status += f"• **Visualizations:** {len(image_files)} PNG files\n"
                        if txt_file:
                            file_status += f"• **Report:** {os.path.basename(txt_file)}\n"
                        file_status += f"\n*Files will be hidden when you send a new message.*"
                        
                        print(f"📁 DEBUG: Found {len(image_files)} images and {1 if txt_file else 0} text files")
                        gallery_context = "experiment"
                    else:
                        print("📁 DEBUG: No experiment core files found, hiding file display")
            else:
                print("📁 DEBUG: No analysis or experiment results, hiding file display")
            
            # Update conversation history
            self.conversation_history.append({"user": message, "ai": response, "timestamp": datetime.now().isoformat()})
            
            # Update Gradio history
            new_history = history + [[message, response]]
            
            # Prepare CoreTable content display
            # Check if this is from experiment node - show config content instead of CoreTable
            if experiment_results and experiment_results.get("task_type") is not None:
                # This is from experiment node execution (success or failure)
                task_type = experiment_results.get("task_type", 0)
                coretable_content = self._read_config_content(task_type)
                show_coretable = True  # Always show config content for experiment results
                print(f"📋 DEBUG: Showing config content for task type {task_type} (experiment node executed)")
            else:
                # This is from simple agent or other nodes - show CoreTable
                coretable_content = self._read_coretable_content()
                show_coretable = self._should_show_coretable(response)
                print(f"📋 DEBUG: Showing CoreTable content (simple agent or other nodes)")
            
            # Gallery images only: resolved via hook (experiment flows placeholder)
            files_images = self._resolve_ui_gallery_image_paths(
                show_files=show_files,
                pipeline_image_paths=image_files,
                agent_result=result if isinstance(result, dict) else {},
                gallery_context=gallery_context,
            )
            files_download = txt_file if show_files else None
            
            return response, new_history, show_files, image_files, txt_file, file_status, coretable_content, show_coretable, files_images, files_download
            
        except Exception as e:
            error_msg = f"**System Error:** {str(e)}"
            print(f"❌ ERROR: {e}")
            print(f"Traceback: {traceback.format_exc()}")
            
            # Update Gradio history with error
            new_history = history + [[message, error_msg]]
            return "", new_history, False, [], None, "", "", False, [], None
    
    def clear_conversation(self) -> List[List[str]]:
        """Clear conversation history"""
        try:
            self.agent_graph.clear_conversation_history()
            self.conversation_history = []
            print("🧹 Conversation cleared")
            return []
        except Exception as e:
            print(f"❌ Error clearing conversation: {e}")
            return []
    
    def save_conversation(self) -> str:
        """Save conversation history to file"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"conversation_{timestamp}.json"
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.conversation_history, f, indent=2, ensure_ascii=False)
            
            message = f"💾 Conversation saved to: {filename}"
            print(message)
            return message
        except Exception as e:
            error_msg = f"❌ Error saving conversation: {e}"
            print(error_msg)
            return error_msg
    
    def get_system_status(self) -> str:
        """Get current system status information"""
        try:
            graph_info = self.agent_graph.get_graph_info()
            
            # Get RAG tool status from the agent
            rag_status = "Unknown"
            knowledge_count = "Unknown"
            try:
                simple_agent = self.agent_graph.simple_agent_node
                if hasattr(simple_agent, 'rag_tool') and simple_agent.rag_tool:
                    rag_available = simple_agent.rag_tool.is_available()
                    rag_status = "✅ Active" if rag_available else "❌ Unavailable"
                    if rag_available:
                        kb_status = simple_agent.rag_tool.get_knowledge_base_status()
                        knowledge_count = kb_status.get('document_count', 'Unknown')
            except Exception as e:
                rag_status = f"❌ Error: {str(e)}"
            
            status_info = f"""
## 📊 System Status

**Status:** {"✅ Ready" if self.interface_ready else "❌ Error"}
**Graph Nodes:** {graph_info.get('total_nodes', 'Unknown')}
**Conversations:** {len(self.conversation_history)}
**Entry Point:** {graph_info.get('entry_point', 'Unknown')}
**Memory System:** {graph_info.get('memory_system', {}).get('type', 'Unknown')}

### 🧠 Knowledge Enhancement:
**RAG System:** {rag_status}
**Knowledge Base:** {knowledge_count} documents
**Enhancement:** Input queries are automatically enhanced with relevant knowledge

### 🎯 Available Features:
• **Simple Agent with RAG enhancement** - Every query uses knowledge base
• **Biological research classification** - Automatic task type detection
• **BiGG model downloads** - CoreTable integration for model selection
• **Metabolic model analysis** - Advanced visualization and reporting
• **Gene deletion and flux balance analysis** - Specialized computational tools
• **Conversation memory** - Context-aware responses
• **File generation tracking** - Automatic result file management

### 💡 Example Queries:
• "What is flux balance analysis?" *(Enhanced with KB knowledge)*
• "Download the E.coli core model" *(Automatic model detection)*
• "Analyze metabolic pathways in yeast" *(RAG + specialized analysis)*
• "Explain gene knockout analysis" *(Knowledge-enhanced explanations)*
• "List available metabolic models" *(CoreTable integration)*
            """
            
            return status_info.strip()
        except Exception as e:
            return f"❌ **Error getting system status:** {str(e)}"
    
    def create_interface(self) -> gr.Blocks:
        """
        Create and configure the Gradio interface
        
        Returns:
            Configured Gradio Blocks interface
        """
        # Custom CSS for better styling
        custom_css = """
        .gradio-container {
            max-width: 1200px !important;
            margin: auto !important;
        }
        .chat-message {
            font-size: 14px !important;
        }
        .system-info {
            background-color: #f8f9fa;
            border-radius: 8px;
            padding: 10px;
            margin: 10px 0;
        }
        """
        
        with gr.Blocks(
            title="BioLLM Agent System",
            theme=gr.themes.Soft(),
            css=custom_css
        ) as interface:
            
            # Header
            gr.Markdown("""
            # 🧬 BioLLM Agent System
            ### Advanced Computational Biology Assistant
            
            Welcome to the BioLLM Agent System! This AI assistant specializes in computational biology, 
            metabolic modeling, and bioinformatics research. Ask questions, request model downloads, 
            or perform complex biological analyses.
            """)
            
            with gr.Row():
                with gr.Column(scale=3):
                    # Main chat interface
                    chatbot = gr.Chatbot(
                        label="💬 Chat with BioLLM",
                        height=500,
                        show_label=True,
                        container=True,
                        bubble_full_width=False
                    )
                    
                    with gr.Row():
                        msg_input = gr.Textbox(
                            placeholder="Ask me about computational biology, metabolic models, or request analyses...",
                            label="Your Message",
                            lines=2,
                            scale=4
                        )
                        send_btn = gr.Button("Send 📤", variant="primary", scale=1)
                    
                    with gr.Row():
                        clear_btn = gr.Button("Clear Chat 🧹", variant="secondary")
                    
                    # System Status Display (below clear chat button)
                    system_status_display = gr.Markdown(
                        value="",
                        label="System Status",
                        visible=False
                    )
                
                with gr.Column(scale=2):
                    # Right side modules
                    with gr.Row():
                        with gr.Column(scale=1):
                            # Right-upper module: CoreTable content display (scrollable)
                            coretable_display = gr.Textbox(
                                value="",
                                label="📋 CoreTable Content",
                                visible=False,
                                elem_id="coretable_display",
                                lines=8,
                                max_lines=12,
                                interactive=False,
                                show_copy_button=True,
                                placeholder="CoreTable content will appear here when available..."
                            )
                        
                        with gr.Column(scale=1):
                            # Right-lower module: Files and images display
                            files_display = gr.Markdown(
                                value="",
                                label="📁 Generated Files",
                                visible=False,
                                elem_id="files_display"
                            )
                            
                            # Image gallery for generated images
                            files_image_gallery = gr.Gallery(
                                label="Generated Images",
                                show_label=True,
                                elem_id="files_image_gallery",
                                columns=2,
                                rows=2,
                                height=200,
                                visible=False
                            )
                            
                            # File download area
                            files_download_area = gr.File(
                                label="Downloadable Files",
                                elem_id="files_download_area",
                                visible=False
                            )
            
            
            # Footer
            gr.Markdown("""
            ---
            **🔬 Core Features:** Automatic model downloads • Metabolic pathway analysis • Gene knockout studies • Flux balance analysis
            
            **⚙️ Powered by:** LangGraph workflow • OpenAI models • ChromaDB vector store • COBRA toolkit • BiGG database
            """)
            
            # Event handlers
            def handle_send(message, history):
                # Clear right-lower module content on user input
                files_display_clear = gr.update(visible=False, value="")
                files_gallery_clear = gr.update(visible=False, value=[])
                files_download_clear = gr.update(visible=False, value=None)
                
                response, new_history, show_files, image_files, txt_file, file_status, coretable_content, show_coretable, files_images, files_download = self.process_message(message, history)
                
                # Prepare file display updates (legacy - keeping for compatibility)
                header_visible = gr.update(visible=show_files)
                gallery_visible = gr.update(visible=show_files, value=image_files if show_files else [])
                file_visible = gr.update(visible=show_files, value=txt_file if show_files else None)
                status_visible = gr.update(visible=show_files, value=file_status if show_files else "")
                
                # Show system status if there are errors, warnings, or system messages
                system_status_visible = gr.update(visible=False, value="")
                if response and ("⚠️" in response or "❌" in response or "Error" in response or "Failed" in response or "Successfully" in response):
                    # Extract system status information from response
                    system_status_text = self._extract_system_status(response)
                    if system_status_text:
                        system_status_visible = gr.update(visible=True, value=system_status_text)
                
                # Prepare new right-side modules updates
                coretable_visible = gr.update(visible=show_coretable, value=coretable_content)
                
                # Update right-lower module based on results
                if show_files and files_images:
                    # Show files when analyze agent generates results
                    files_display_visible = gr.update(visible=True, value=file_status)
                    files_gallery_visible = gr.update(visible=True, value=files_images)
                    files_download_visible = gr.update(visible=True, value=files_download)
                else:
                    # Keep cleared state if no files to show
                    files_display_visible = files_display_clear
                    files_gallery_visible = files_gallery_clear
                    files_download_visible = files_download_clear
                
                return "", new_history, system_status_visible, coretable_visible, files_display_visible, files_gallery_visible, files_download_visible
            
            def handle_clear():
                cleared_history = self.clear_conversation()
                return (cleared_history, 
                        gr.update(visible=False, value=""),  # system_status_display
                        gr.update(visible=False, value=""),  # coretable_display
                        gr.update(visible=False, value=""),  # files_display
                        gr.update(visible=False, value=[]),  # files_image_gallery
                        gr.update(visible=False, value=None))  # files_download_area
            
            # Wire up the events
            msg_input.submit(
                fn=handle_send,
                inputs=[msg_input, chatbot],
                outputs=[msg_input, chatbot, system_status_display,
                        coretable_display, files_display, files_image_gallery, files_download_area]
            )
            
            send_btn.click(
                fn=handle_send,
                inputs=[msg_input, chatbot],
                outputs=[msg_input, chatbot, system_status_display,
                        coretable_display, files_display, files_image_gallery, files_download_area]
            )
            
            clear_btn.click(
                fn=handle_clear,
                outputs=[chatbot, system_status_display, coretable_display, files_display, files_image_gallery, files_download_area]
            )
        
        return interface
    
    def launch(self, **kwargs):
        """
        Launch the Gradio interface
        
        Args:
            **kwargs: Additional arguments to pass to gradio.launch()
        """
        print("🚀 Launching BioLLM Gradio Interface...")
        
        # Create the interface
        interface = self.create_interface()
        
        # Default launch parameters
        default_kwargs = {
            "server_name": "0.0.0.0",
            "server_port": 7860,
            "share": False,
            "show_error": True,
            "quiet": False,
            "inbrowser": True  # Automatically open browser
        }
        
        # Merge with provided kwargs
        launch_kwargs = {**default_kwargs, **kwargs}
        
        print(f"🌐 Interface will be available at: http://localhost:{launch_kwargs['server_port']}")
        print("🚀 Browser will open automatically...")
        print("✅ Gradio interface ready!")
        
        # Add allowed paths for file access
        allowed_paths = [
            "/Users/wjgy/PycharmProjects/BioLLM/ResultsData",
            "/Users/wjgy/PycharmProjects/BioLLM/BioLLM/analysis_results",
            "/Users/wjgy/PycharmProjects/BioLLM/BioLLM/model_data",
            "/Users/wjgy/PycharmProjects/BioLLM/BioLLM/analysis_results_E_coli_Core",
            "/Users/wjgy/PycharmProjects/BioLLM/BioLLM/analysis_results_iMM904",
            "/Users/wjgy/PycharmProjects/BioLLM/BioLLM/experiment_results_E_coli_Core",
            "/Users/wjgy/PycharmProjects/BioLLM/BioLLM/experiment_results_iMM904",
            "/Users/wjgy/PycharmProjects/BioLLM/BioLLM/results",  # New FBA results directory
            "/Users/wjgy/PycharmProjects/BioLLM/results",  # Root results directory for FBA
            "/Users/wjgy/PycharmProjects/BioLLM/BioLLM/BaseText"  # ExperimentResult.txt location
        ]
        
        # Launch the interface with allowed paths
        interface.launch(allowed_paths=allowed_paths, **launch_kwargs)


def create_gradio_interface() -> BioLLMGradioInterface:
    """
    Factory function to create a new Gradio interface
    
    Returns:
        Configured BioLLMGradioInterface ready to launch
    """
    return BioLLMGradioInterface()


if __name__ == "__main__":
    # Direct launch for testing
    interface = create_gradio_interface()
    interface.launch()
