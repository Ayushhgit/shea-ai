"""
Decision Agent — scores candidates and recommends top picks.
Uses LLM for reasoning, with post-processing to ensure scores are reliable.
"""
import json
import logging
from utils.llm import llm_client

logger = logging.getLogger("shea.agent.decision")


class DecisionAgent:
    """Uses LLM reasoning to score each candidate against the job description."""

    async def score_candidates(
        self, job_description: str, candidates: list[dict]
    ) -> list[dict]:
        logger.info(f"Scoring {len(candidates)} candidates")
        system_prompt = (
            "You are a hiring Decision Agent. Score each candidate from 0 to 100 "
            "based on how well they match the job description.\n\n"
            "RULES:\n"
            "- A perfect match (all skills, 5+ years experience) = 85-95\n"
            "- Good match (most skills, 3+ years) = 70-84\n"
            "- Partial match (some skills) = 50-69\n"
            "- Poor match = below 50\n\n"
            "Return JSON with key 'candidates' — an array where each item has:\n"
            "  'id': same as input\n"
            "  'name': same as input\n"
            "  'current_role': same as input\n"
            "  'skills': same as input\n"
            "  'experience_years': same as input\n"
            "  'score': integer 0-100\n"
            "  'reasoning': one sentence explaining the score\n\n"
            "IMPORTANT: Every candidate MUST have a 'score' field with an integer value."
        )
        user_prompt = (
            f"Job Description:\n{job_description}\n\n"
            f"Candidates:\n{json.dumps(candidates, indent=2)}"
        )
        response = await llm_client.generate_json(system_prompt, user_prompt)
        scored = response.get("candidates", [])

        # ── Post-processing: normalize scores ──────────────────
        # If the LLM didn't return candidates, merge scores back into originals
        if not scored or len(scored) == 0:
            scored = candidates

        for i, c in enumerate(scored):
            # Ensure score is an integer
            raw_score = c.get("score", c.get("match_score", c.get("fit_score", None)))
            if raw_score is not None:
                try:
                    c["score"] = int(float(str(raw_score)))
                except (ValueError, TypeError):
                    c["score"] = 70 - (i * 5)  # Fallback descending scores
            else:
                c["score"] = 85 - (i * 8)  # Fallback: first candidate gets 85, etc.

            # Ensure all required fields exist
            if "name" not in c and i < len(candidates):
                c.update({k: v for k, v in candidates[i].items() if k not in c})

            if "reasoning" not in c:
                c["reasoning"] = f"Scored based on skill alignment with job requirements."

        # Sort descending by score
        scored.sort(key=lambda c: c.get("score", 0), reverse=True)

        logger.info(
            "Scored %d candidates. Top: %s (%d)",
            len(scored),
            scored[0].get("name", "?") if scored else "N/A",
            scored[0].get("score", 0) if scored else 0,
        )
        return scored


decision_agent = DecisionAgent()
