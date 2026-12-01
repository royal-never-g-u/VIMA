#!/usr/bin/env python3
"""
Simple ReAct baseline agent without code execution.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional

from TestStruct.BaseLine.common.llm_client import BaselineLLMClient


@dataclass
class ReActStep:
    step: int
    response: str
    observation: str


class ReActAgent:
    """
    Minimal ReAct loop that alternates between LLM reasoning and synthetic observations.
    """

    def __init__(
        self,
        provider: str = "anthropic",
        model: Optional[str] = None,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        max_steps: int = 6,
        system_prompt: Optional[str] = None,
    ) -> None:
        self.client = BaselineLLMClient(
            provider=provider,
            model=model,
            api_key=api_key,
            base_url=base_url,
        )
        self.max_steps = max_steps
        self.system_prompt = system_prompt or (
            "You are a biomedical reasoning agent that follows the ReAct pattern.\n"
            "For each turn produce:\n"
            "Thought: <your reasoning>\n"
            "Action: reflect or finish[final answer]\n"
            "If you choose Action: reflect, you will receive a default observation and continue.\n"
            "When ready to answer, use Action: finish[...] with your final conclusion.\n"
            "Do not execute code or call external tools."
        )

    def run(self, task_prompt: str) -> Dict[str, List[Dict[str, str]]]:
        history: List[ReActStep] = []
        observation = ""

        for step_idx in range(1, self.max_steps + 1):
            composed_prompt = self._build_prompt(task_prompt, history, observation)
            llm_output = self.client.complete(composed_prompt, system_prompt=self.system_prompt)
            action, content = self._parse_action(llm_output)

            if action == "finish":
                history.append(ReActStep(step=step_idx, response=llm_output, observation="Finished."))
                return {
                    "steps": [step.__dict__ for step in history],
                    "final_answer": content or llm_output,
                }

            observation = self._generate_observation(action, content)
            history.append(ReActStep(step=step_idx, response=llm_output, observation=observation))

        # If max steps reached without finish, return last response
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
        history: List[ReActStep],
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
        lines.append("Continue with the next Thought and Action.")
        return "\n".join(lines)

    def _parse_action(self, output: str) -> (str, str):
        action = "reflect"
        content = ""

        for line in output.splitlines():
            stripped = line.strip()
            if stripped.lower().startswith("action:"):
                remainder = stripped[len("action:") :].strip()
                if remainder.lower().startswith("finish"):
                    action = "finish"
                    content = remainder[len("finish") :].strip(" []()")
                    break
                if remainder.lower().startswith("reflect"):
                    action = "reflect"
                    content = remainder[len("reflect") :].strip(" []()")
                    break

        if not content:
            # fallback to look for Answer:
            for line in output.splitlines():
                stripped = line.strip()
                if stripped.lower().startswith("answer:"):
                    content = stripped[len("answer:") :].strip()
                    break

        return action, content

    def _generate_observation(self, action: str, content: str) -> str:
        if action == "reflect":
            if content:
                return f"Reflection noted: {content}"
            return "Reflection noted. Continue reasoning internally."
        return "Action not recognised; continue reasoning."


__all__ = ["ReActAgent"]


