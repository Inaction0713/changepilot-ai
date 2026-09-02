from fastapi.testclient import TestClient

from changepilot.main import app

client = TestClient(app)


def test_preview_analysis() -> None:
    response = client.post(
        "/api/v1/analyses/preview",
        json={
            "before_document": "## 审批规则\n所有订单需要人工审批。",
            "after_document": "## 审批规则\n低于 1000 元自动通过。",
        },
    )

    assert response.status_code == 200

    body = response.json()
    assert len(body["changes"]) == 1
    assert body["changes"][0]["section"] == "审批规则"
    assert body["changes"][0]["change_type"] == "modified"


def test_preview_analysis_rejects_empty_document() -> None:
    response = client.post(
        "/api/v1/analyses/preview",
        json={
            "before_document": "",
            "after_document": "## 审批规则\n新规则",
        },
    )

    assert response.status_code == 422
