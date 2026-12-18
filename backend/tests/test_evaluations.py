from pathlib import Path

from app.routers.evaluations import CASE_FILE, _case_result, load_cases


def test_evaluation_dataset_contains_all_48_cases() -> None:
    assert len(load_cases()) == 48


def test_backend_image_copies_evaluation_dataset_to_runtime_path() -> None:
    repository_root = Path(__file__).resolve().parents[2]
    dockerfile = (repository_root / "backend" / "Dockerfile").read_text()

    assert CASE_FILE == repository_root / "evaluation" / "cases.json"
    assert "COPY evaluation/ /evaluation/" in dockerfile


def test_numeric_evaluation_keyword_matches_rounded_answer() -> None:
    case = {
        "id": "numeric",
        "category": "calculation",
        "question": "Calculate a percentage.",
        "keywords": ["25.57"],
        "tools": ["calculator"],
    }
    result = {
        "answer": "Calculation result: 25.5722582849",
        "citations": [],
        "selected_tools": ["calculator"],
        "sql": None,
        "total_latency_ms": 12.0,
        "token_usage": None,
    }

    scored = _case_result(case, result)

    assert scored["answer_correctness"] == 1.0


def test_retrieval_relevance_measures_expected_source_precision() -> None:
    case = {
        "id": "retrieval",
        "category": "rag",
        "question": "What is the remote work allowance?",
        "keywords": ["three days per week"],
        "sources": ["Remote_Work_Policy"],
        "tools": ["document_search"],
    }
    result = {
        "answer": "Three days per week.",
        "citations": [
            {"filename": "Remote_Work_Policy.txt", "snippet": "three days per week"},
            {"filename": "HR_Handbook.txt", "snippet": "employees coordinate leave"},
        ],
        "selected_tools": ["document_search"],
        "sql": None,
        "total_latency_ms": 12.0,
        "token_usage": None,
    }

    scored = _case_result(case, result)

    assert scored["retrieval_relevance"] == 0.5
    assert scored["citation_correctness"] == 1.0
