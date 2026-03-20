from memory.vector_db import vector_db

class MemoryAgent:
    def __init__(self):
        pass

    async def store_case(self, case_summary: str, details: dict):
        """
        Store a successful fix or an interesting failure case
        """
        vector_db.add_memory(content=case_summary, metadata=details)

    async def retrieve_similar_cases(self, current_situation: str) -> list[dict]:
        """
        Retrieve cases similar to the current situation
        """
        return vector_db.search_similar(current_situation, n_results=3)

memory_agent = MemoryAgent()
