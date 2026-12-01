#!/usr/bin/env python3
"""
Shared dataset-to-prompt converter for Biomni baselines.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, Optional


@dataclass
class ConvertedEntry:
    """Container representing a converted dataset sample."""

    entry_id: str
    experiment_type: str
    prompt_text: str
    original_entry: Dict[str, Any]


class BiomniInputConverter:
    """
    Convert BioLLM dataset entries to Biomni-friendly prompts.
    """

    def __init__(self, dataset_path: Path, use_text_generator: bool = True) -> None:
        self.dataset_path = Path(dataset_path)
        self.use_text_generator = use_text_generator
        self._text_generator = None

        if not self.dataset_path.exists():
            raise FileNotFoundError(f"Dataset file not found: {self.dataset_path}")

    def load_entries(self) -> Iterable[Dict[str, Any]]:
        with self.dataset_path.open("r", encoding="utf-8") as f:
            data = json.load(f)

        entries = data.get("entries", data if isinstance(data, list) else [])
        if not isinstance(entries, list):
            raise ValueError(
                f"Dataset entries are not a list (type={type(entries)!r}) in {self.dataset_path}"
            )
        return entries

    def convert_entry(self, entry: Dict[str, Any]) -> ConvertedEntry:
        entry_id = entry.get("entry_id") or "unknown_entry"
        experiment_type = entry.get("experiment_type") or "Unknown"
        prompt_text = self._build_prompt_text(entry, experiment_type)

        return ConvertedEntry(
            entry_id=entry_id,
            experiment_type=experiment_type,
            prompt_text=prompt_text,
            original_entry=entry,
        )

    def _build_prompt_text(self, entry: Dict[str, Any], experiment_type: str) -> str:
        scenario_text = self._generate_scenario_text(entry)

        model_name = entry.get("model", {}).get("name", "the specified model")
        header_lines = [
            "You are Biomni, a biomedical AI agent specialising in metabolic modelling tasks.",
            f"Perform the following {experiment_type} experiment for the {model_name} model.",
            "Analyse the scenario, execute the necessary reasoning steps, and produce a detailed response.",
        ]

        expected = entry.get("expected_results", {})
        if expected.get("interpretation"):
            header_lines.append(
                "Whenever possible, relate your conclusions back to the provided interpretation."
            )

        # Add local model file path information and download instructions for Biomni
        # Note: Biomni's execution environment (run_python_repl) has network access.
        # COBRApy's load_model() can automatically download models from BiGG Models.
        local_model_path = self._get_local_model_path(model_name)
        if local_model_path:
            header_lines.append(
                f"\nNOTE: A local model file is available at: {local_model_path}"
            )
            header_lines.append(
                "You can use this local file path directly for faster execution."
            )
            header_lines.append(
                "The working directory is the project root, so you can access this file directly."
            )
            # Add format-specific loading instructions
            if local_model_path.endswith('.mat'):
                header_lines.append(
                    "For .mat files, use: model = cobra.io.load_matlab_model('./downloads/iAF1260.mat')"
                )
                header_lines.append(
                    "Then run FBA directly on the loaded model (model.optimize())."
                )
            elif local_model_path.endswith(('.xml', '.sbml')):
                header_lines.append(
                    "For .xml/.sbml files, use: model = cobra.io.read_sbml_model('./downloads/model.xml')"
                )
            header_lines.append(
                "\nIf you prefer to download the model instead (you have network access),"
            )
            header_lines.append(
                "you can use: model = cobra.io.load_model('{model_id}') which automatically downloads from BiGG Models."
            )
        else:
            # No local file found - provide instructions for downloading
            header_lines.append(
                f"\nNOTE: No local model file found for {model_name}. You have network access and can download the model."
            )
            header_lines.append(
                "Recommended method: Use COBRApy's built-in model loader which automatically downloads from BiGG Models:"
            )
            header_lines.append(
                "  model = cobra.io.load_model('{model_id}')  # Replace {model_id} with actual model ID (e.g., 'iAF1260')"
            )
            header_lines.append(
                "Alternatively, you can use requests.get() to download from:"
            )
            header_lines.append(
                "  - BiGG Models: https://bigg.ucsd.edu/static/models/{model_id}.xml"
            )
            header_lines.append(
                "  - Or search for other reliable sources"
            )
            header_lines.append(
                "Make sure to handle the response status code (200) and save the file content properly."
            )

        instructions = "\n".join(header_lines)
        return f"{instructions}\n\n=== Experimental Request ===\n{scenario_text.strip()}\n"

    def _generate_scenario_text(self, entry: Dict[str, Any]) -> str:
        if not self.use_text_generator:
            return entry.get("task_description", "").strip()

        generator = self._get_text_generator()
        if generator is None:
            return entry.get("task_description", "").strip()

        try:
            generated_text = generator.generate_text(entry)
            if isinstance(generated_text, str) and generated_text.strip():
                return generated_text
        except Exception:
            pass

        return entry.get("task_description", "").strip()

    def _get_text_generator(self) -> Optional[Any]:
        if self._text_generator is not None:
            return self._text_generator

        try:
            project_root = Path(__file__).resolve().parents[3]
            import sys

            if str(project_root) not in sys.path:
                sys.path.insert(0, str(project_root))

            from TestStruct.core.text_generator import TextGenerator  # type: ignore

            self._text_generator = TextGenerator()
        except Exception:
            self._text_generator = None

        return self._text_generator

    def _get_local_model_path(self, model_name: str) -> Optional[str]:
        """
        Get the local path to a model file if it exists in the downloads directory.
        
        Args:
            model_name: Model name from the dataset entry
            
        Returns:
            Local file path if found, None otherwise
        """
        try:
            project_root = Path(__file__).resolve().parents[3]
            downloads_dir = project_root / "downloads"
            
            if not downloads_dir.exists():
                return None
            
            # Map common model name variations to file names
            model_name_lower = model_name.lower()
            model_name_variations = {
                'iaf1260': 'iAF1260.mat',
                'iaf': 'iAF1260.mat',
                'e_coli_core': 'E_coli_Core.mat',
                'ecoli_core': 'E_coli_Core.mat',
                'e_coli': 'E_coli_Core.mat',
                'e. coli core': 'E_coli_Core.mat',
                'ijo1366': 'iJO1366.mat',
                'ijr904': 'iJR904.mat',
                'imm904': 'iMM904.mat',
                'ind750': 'iND750.mat',
                'recon3d': 'Recon3D.mat',
                'recon3': 'Recon3D.mat',
            }
            
            # Try exact match first
            exact_path = downloads_dir / f"{model_name}.mat"
            if exact_path.exists():
                # Return relative path from project root for easier access
                return f"./downloads/{model_name}.mat"
            
            # Try common variations
            for key, filename in model_name_variations.items():
                if key in model_name_lower:
                    candidate_path = downloads_dir / filename
                    if candidate_path.exists():
                        return f"./downloads/{filename}"
            
            # Try searching by partial match
            for mat_file in downloads_dir.glob("*.mat"):
                if model_name_lower in mat_file.stem.lower() or mat_file.stem.lower() in model_name_lower:
                    return f"./downloads/{mat_file.name}"
                    
        except Exception:
            pass
        
        return None


__all__ = ["BiomniInputConverter", "ConvertedEntry"]


