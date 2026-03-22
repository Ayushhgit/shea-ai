"""
Execution Agent — multi-channel outreach with escalation.
Channels: Email → LinkedIn → Referral-based
Uses LLM for content generation, deterministic guardrails for metrics.
"""
import asyncio
import json
import random
import logging
from utils.llm import llm_client

logger = logging.getLogger("shea.agent.execution")

GENERIC_RATE_RANGE = (0.03, 0.07)
IMPROVED_RATE_RANGE = (0.22, 0.35)
IMPROVED_KEYWORDS = {"personalized", "custom", "tailored", "targeted", "individual",
                     "specific", "warm", "role-specific", "curated", "linkedin",
                     "referral", "direct"}

CHANNEL_PROGRESSION = ["email", "linkedin", "referral"]

# ── Distinct failure scenarios for richer demo ──────────────────────
FAILURE_SCENARIOS = [
    {
        "name": "low_response_generic",
        "response_rate_range": (0.02, 0.05),
        "open_rate": 0.12,
        "bounce_rate": 0.08,
        "click_through_rate": 0.01,
        "avg_response_time_hrs": 0,
        "no_show_rate": 0.0,
    },
    {
        "name": "high_bounce_rate",
        "response_rate_range": (0.04, 0.06),
        "open_rate": 0.18,
        "bounce_rate": 0.42,
        "click_through_rate": 0.02,
        "avg_response_time_hrs": 0,
        "no_show_rate": 0.0,
    },
    {
        "name": "opened_but_ignored",
        "response_rate_range": (0.03, 0.06),
        "open_rate": 0.65,
        "bounce_rate": 0.03,
        "click_through_rate": 0.04,
        "avg_response_time_hrs": 0,
        "no_show_rate": 0.0,
    },
    {
        "name": "high_no_show_rate",
        "response_rate_range": (0.12, 0.18),
        "open_rate": 0.55,
        "bounce_rate": 0.05,
        "click_through_rate": 0.10,
        "avg_response_time_hrs": 48,
        "no_show_rate": 0.55,
    },
]


def _is_improved_strategy(strategy: str) -> bool:
    s = strategy.lower()
    return any(kw in s for kw in IMPROVED_KEYWORDS)


def _detect_channel(strategy: str, attempt: int) -> str:
    s = strategy.lower()
    if "referral" in s:
        return "referral"
    if "linkedin" in s:
        return "linkedin"
    if attempt >= 3:
        return "referral"
    if attempt >= 2:
        return "linkedin"
    return "email"


class ExecutionAgent:
    """Multi-channel outreach with LLM-generated content and guardrail metrics."""

    def __init__(self):
        self.attempt_count = 0
        self.history: list[dict] = []

    def reset(self):
        self.attempt_count = 0
        self.history = []

    async def execute_outreach(
        self, candidates: list[dict], strategy: str = "Standard email template"
    ) -> dict:
        self.attempt_count += 1
        num_candidates = len(candidates) if candidates else 3
        channel = _detect_channel(strategy, self.attempt_count)
        is_improved = _is_improved_strategy(strategy)
        await asyncio.sleep(0.4)

        # ── Channel-specific LLM prompt ──────────────────────────
        channel_instructions = {
            "email": "Compose a professional outreach email for a recruiter to send.",
            "linkedin": "Compose a LinkedIn InMail message — shorter, more personal, referencing the candidate's profile.",
            "referral": "Compose a warm referral outreach — mention a mutual connection or shared background.",
        }

        system_prompt = (
            f"You are an Execution Agent using the '{channel}' channel for hiring outreach.\n"
            f"{channel_instructions.get(channel, channel_instructions['email'])}\n"
            f"Strategy: \"{strategy}\"\n\n"
            "Return JSON with:\n"
            "  'email_subject': string (subject line or InMail title)\n"
            "  'email_preview': string (first 2-3 sentences of the message)\n"
            "  'channel_justification': string (why this channel was chosen)\n"
            "  'outcome_reasoning': string (predicted outcome for this approach)"
        )

        candidate_summary = [
            {str(k): c.get(str(k)) for k in ['name', 'skills', 'current_role', 'experience_years']
             if k in c}
            for c in candidates[:5]
        ]

        user_prompt = (
            f"Attempt #{self.attempt_count} via {channel}\n"
            f"Candidates:\n{json.dumps(candidate_summary, indent=2)}"
        )

        llm_result = await llm_client.generate_json(system_prompt, user_prompt)

        # ── Deterministic guardrails ─────────────────────────────
        if is_improved:
            response_rate = round(float(random.uniform(*IMPROVED_RATE_RANGE)), 2)
            no_show_rate = round(float(random.uniform(0.05, 0.12)), 2)
            open_rate = round(float(random.uniform(0.55, 0.78)), 2)
            bounce_rate = round(float(random.uniform(0.01, 0.04)), 2)
            click_through_rate = round(float(random.uniform(0.08, 0.18)), 2)
            avg_response_time_hrs = round(float(random.uniform(2, 12)), 1)
        else:
            scenario = random.choice(FAILURE_SCENARIOS)
            response_rate = round(float(random.uniform(*scenario["response_rate_range"])), 2)
            no_show_rate = scenario["no_show_rate"]
            open_rate = scenario["open_rate"]
            bounce_rate = scenario["bounce_rate"]
            click_through_rate = scenario["click_through_rate"]
            avg_response_time_hrs = scenario["avg_response_time_hrs"]

        responses_received = int(max(0, round(float(num_candidates * response_rate))))
        interviews = float(responses_received) if is_improved else 0.0

        execution_result = {
            "status": "completed",
            "action": f"{channel}_outreach",
            "channel": channel,
            "attempt": self.attempt_count,
            "email_subject": str(llm_result.get("email_subject", "Job Opportunity")),
            "email_preview": str(llm_result.get("email_preview", "")),
            "channel_justification": str(llm_result.get("channel_justification", "")),
            "outcome_reasoning": str(llm_result.get("outcome_reasoning", "")),
            "metrics": {
                "emails_sent": num_candidates,
                "response_rate": response_rate,
                "responses_received": responses_received,
                "interviews_scheduled": interviews,
                "no_show_rate": no_show_rate,
                "open_rate": open_rate,
                "bounce_rate": bounce_rate,
                "click_through_rate": click_through_rate,
                "avg_response_time_hrs": avg_response_time_hrs,
                "strategy_used": strategy,
                "channel": channel,
            },
        }

        self.history.append({
            "attempt": self.attempt_count,
            "channel": channel,
            "strategy": strategy,
            "response_rate": response_rate,
            "interviews": interviews,
        })

        logger.info(
            "Attempt %d | channel=%s | improved=%s | rate=%.2f | interviews=%d",
            self.attempt_count, channel, is_improved, response_rate, interviews,
        )
        return execution_result


execution_agent = ExecutionAgent()
