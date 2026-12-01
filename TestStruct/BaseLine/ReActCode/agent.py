#!/usr/bin/env python3
"""
ReAct baseline with code execution support.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from TestStruct.BaseLine.common.code_executor import ExecutionResult, run_python_snippet
from TestStruct.BaseLine.common.llm_client import BaselineLLMClient


@dataclass
class ReActCodeStep:
    step: int
    response: str
    observation: str
    action: str
    payload: Optional[str]
    execution: Optional[Dict[str, str]]


class ReActCodeAgent:
    """
    ReAct loop with support for executing Python snippets.
    """

    def __init__(
        self,
        provider: str = "anthropic",
        model: Optional[str] = None,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        max_steps: int = 6,
        system_prompt: Optional[str] = None,
        execution_timeout: int = 15,
    ) -> None:
        self.client = BaselineLLMClient(
            provider=provider,
            model=model,
            api_key=api_key,
            base_url=base_url,
        )
        self.max_steps = max_steps
        self.execution_timeout = execution_timeout
        self.system_prompt = system_prompt or (
            "You are a biomedical ReAct agent with access to a Python execution tool.\n"
            "At each turn output:\n"
            "Thought: <reasoning>\n"
            "Action: one of {code, reflect, finish[final answer]}\n"
            "If you choose Action: code, include a Python code block using triple backticks.\n"
            "Use the code tool to perform calculations; avoid destructive operations.\n"
            "When ready to answer, use Action: finish[...] with your final conclusion."
        )

    def run(self, task_prompt: str) -> Dict[str, List[Dict[str, Optional[str]]]]:
        history: List[ReActCodeStep] = []
        observation = ""

        for step_idx in range(1, self.max_steps + 1):
            composed_prompt = self._build_prompt(task_prompt, history, observation)
            llm_output = self.client.complete(composed_prompt, system_prompt=self.system_prompt)
            action, payload = self._parse_action(llm_output)

            if action == "finish":
                history.append(
                    ReActCodeStep(
                        step=step_idx,
                        response=llm_output,
                        observation="Finished.",
                        action=action,
                        payload=payload,
                        execution=None,
                    )
                )
                return {
                    "steps": [step.__dict__ for step in history],
                    "final_answer": payload or llm_output,
                }

            execution_info = None
            if action == "code" and payload:
                execution_result = run_python_snippet(payload, timeout=self.execution_timeout)
                execution_info = {
                    "returncode": str(execution_result.returncode),
                    "stdout": execution_result.stdout,
                    "stderr": execution_result.stderr,
                    "timeout": str(execution_result.timeout),
                }
                observation = self._summarise_execution(execution_result)
            else:
                observation = self._generate_observation(action, payload)

            history.append(
                ReActCodeStep(
                    step=step_idx,
                    response=llm_output,
                    observation=observation,
                    action=action,
                    payload=payload,
                    execution=execution_info,
                )
            )

        fallback_answer = history[-1].response if history else ""
        return {
            "steps": [step.__dict__ for step in history],
            "final_answer": fallback_answer,
            "status": "max_steps_reached",
        }

    # ------------------------------------------------------------------ #
    def _build_prompt(
        self,
        task_prompt: str,
        history: List[ReActCodeStep],
        latest_observation: str,
    ) -> str:
        lines = [
            "## Task",
            task_prompt,
            "",
            "## Dialogue Log",
        ]

        if not history:
            lines.append("(no previous steps)")
        else:
            for step in history:
                lines.append(f"Step {step.step}:")
                lines.append(step.response.strip())
                if step.observation:
                    lines.append(f"Observation: {step.observation.strip()}")
                lines.append("")

        if latest_observation and (not history or history[-1].observation != latest_observation):
            lines.append(f"Latest observation: {latest_observation.strip()}")

        lines.append("")
        lines.append(
            "If you choose Action: code, wrap the snippet inside ```python ... ``` so it can be executed."
        )
        lines.append("Continue with the next Thought and Action.")
        return "\n".join(lines)

    def _parse_action(self, output: str) -> Tuple[str, Optional[str]]:
        action = "reflect"
        payload: Optional[str] = None

        for line in output.splitlines():
            stripped = line.strip()
            if stripped.lower().startswith("action:"):
                remainder = stripped[len("action:") :].strip()
                lowered = remainder.lower()
                if lowered.startswith("finish"):
                    action = "finish"
                    payload = remainder[len("finish") :].strip(" []()")
                    break
                if lowered.startswith("code"):
                    action = "code"
                    payload = self._extract_code_block(output)
                    break
                if lowered.startswith("reflect"):
                    action = "reflect"
                    payload = remainder[len("reflect") :].strip(" []()")
                    break

        if action == "finish" and not payload:
            for line in output.splitlines():
                stripped = line.strip()
                if stripped.lower().startswith("answer:"):
                    payload = stripped[len("answer:") :].strip()
                    break

        return action, payload

    def _extract_code_block(self, output: str) -> Optional[str]:
        match = re.search(r"```python(.*?)```", output, re.DOTALL | re.IGNORECASE)
        if match:
            return match.group(1).strip()
        # fallback to generic triple backticks
        match = re.search(r"```(.*?)```", output, re.DOTALL)
        if match:
            return match.group(1).strip()
        return None

    def _summarise_execution(self, result: ExecutionResult) -> str:
        summary = []
        if result.timeout:
            summary.append("Execution timed out.")
        else:
            summary.append(f"Return code: {result.returncode}")
        if result.stdout:
            stdout = result.stdout.strip()
            if len(stdout) > 400:
                stdout = stdout[:400] + "... (truncated)"
            summary.append(f"stdout: {stdout}")
        if result.stderr:
            stderr = result.stderr.strip()
            if len(stderr) > 400:
                stderr = stderr[:400] + "... (truncated)"
            summary.append(f"stderr: {stderr}")
        if not summary:
            summary.append("Execution produced no output.")
        return " | ".join(summary)

    def _generate_observation(self, action: str, payload: Optional[str]) -> str:
        if action == "reflect":
            if payload:
                return f"Reflection noted: {payload}"
            return "Reflection noted. Continue reasoning."
        return "Action not recognised; continue reasoning."


__all__ = ["ReActCodeAgent"]


