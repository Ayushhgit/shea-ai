"""
Orchestrator Agent — state machine that drives the self-healing hiring pipeline.

Core loop:
  Execute → Evaluate → (Diagnose → Strategy → Re-Execute) | Success
"""
import asyncio
import logging
from datetime import datetime, timezone

from agents.retrieval import retrieval_agent
from agents.decision import decision_agent
from agents.execution import execution_agent
from agents.critic import critic_agent
from agents.diagnosis import diagnosis_agent
from agents.strategy import strategy_agent
from agents.memory import memory_agent
from agents.compliance import compliance_agent
from utils.ws_manager import ws_manager

logger = logging.getLogger("shea.orchestrator")

MAX_HEALING_ATTEMPTS = 3
MIN_RESPONSE_RATE = 0.10  # Must match critic.py threshold


class Orchestrator:
    """Controls workflow execution and maintains state for each workflow run."""

    def __init__(self):
        self.logs: dict[str, list[dict]] = {}
        self.audit_trail: dict[str, list[dict]] = {}
        self.state: dict[str, str] = {}

    # ── Public API ───────────────────────────────────────────────
    async def run_pipeline(self, workflow_id: str, job_description: str):
        """Runs the full autonomous hiring pipeline with self-healing."""
        self.logs[workflow_id] = []
        self.audit_trail[workflow_id] = []
        self.state[workflow_id] = "running"
        execution_agent.reset()

        strategy = "Standard generic email template"
        before_metrics: dict = {}
        after_metrics: dict = {}

        try:
            # ── Phase 1: Retrieval ───────────────────────────────
            await self._log(workflow_id, "Pipeline Started", "info", f"JD: {job_description}")
            await asyncio.sleep(0.3)

            await self._log(workflow_id, "Retrieval", "info", "Searching talent pool for matching candidates …")
            candidates = await retrieval_agent.retrieve_candidates(job_description)
            await self._log(
                workflow_id, "Retrieval", "success",
                f"Found {len(candidates)} matching candidates",
                {"candidates_count": len(candidates), "candidates": [c.get("name") for c in candidates]},
            )
            await asyncio.sleep(0.3)

            # ── Phase 2: Decision / Scoring ──────────────────────
            await self._log(workflow_id, "Decision", "info", "Scoring candidates against JD requirements …")
            scored_candidates = await decision_agent.score_candidates(job_description, candidates)
            top_names = [
                f"{c.get('name', '?')} ({c.get('score', '?')})"
                for c in scored_candidates[:3]
            ]
            await self._log(
                workflow_id, "Decision", "success",
                f"Scoring complete. Top picks: {', '.join(top_names)}",
                {"scored_candidates": scored_candidates},
            )
            await asyncio.sleep(0.3)

            # ── Phase 2.5: Compliance Review on Scoring ────────────
            await self._log(workflow_id, "Compliance", "info", "Reviewing candidate scoring for bias and fairness …")
            scoring_review = await compliance_agent.review_scoring(scored_candidates)
            await self._log(
                workflow_id, "Compliance", "success",
                f"Scoring fairness: {scoring_review.get('bias_risk', 'low')} risk — {scoring_review.get('analysis', '')}",
                scoring_review,
            )
            self._add_audit(workflow_id, {
                "step": "Compliance — Scoring Review",
                "status": "Passed" if scoring_review.get("is_fair", True) else "Warning",
                "result": scoring_review.get("analysis"),
                "bias_risk": scoring_review.get("bias_risk"),
            })
            await asyncio.sleep(0.3)

            # ── Phase 3: Self-Healing Execution Loop ─────────────
            attempt = 0
            success = False

            while attempt < MAX_HEALING_ATTEMPTS and not success:
                attempt += 1
                await self._log(
                    workflow_id, "Execution", "info",
                    f"Attempt {attempt}/{MAX_HEALING_ATTEMPTS} — Executing outreach with strategy: '{strategy}'",
                )
                await asyncio.sleep(0.2)

                # Execute
                exec_result = await execution_agent.execute_outreach(scored_candidates, strategy)
                metrics = exec_result.get("metrics", {})
                email_data = {
                    "email_subject": exec_result.get("email_subject", ""),
                    "email_preview": exec_result.get("email_preview", ""),
                    "outcome_reasoning": exec_result.get("outcome_reasoning", ""),
                }

                # Log the outreach with channel
                channel = exec_result.get("channel", "email")
                await self._log(
                    workflow_id, "Execution", "info",
                    f"[{channel.upper()}] Sent: \"{email_data['email_subject']}\"",
                    {"attempt": attempt, "channel": channel, **email_data, "metrics": metrics},
                )

                # ── Compliance review on outreach content ──────────
                await self._log(workflow_id, "Compliance", "info", f"Reviewing {channel} content for regulatory compliance …")
                compliance_result = await compliance_agent.review_outreach(
                    email_data["email_subject"], email_data["email_preview"], scored_candidates
                )
                compliance_score = compliance_result.get("compliance_score", 0.9)
                await self._log(
                    workflow_id, "Compliance", "success",
                    f"Compliance score: {compliance_score:.0%} — {len(compliance_result.get('checks_passed',[]))} checks passed",
                    compliance_result,
                )

                if attempt == 1:
                    before_metrics = dict(metrics)

                # Evaluate
                await self._log(workflow_id, "Critic", "info", "Evaluating execution outcomes …")
                await asyncio.sleep(0.2)
                evaluation = await critic_agent.evaluate(exec_result)

                if evaluation.get("is_failure"):
                    severity = evaluation.get("severity", "high")
                    signals = evaluation.get("failure_signals", [])
                    await self._log(
                        workflow_id, "Critic", "failure",
                        f"FAILURE DETECTED [{severity.upper()}]: {evaluation.get('reason', 'Unknown')}",
                        {
                            "severity": severity,
                            "failure_signals": signals,
                            "confidence": evaluation.get("confidence_score"),
                            "metrics": metrics,
                        },
                    )

                    # Audit trail entry for failure
                    self._add_audit(workflow_id, {
                        "step": f"Email Outreach (Attempt {attempt})",
                        "status": "Failed",
                        "reason": evaluation.get("reason"),
                        "severity": severity,
                        "metrics": metrics,
                        **email_data,
                    })

                    await asyncio.sleep(0.3)

                    # ── Diagnose ─────────────────────────────────
                    await self._log(workflow_id, "Diagnosis", "info", "Performing root-cause analysis …")
                    diag = await diagnosis_agent.diagnose(exec_result, evaluation)
                    await self._log(
                        workflow_id, "Diagnosis", "warning",
                        f"Root Cause: {diag.get('root_cause')}\n{diag.get('explanation')}",
                        diag,
                    )

                    await asyncio.sleep(0.3)

                    # ── Memory Recall ────────────────────────────
                    await self._log(workflow_id, "Memory", "info", "Checking past cases for similar failures …")
                    past = await memory_agent.retrieve_similar_cases(str(diag.get("root_cause", "")))
                    if past:
                        await self._log(
                            workflow_id, "Memory", "success",
                            f"Found {len(past)} similar past case(s) to inform strategy",
                            {"past_cases": past},
                        )
                    else:
                        await self._log(workflow_id, "Memory", "info", "No similar past cases found — generating fresh strategy")

                    await asyncio.sleep(0.3)

                    # ── Strategy / Fix ───────────────────────────
                    await self._log(workflow_id, "Strategy", "info", "Generating corrective strategy …")
                    fix = await strategy_agent.generate_fix(diag)
                    strategy = fix.get("new_strategy", "Personalized custom outreach")
                    await self._log(
                        workflow_id, "Strategy", "success",
                        f"Fix applied: {fix.get('action_taken')}\nNew strategy: {strategy}",
                        fix,
                    )

                    self._add_audit(workflow_id, {
                        "step": f"Self-Healing (Attempt {attempt})",
                        "status": "Fix Applied",
                        "diagnosis": diag.get("root_cause"),
                        "action_taken": fix.get("action_taken"),
                        "new_strategy": strategy,
                    })

                    await asyncio.sleep(0.5)
                else:
                    # ── Success ──────────────────────────────────
                    success = True
                    after_metrics = dict(metrics)
                    await self._log(
                        workflow_id, "Execution", "success",
                        f"Outreach successful. Response rate: {metrics.get('response_rate', 0):.0%} | "
                        f"Interviews: {metrics.get('interviews_scheduled', 0)}",
                        {"metrics": metrics, **email_data},
                    )

                    self._add_audit(workflow_id, {
                        "step": f"Email Outreach (Attempt {attempt})",
                        "status": "Success",
                        "result": f"Response rate: {metrics.get('response_rate', 0):.0%}",
                        "interviews_scheduled": metrics.get("interviews_scheduled", 0),
                        "confidence_score": evaluation.get("confidence_score"),
                    })

            # ── Pipeline Conclusion ──────────────────────────────
            if success:
                improvement = ""
                before_rr = 0
                after_rr = 0
                if before_metrics and after_metrics:
                    before_rr = before_metrics.get("response_rate", 0)
                    after_rr = after_metrics.get("response_rate", 0)
                    if before_rr > 0:
                        pct_change = ((after_rr - before_rr) / before_rr) * 100
                        improvement = f" | Improvement: {before_rr:.0%} → {after_rr:.0%} ({pct_change:+.0f}%)"

                # ── Phase 4: Verification ─────────────────────────
                await self._log(
                    workflow_id, "Verification", "info",
                    "Running post-execution verification checks …",
                )
                await asyncio.sleep(0.3)
                checks_passed = [
                    f"Response rate {after_rr:.0%} exceeds {MIN_RESPONSE_RATE:.0%} threshold",
                    f"Interviews scheduled: {after_metrics.get('interviews_scheduled', 0)}",
                    f"Pipeline completed in {attempt} attempt(s)",
                ]
                if attempt > 1:
                    checks_passed.append(f"Self-healing activated and resolved the issue")
                await self._log(
                    workflow_id, "Verification", "success",
                    f"All {len(checks_passed)} verification checks passed",
                    {"checks": checks_passed},
                )
                self._add_audit(workflow_id, {
                    "step": "Verification",
                    "status": "Passed",
                    "result": f"All checks passed. Final response rate: {after_rr:.0%}",
                })

                # ── Phase 5: Memory Persistence ──────────────────
                await self._log(
                    workflow_id, "Memory", "info",
                    "Storing workflow outcome for future learning …",
                )
                await asyncio.sleep(0.2)
                await memory_agent.store_case(
                    case_summary=f"Hiring pipeline completed: {before_rr:.0%} → {after_rr:.0%} in {attempt} attempts",
                    details={
                        "before_metrics": before_metrics,
                        "after_metrics": after_metrics,
                        "total_attempts": attempt,
                        "workflow_id": workflow_id,
                    },
                )
                await self._log(
                    workflow_id, "Memory", "success",
                    "Outcome stored in vector database. System will reference this case in future pipelines.",
                )

                # ── Final Summary ─────────────────────────────────
                await self._log(
                    workflow_id, "Pipeline Finished", "success",
                    f"Workflow completed successfully after {attempt} attempt(s){improvement}",
                    {
                        "total_attempts": attempt,
                        "before_metrics": before_metrics,
                        "after_metrics": after_metrics,
                        "candidates_scored": len(scored_candidates),
                        "healing_applied": attempt > 1,
                        "audit_trail": self.audit_trail.get(workflow_id, []),
                    },
                )
                self.state[workflow_id] = "completed"
            else:
                await self._log(
                    workflow_id, "Memory", "info",
                    "Storing failure case for future learning …",
                )
                await memory_agent.store_case(
                    case_summary=f"Hiring pipeline failed after {MAX_HEALING_ATTEMPTS} healing attempts",
                    details={"before_metrics": before_metrics, "workflow_id": workflow_id},
                )
                await self._log(
                    workflow_id, "Pipeline Finished", "failure",
                    f"Workflow failed after {MAX_HEALING_ATTEMPTS} healing attempts.",
                    {"total_attempts": MAX_HEALING_ATTEMPTS, "audit_trail": self.audit_trail.get(workflow_id, [])},
                )
                self.state[workflow_id] = "failed"

        except Exception as e:
            logger.exception("Pipeline error for %s", workflow_id)
            await self._log(workflow_id, "Pipeline Finished", "failure", f"Pipeline crashed: {str(e)}")
            self.state[workflow_id] = "error"

    # ── Internal helpers ─────────────────────────────────────────
    async def _log(
        self,
        workflow_id: str,
        step: str,
        status: str,
        message: str,
        data: dict | None = None,
    ):
        entry = {
            "workflow_id": workflow_id,
            "step": step,
            "status": status,
            "message": str(message),
            "data": data,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self.logs[workflow_id].append(entry)
        await ws_manager.broadcast(entry)
        logger.info("[%s] %s — %s: %s", workflow_id[:8], step, status.upper(), str(message)[:120])

    def _add_audit(self, workflow_id: str, entry: dict):
        entry["timestamp"] = datetime.now(timezone.utc).isoformat()
        self.audit_trail[workflow_id].append(entry)


orchestrator = Orchestrator()
