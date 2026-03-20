"""
Retrieval Agent — fetches and filters candidate profiles using LLM-based semantic matching.
Uses a richer 10-candidate dataset with diverse profiles.
"""
import json
import logging
from utils.llm import llm_client

logger = logging.getLogger("shea.agent.retrieval")

# ── Rich candidate database (simulates an enterprise ATS) ────────────
CANDIDATE_POOL = [
    {
        "id": 1, "name": "Alice Smith", "email": "alice.smith@email.com",
        "current_role": "Senior Backend Engineer", "experience_years": 6,
        "skills": ["Python", "FastAPI", "PostgreSQL", "Docker", "AWS"],
        "education": "MS Computer Science, Stanford",
        "location": "San Francisco, CA",
        "availability": "2 weeks notice",
    },
    {
        "id": 2, "name": "Bob Johnson", "email": "bob.johnson@email.com",
        "current_role": "Full Stack Developer", "experience_years": 4,
        "skills": ["Python", "React", "Node.js", "MongoDB", "GCP"],
        "education": "BS Software Engineering, MIT",
        "location": "New York, NY",
        "availability": "Immediate",
    },
    {
        "id": 3, "name": "Charlie Davis", "email": "charlie.davis@email.com",
        "current_role": "ML Engineer", "experience_years": 5,
        "skills": ["Python", "PyTorch", "FastAPI", "Kubernetes", "MLOps"],
        "education": "MS AI/ML, Carnegie Mellon",
        "location": "Seattle, WA",
        "availability": "1 month notice",
    },
    {
        "id": 4, "name": "Diana Patel", "email": "diana.patel@email.com",
        "current_role": "DevOps Engineer", "experience_years": 7,
        "skills": ["AWS", "Terraform", "Python", "CI/CD", "Kubernetes"],
        "education": "BS Computer Science, Georgia Tech",
        "location": "Austin, TX",
        "availability": "2 weeks notice",
    },
    {
        "id": 5, "name": "Eduardo Reyes", "email": "eduardo.reyes@email.com",
        "current_role": "Data Engineer", "experience_years": 3,
        "skills": ["Python", "Spark", "SQL", "Airflow", "dbt"],
        "education": "MS Data Science, UC Berkeley",
        "location": "Chicago, IL",
        "availability": "Immediate",
    },
    {
        "id": 6, "name": "Fatima Al-Hassan", "email": "fatima.alhassan@email.com",
        "current_role": "Platform Engineer", "experience_years": 8,
        "skills": ["Go", "Python", "Kubernetes", "gRPC", "Microservices"],
        "education": "MS Distributed Systems, ETH Zurich",
        "location": "Remote (Dubai)",
        "availability": "3 weeks notice",
    },
    {
        "id": 7, "name": "George Chen", "email": "george.chen@email.com",
        "current_role": "AI Research Engineer", "experience_years": 5,
        "skills": ["Python", "LangChain", "FastAPI", "Vector DBs", "LLM Fine-tuning"],
        "education": "PhD NLP, University of Washington",
        "location": "San Jose, CA",
        "availability": "1 month notice",
    },
    {
        "id": 8, "name": "Hannah Weber", "email": "hannah.weber@email.com",
        "current_role": "Junior Developer", "experience_years": 1,
        "skills": ["JavaScript", "React", "HTML/CSS", "Node.js"],
        "education": "BS Computer Science, State University",
        "location": "Portland, OR",
        "availability": "Immediate",
    },
    {
        "id": 9, "name": "Ivan Petrov", "email": "ivan.petrov@email.com",
        "current_role": "Security Engineer", "experience_years": 6,
        "skills": ["Python", "Penetration Testing", "OWASP", "AWS Security", "SOC2"],
        "education": "MS Cybersecurity, Georgia Tech",
        "location": "Boston, MA",
        "availability": "2 weeks notice",
    },
    {
        "id": 10, "name": "Julia Kim", "email": "julia.kim@email.com",
        "current_role": "Backend Team Lead", "experience_years": 9,
        "skills": ["Python", "FastAPI", "System Design", "PostgreSQL", "Leadership"],
        "education": "MS Computer Science, KAIST",
        "location": "Remote (Seoul)",
        "availability": "1 month notice",
    },
]


class RetrievalAgent:
    """
    Uses LLM-powered semantic matching to filter candidates from the pool.
    Returns only candidates that are genuinely relevant to the job description.
    """

    async def retrieve_candidates(self, job_description: str) -> list[dict]:
        logger.info("Searching %d candidates in pool", len(CANDIDATE_POOL))

        system_prompt = (
            "You are a Retrieval Agent for an enterprise hiring pipeline. "
            "Given a job description and a candidate pool, select the candidates "
            "who are genuinely qualified. Use semantic matching, not keyword matching.\n\n"
            "RULES:\n"
            "- Select 3-5 candidates who are the best fit\n"
            "- Don't include obviously unqualified candidates\n"
            "- Consider skills overlap, experience level, and role relevance\n\n"
            "Return JSON with 'selected_ids': list of candidate IDs (integers) "
            "and 'reasoning': brief explanation of the selection criteria used."
        )

        user_prompt = (
            f"Job Description:\n{job_description}\n\n"
            f"Candidate Pool:\n{json.dumps(CANDIDATE_POOL, indent=2)}"
        )

        result = await llm_client.generate_json(system_prompt, user_prompt)
        selected_ids = result.get("selected_ids", [1, 2, 3])
        selection_reasoning = result.get("reasoning", "Selected based on skill match.")

        # Map IDs to full candidate objects
        id_set = {int(i) for i in selected_ids}
        candidates = [c for c in CANDIDATE_POOL if c["id"] in id_set]

        # Fallback: if LLM returned bad IDs, return top 3
        if len(candidates) == 0:
            candidates = CANDIDATE_POOL[:3]

        candidate_names = [c.get("name", "Unknown") for c in candidates]
        logger.info(
            "Selected %d candidates: %s | Reasoning: %s",
            len(candidates),
            candidate_names,
            selection_reasoning[:80],
        )
        return candidates


retrieval_agent = RetrievalAgent()
