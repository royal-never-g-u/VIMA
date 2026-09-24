import json
import re
from typing import Any, Dict, Optional


class LLMWrapper:
    """Stub LLM wrapper used for internal testing.

    This implementation does not call an external model. Instead, it inspects the
    prompt produced by the ReviewAgent and returns a deterministic JSON payload
    that requests a follow-up run with a minimally adjusted configuration. This
    allows us to exercise the self-evolution pipeline (including Run 2 execution)
    during automated tests without requiring actual LLM access.
    """

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        pass

    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.2,
        **_: Any,
    ) -> str:
        config = self._extract_config(prompt)
        corrected_config = dict(config)
        corrected_config.setdefault("review_adjustment", True)

        issues = [
            "Run 1 mismatch detected. Forcing rerun with reviewed configuration."
        ]

        response: Dict[str, Any] = {
            "needs_improvement": True,
            "issues_found": issues,
            "corrected_config": corrected_config,
            "corrections_made": [
                "Added review_adjustment flag to trigger Run 2 execution"
            ],
            "explanation": "Automated stub review recommending a rerun."
        }

        return json.dumps(response)

    @staticmethod
    def _extract_config(prompt: str) -> Dict[str, Any]:
        match = re.search(
            r"### Generated Configuration \(Config - Parse Result\)\s*```json\s*(.*?)\s*```",
            prompt,
            re.DOTALL,
        )
        if not match:
            return {}

        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            return {}

