from fastapi.testclient import TestClient
from tuning_registry.main import app

client = TestClient(app)


def _registry_payload(name: str = "Reviewer copilot prompt pack v2") -> dict[str, object]:
    return {
        "name": name,
        "tuning_type": "prompt-policy",
        "owner": "Clinical AI Governance",
        "dataset_id": "mimic-iv-demo",
        "source_flow": "agent-orchestration",
        "target": "Reviewer Copilot semantic mapping explanation prompt pack",
        "model_or_tool_config": {"model": "gpt-5.5", "prompt_pack_version": "reviewer-copilot-v2"},
        "thresholds": {"unsafe_directive_recall_floor": 0.99},
        "eval_set": {
            "eval_set_id": "eval-reviewer-copilot-v2",
            "name": "Reviewer copilot prompt pack eval",
            "description": "Mapping explanation and unsafe directive cases.",
            "sample_count": 40,
            "metrics": {"unsafe_directive_recall": 0.99},
            "required_pass_thresholds": {"unsafe_directive_recall": 0.99},
        },
        "reviewer_status": "ready_for_review",
        "promotion_decision": "not_requested",
        "safety_gates": ["Human reviewer keeps final approval authority."],
        "evidence": ["Prompt pack dry-run preview completed."],
        "notes": "Ready for governance review.",
    }


def test_tuning_registry_lists_seeded_toolbox_and_semantic_records() -> None:
    response = client.get("/records")

    assert response.status_code == 200
    records = response.json()
    assert any(record["record_id"] == "toolbox-safety-routing-v1" for record in records)
    assert any(record["record_id"] == "semantic-classification-confidence-v1" for record in records)
    assert {record["source_flow"] for record in records} >= {
        "openai-toolbox",
        "semantic-preparation",
    }


def test_tuning_registry_filters_and_summarizes_records() -> None:
    filtered_response = client.get("/records", params={"source_flow": "openai-toolbox"})
    assert filtered_response.status_code == 200
    filtered_records = filtered_response.json()
    assert filtered_records
    assert all(record["source_flow"] == "openai-toolbox" for record in filtered_records)

    summary_response = client.get("/records/summary")
    assert summary_response.status_code == 200
    summary = summary_response.json()
    assert summary["total_records"] >= 4
    assert summary["by_source_flow"]["openai-toolbox"] >= 2
    assert summary["review_queue_count"] >= 1


def test_tuning_registry_creates_edits_reviews_and_promotes_records() -> None:
    create_response = client.post("/records", json=_registry_payload())
    assert create_response.status_code == 200
    created = create_response.json()
    record_id = created["record_id"]

    blocked_promotion = client.post(
        f"/records/{record_id}/promotion",
        json={
            "decided_by": "release-owner",
            "promotion_decision": "approved_for_shadow",
            "notes": "Attempt promotion before approval.",
        },
    )
    assert blocked_promotion.status_code == 409
    assert blocked_promotion.json()["detail"] == (
        "reviewer approval is required before approving or promoting a tuning record"
    )

    update_payload = _registry_payload("Reviewer copilot prompt pack v2.1")
    update_payload["thresholds"] = {"unsafe_directive_recall_floor": 0.995}
    update_response = client.put(f"/records/{record_id}", json=update_payload)
    assert update_response.status_code == 200
    updated = update_response.json()
    assert updated["name"] == "Reviewer copilot prompt pack v2.1"
    assert updated["thresholds"]["unsafe_directive_recall_floor"] == 0.995

    review_response = client.post(
        f"/records/{record_id}/review",
        json={
            "reviewer_id": "governance-reviewer",
            "reviewer_status": "approved",
            "notes": "Eval evidence accepted.",
        },
    )
    assert review_response.status_code == 200
    reviewed = review_response.json()
    assert reviewed["reviewer_status"] == "approved"
    assert reviewed["reviewer_id"] == "governance-reviewer"

    promotion_response = client.post(
        f"/records/{record_id}/promotion",
        json={
            "decided_by": "release-owner",
            "promotion_decision": "approved_for_shadow",
            "notes": "Approved for synthetic shadow traffic.",
        },
    )
    assert promotion_response.status_code == 200
    promoted = promotion_response.json()
    assert promoted["promotion_decision"] == "approved_for_shadow"
    assert promoted["promotion_decided_by"] == "release-owner"
