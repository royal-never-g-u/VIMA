#!/usr/bin/env python3
"""
Utility to execute Python code snippets for baseline agents.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path


@dataclass
class ExecutionResult:
    returncode: int
    stdout: str
    stderr: str
    timeout: bool = False


def run_python_snippet(code: str, timeout: int = 300) -> ExecutionResult:  # Default 5 minutes for FBA
    """
    Execute Python code in a temporary file and capture output.
    Sets working directory to project root so downloads/ directory is accessible.
    """
    # Get project root (3 levels up from this file: common -> BaseLine -> TestStruct -> BioLLM)
    current_file = Path(__file__).resolve()
    project_root = current_file.parents[3]
    
    tmp_file = tempfile.NamedTemporaryFile("w", suffix=".py", delete=False)
    try:
        tmp_file.write(code)
        tmp_file.flush()
        tmp_file.close()

        completed = subprocess.run(
            [sys.executable, tmp_file.name],
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=str(project_root),  # Set working directory to project root
        )
        return ExecutionResult(
            returncode=completed.returncode,
            stdout=completed.stdout,
            stderr=completed.stderr,
            timeout=False,
        )
    except subprocess.TimeoutExpired as exc:
        # Handle bytes type stdout/stderr from TimeoutExpired
        # Even with text=True, TimeoutExpired may return bytes in some cases
        stdout_str = ""
        if exc.stdout is not None:
            if isinstance(exc.stdout, bytes):
                stdout_str = exc.stdout.decode("utf-8", errors="replace")
            else:
                stdout_str = str(exc.stdout)
        
        stderr_str = "Execution timed out."
        if exc.stderr is not None:
            if isinstance(exc.stderr, bytes):
                stderr_str = exc.stderr.decode("utf-8", errors="replace")
            else:
                stderr_str = str(exc.stderr)
        
        return ExecutionResult(
            returncode=-1,
            stdout=stdout_str,
            stderr=stderr_str,
            timeout=True,
        )
    finally:
        try:
            os.unlink(tmp_file.name)
        except OSError:
            pass


__all__ = ["run_python_snippet", "ExecutionResult"]


