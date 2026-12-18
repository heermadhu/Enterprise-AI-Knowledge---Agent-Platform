from app.agent import answer_query


async def test_agent_explicitly_reports_insufficient_evidence(db_session) -> None:
    response = await answer_query("What was the CEO's blood type?", db_session)

    assert "don't have enough indexed evidence" in response["answer"].lower()
    assert response["citations"] == []


async def test_agent_abstains_when_retrieved_chunks_are_weakly_relevant(db_session, monkeypatch) -> None:
    async def weak_evidence(query: str, limit: int, session=None) -> list[dict]:
        return [
            {
                "filename": "HR_Handbook.txt",
                "snippet": "Employees coordinate planned leave with their manager.",
                "score": 0.1,
                "document_id": 1,
                "chunk_index": 0,
            }
        ]

    monkeypatch.setattr("app.agent.retrieve_chunks", weak_evidence)

    response = await answer_query("What is the employee private home address?", db_session)

    assert "don't have enough indexed evidence" in response["answer"].lower()
    assert response["citations"] == []
