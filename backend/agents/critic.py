"""
Critic Agent — evaluates execution outcomes against success thresholds.
Multiple failure signals are checked independently.
"""
import json
import logging
from utils.llm import llm_client

logger = logging.getLogger("shea.agent.critic")

# ── Thresholds ───────────────────────────────────────────────────────
MIN_RESPONSE_RATE = 0.10
MAX_NO_SHOW_RATE = 0.40
MAX_BOUNCE_RATE = 0.30
MIN_INTERVIEWS = 1


class CriticAgent:
    """Evaluates execution results and emits structured failure signals."""

    async def evaluate(self, execution_result: dict) -> dict:
        metrics = execution_result.get("metrics", {})
        response_rate = metrics.get("response_rate", 0)
        no_show_rate = metrics.get("no_show_rate", 0)
        interviews = metrics.get("interviews_scheduled", 0)
        bounce_rate = metrics.get("bounce_rate", 0)
        open_rate = metrics.get("open_rate", 0)

        # ── Deterministic checks first (fast, reliable) ──────────
        failure_signals: list[str] = []
        if response_rate < MIN_RESPONSE_RATE:
            failure_signals.append(f"Low response rate ({response_rate:.0%} < {MIN_RESPONSE_RATE:.0%})")
        if no_show_rate > MAX_NO_SHOW_RATE:
            failure_signals.append(f"High no-show rate ({no_show_rate:.0%} > {MAX_NO_SHOW_RATE:.0%})")
        if bounce_rate > MAX_BOUNCE_RATE:
            failure_signals.append(f"High bounce rate ({bounce_rate:.0%} > {MAX_BOUNCE_RATE:.0%}) — possible deliverability issue")
        if open_rate > 0.50 and response_rate < 0.08:
            failure_signals.append(f"Opened but ignored ({open_rate:.0%} open, {response_rate:.0%} reply) — content not compelling")
        if interviews < MIN_INTERVIEWS and response_rate >= MIN_RESPONSE_RATE:
            failure_signals.append(f"Not enough interviews scheduled ({interviews})")

        is_failure = len(failure_signals) > 0

        # ── LLM-powered nuanced evaluation ───────────────────────
        system_prompt = (
            "You are a Critic Agent in an enterprise hiring pipeline. "
            "Evaluate the execution metrics below. Provide:\n"
            "  • 'is_failure': boolean\n"
            "  • 'reason': a concise explanation\n"
            "  • 'failure_signals': list of specific signal strings\n"
            "  • 'confidence_score': float 0-1\n"
            "  • 'severity': 'low' | 'medium' | 'high' | 'critical'\n"
            "Return only valid JSON."
        )
        user_prompt = (
            f"Execution Result:\n{json.dumps(execution_result, indent=2)}\n\n"
            f"Deterministic failure signals detected: {failure_signals or 'None'}"
        )

        llm_eval = await llm_client.generate_json(system_prompt, user_prompt)

        result = {
            "is_failure": llm_eval.get("is_failure", is_failure),
            "reason": llm_eval.get("reason", "; ".join(failure_signals) if failure_signals else "All metrics within acceptable range"),
            "failure_signals": llm_eval.get("failure_signals", failure_signals),
            "confidence_score": llm_eval.get("confidence_score", 0.85 if is_failure else 0.92),
            "severity": llm_eval.get("severity", "high" if is_failure else "low"),
            "metrics_snapshot": metrics,
        }

        logger.info(
            "Critic verdict: %s (confidence=%.2f, severity=%s)",
            "FAILURE" if result["is_failure"] else "SUCCESS",
            result["confidence_score"],
            result["severity"],
        )
        return result


critic_agent = CriticAgent()
