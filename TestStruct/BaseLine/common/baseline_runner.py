#!/usr/bin/env python3
"""
Shared baseline batch runner.

This module defines BaseBaselineRunner, which handles dataset traversal,
output directory management, and standardised file writes. Concrete baselines
only need to implement `run_agent`.
"""

from __future__ import annotations

import json
import shutil
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, Optional

from .input_converter import BiomniInputConverter, ConvertedEntry


class BaseBaselineRunner:
    """
    Generic runner that iterates through the dataset and delegates execution to
    specialised agents.
    """

    def __init__(
        self,
        dataset_path: Path,
        output_root: Path,
        use_text_generator: bool = True,
        resume: bool = True,
        limit: Optional[int] = None,
    ) -> None:
        self.dataset_path = Path(dataset_path)
        self.output_root = Path(output_root)
        self.output_root.mkdir(parents=True, exist_ok=True)

        self.resume = resume
        self.limit = limit
        self.converter = BiomniInputConverter(self.dataset_path, use_text_generator=use_text_generator)

    # ------------------------------------------------------------------ #
    def run(self) -> None:
        entries = list(self.converter.load_entries())
        if self.limit is not None:
            entries = entries[: self.limit]

        total = len(entries)
        print(f"Loaded {total} entries from {self.dataset_path}")
        print(f"Output root: {self.output_root}")
        print(f"Resume: {self.resume}")
        print("=" * 60)

        for idx, entry in enumerate(entries, start=1):
            converted = self.converter.convert_entry(entry)
            run_dir = self.output_root / converted.entry_id / "run_1"

            rel_dir = run_dir.relative_to(self.output_root)
            print(f"[{idx}/{total}] {converted.entry_id} -> {rel_dir}", end=" ")

            if self.resume and self._has_existing_output(run_dir):
                print("⏭️  SKIP")
                continue

            # Prepare output directory (recreate if it exists to ensure clean state)
            # This will overwrite failed executions (those with error.log or completed=False)
            run_dir = self._prepare_output_dir(converted.entry_id, recreate=True)
            self._write_input_files(run_dir, converted)

            execution_record = {
                "entry_id": converted.entry_id,
                "experiment_type": converted.experiment_type,
                "start_time": datetime.utcnow().isoformat() + "Z",
            }

            start_time = time.time()
            try:
                result = self.run_agent(converted.prompt_text, converted)
                execution_record["elapsed_seconds"] = time.time() - start_time
                self._persist_output(run_dir, result, execution_record)
                print("✅")
            except KeyboardInterrupt:
                print("\n\n⚠️ Execution interrupted by user. Partial outputs preserved.")
                raise
            except Exception as exc:
                execution_record["elapsed_seconds"] = time.time() - start_time
                execution_record["error"] = repr(exc)
                self._persist_error(run_dir, execution_record)
                print(f"❌ {type(exc).__name__}")

    # ------------------------------------------------------------------ #
    def run_agent(self, prompt_text: str, entry: ConvertedEntry) -> Any:
        """
        Execute baseline-specific agent. Must be implemented by subclasses.
        """
        raise NotImplementedError

    # ------------------------------------------------------------------ #
    # Output helpers
    # ------------------------------------------------------------------ #
    def _prepare_output_dir(self, entry_id: str, recreate: bool = False) -> Path:
        entry_root = self.output_root / entry_id
        run_dir = entry_root / "run_1"

        if recreate and run_dir.exists():
            shutil.rmtree(run_dir)

        run_dir.mkdir(parents=True, exist_ok=True)
        return run_dir

    def _has_existing_output(self, run_dir: Path) -> bool:
        """
        Check if entry has been successfully executed.
        
        Success criteria:
        1. Output file exists (10_output.json or 10_output.txt)
        2. Validation file exists (09_validation.json for Experiment part, or validation_run_1.json for Input part)
        3. Execution record shows completed=True
        
        If execution failed (error.log exists or completed=False), return False to allow retry.
        """
        # Check if execution failed - if so, allow retry
        error_file = run_dir / "error.log"
        if error_file.exists():
            return False  # Failed execution, allow retry
        
        # Check execution record
        record_file = run_dir / "20_execution_record.json"
        if record_file.exists():
            try:
                with record_file.open("r", encoding="utf-8") as f:
                    record = json.load(f)
                # If explicitly marked as not completed, allow retry
                if record.get("completed") is False:
                    return False
            except (json.JSONDecodeError, KeyError):
                pass  # If record is corrupted, check other criteria
        
        # Check for output file (required)
        has_output = (run_dir / "10_output.json").exists() or (run_dir / "10_output.txt").exists()
        if not has_output:
            return False
        
        # Check for validation file (indicates successful completion)
        # Experiment part: 09_validation.json in run_1 directory
        validation_in_run = (run_dir / "09_validation.json").exists()
        # Input part: validation_run_1.json in entry directory (parent of run_1)
        entry_dir = run_dir.parent
        validation_in_entry = (entry_dir / "validation_run_1.json").exists()
        
        # If either validation file exists, consider it successfully completed
        if validation_in_run or validation_in_entry:
            return True
        
        # If output exists but no validation file, still consider it completed
        # (validation might be done separately via baseline_result_processor.py)
        return True

    def _write_input_files(self, run_dir: Path, converted: ConvertedEntry) -> None:
        entry_file = run_dir / "00_entry.json"
        with entry_file.open("w", encoding="utf-8") as f:
            json.dump(converted.original_entry, f, ensure_ascii=False, indent=2)

        prompt_file = run_dir / "01_input_text.txt"
        prompt_file.write_text(converted.prompt_text, encoding="utf-8")

        metadata_file = run_dir / "02_prompt_metadata.json"
        metadata = {
            "entry_id": converted.entry_id,
            "experiment_type": converted.experiment_type,
            "prompt_length": len(converted.prompt_text),
            "generated_with_text_generator": self.converter.use_text_generator,
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }
        with metadata_file.open("w", encoding="utf-8") as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)

    def _persist_output(self, run_dir: Path, result: Any, execution_record: Dict[str, Any]) -> None:
        if isinstance(result, (dict, list)):
            output_file = run_dir / "10_output.json"
            with output_file.open("w", encoding="utf-8") as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
        else:
            output_file = run_dir / "10_output.txt"
            output_file.write_text(str(result), encoding="utf-8")

        execution_record["completed"] = True
        record_file = run_dir / "20_execution_record.json"
        with record_file.open("w", encoding="utf-8") as f:
            json.dump(execution_record, f, ensure_ascii=False, indent=2)

    def _persist_error(self, run_dir: Path, execution_record: Dict[str, Any]) -> None:
        execution_record.setdefault("completed", False)

        record_file = run_dir / "20_execution_record.json"
        with record_file.open("w", encoding="utf-8") as f:
            json.dump(execution_record, f, ensure_ascii=False, indent=2)

        error_file = run_dir / "error.log"
        error_summary = (
            f"[{execution_record.get('start_time', 'unknown')}] "
            f"{execution_record.get('error', 'Unknown error')}\n"
        )
        error_file.write_text(error_summary, encoding="utf-8")


__all__ = ["BaseBaselineRunner"]


