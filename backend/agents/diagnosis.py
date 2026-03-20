"""
Diagnosis Agent — performs structured root-cause analysis with memory context.
"""
import json
import logging
from utils.llm import llm_client
from agents.memory import memory_agent

logger = logging.getLogger("shea.agent.diagnosis")


class DiagnosisAgent:
    """Determines root cause using execution data, critic feedback, and past cases."""

    async def diagnose(
        self, execution_result: dict, critic_evaluation: dict
    ) -> dict:
        logger.info("Starting root-cause analysis …")
        past_cases = await memory_agent.retrieve_similar_cases(
            f"Hiring pipeline failure: {critic_evaluation.get('reason', '')}"
        )

        system_prompt = (
            "You are a Diagnosis Agent performing root-cause analysis on a hiring pipeline failure. "
            "Analyze the execution metrics, critic evaluation, and any similar past cases. "
            "Return JSON with:\n"
            "  • 'root_cause': a concise label (e.g. 'Generic Email Templates')\n"
            "  • 'explanation': 2-3 sentences explaining why the failure occurred\n"
            "  • 'contributing_factors': list of strings\n"
            "  • 'recommended_area': which part of the pipeline to fix (e.g. 'email_content', 'candidate_filtering', 'scheduling')"
        )
        user_prompt = (
            f"Execution Result:\n{json.dumps(execution_result, indent=2)}\n\n"
            f"Critic Evaluation:\n{json.dumps(critic_evaluation, indent=2)}\n\n"
            f"Similar Past Cases:\n{json.dumps(past_cases, indent=2) if past_cases else 'No prior cases found.'}"
        )

        response = await llm_client.generate_json(system_prompt, user_prompt)

        result = {
            "root_cause": response.get("root_cause", "Undetermined"),
            "explanation": response.get("explanation", "Unable to determine root cause with available data."),
            "contributing_factors": response.get("contributing_factors", []),
            "recommended_area": response.get("recommended_area", "email_content"),
            "past_cases_consulted": len(past_cases) if past_cases else 0,
        }

        logger.info("Diagnosis: %s → recommended fix area: %s", result["root_cause"], result["recommended_area"])
        return result


diagnosis_agent = DiagnosisAgent()
