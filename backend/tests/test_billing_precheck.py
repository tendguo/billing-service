from decimal import Decimal


def test_precheck_rejects_when_balance_is_insufficient(client):
    client.post("/admin/billing/models", json={"provider": "deepseek", "model_name": "deepseek-v4-pro", "enabled": True})
    client.post(
        "/admin/billing/prices",
        json={
            "model_name": "deepseek-v4-pro",
            "input_cost_per_1k_tokens": "0.002",
            "output_cost_per_1k_tokens": "0.008",
            "input_credit_per_1k_tokens": "0.01",
            "output_credit_per_1k_tokens": "0.02",
        },
    )
    response = client.post(
        "/billing/precheck",
        json={
            "user_id": "u_123",
            "feature_code": "ai_report",
            "model_name": "deepseek-v4-pro",
            "estimated_input_tokens": 3000,
            "estimated_output_tokens": 1500,
        },
    )
    assert response.status_code == 200
    assert response.json()["allowed"] is False


def test_precheck_returns_estimate_when_pricing_exists(client):
    client.post("/admin/billing/models", json={"provider": "deepseek", "model_name": "deepseek-v4-pro", "enabled": True})
    client.post(
        "/admin/billing/prices",
        json={
            "model_name": "deepseek-v4-pro",
            "input_cost_per_1k_tokens": "0.002",
            "output_cost_per_1k_tokens": "0.008",
            "input_credit_per_1k_tokens": "0.01",
            "output_credit_per_1k_tokens": "0.02",
        },
    )
    response = client.post(
        "/billing/precheck",
        json={
            "user_id": "u_123",
            "feature_code": "ai_report",
            "model_name": "deepseek-v4-pro",
            "estimated_input_tokens": 3000,
            "estimated_output_tokens": 1500,
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["allowed"] is False
    assert Decimal(payload["estimated_actual_cost_cny"]) == Decimal("0.018000")
    assert Decimal(payload["estimated_charged_credits"]) == Decimal("0.060000")
