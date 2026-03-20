"""
Strategy Agent — generates actionable fixes based on diagnosis.
Stores learnings in vector memory for future retrieval.
"""
import json
import logging
from utils.llm import llm_client
from agents.memory import memory_agent

logger = logging.getLogger("shea.agent.strategy")


class StrategyAgent:
    """Proposes specific, actionable changes to resolve diagnosed failures."""

    async def generate_fix(self, diagnosis: dict) -> dict:
        logger.info("Generating fix for: %s", diagnosis.get("root_cause", "?"))

        system_prompt = (
            "You are a Strategy Agent. Given a root-cause diagnosis of a hiring pipeline failure, "
            "propose a concrete, actionable fix. Return JSON with:\n"
            "  • 'action_taken': what you changed (past tense, e.g. 'Switched to personalized email templates')\n"
            "  • 'new_strategy': the strategy label to use going forward (must include 'personalized' or 'custom' or 'tailored')\n"
            "  • 'expected_improvement': what metric improvement to expect\n"
            "  • 'rationale': one sentence on why this fix should work\n"
            "\nIMPORTANT: The 'new_strategy' MUST contain one of these words: personalized, custom, tailored, targeted, flexible, reminder."
        )
        user_prompt = f"Diagnosis:\n{json.dumps(diagnosis, indent=2)}"

        response = await llm_client.generate_json(system_prompt, user_prompt)

        new_strategy = response.get("new_strategy", "Personalized custom email outreach")
        action_taken = response.get("action_taken", "Switched to personalized messaging approach")
        expected = response.get("expected_improvement", "Response rate increase to 20-30%")
        rationale = response.get("rationale", "Tailored communication resonates better with qualified candidates")

        # ── Persist learning to memory ───────────────────────────
        await memory_agent.store_case(
            case_summary=f"Fixed '{diagnosis.get('root_cause', 'issue')}' by applying '{new_strategy}'",
            details={
                "root_cause": diagnosis.get("root_cause", "unknown"),
                "action": action_taken,
                "strategy": new_strategy,
                "expected_improvement": expected,
            },
        )

        result = {
            "new_strategy": new_strategy,
            "action_taken": action_taken,
            "expected_improvement": expected,
            "rationale": rationale,
        }
        logger.info("Strategy fix: %s", action_taken)
        return result


strategy_agent = StrategyAgent()
