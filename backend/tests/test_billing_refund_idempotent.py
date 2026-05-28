from decimal import Decimal

from tests.test_billing_settle_idempotent import setup_pricing_and_balance


def test_refund_restores_balance_and_rejects_second_refund(client):
    setup_pricing_and_balance(client)
    settle_payload = {
        "user_id": "u_123",
        "request_id": "req_abc",
        "feature_code": "ai_report",
        "provider": "deepseek",
        "model_name": "deepseek-v4-pro",
        "input_tokens": 3000,
        "output_tokens": 1500,
        "provider_raw_usage": {},
    }
    client.post("/billing/settle", json=settle_payload)

    first_refund = client.post(
        "/billing/refund",
        json={
            "user_id": "u_123",
            "request_id": "refund_001",
            "original_request_id": "req_abc",
            "reason": "provider failed downstream",
        },
    )
    assert first_refund.status_code == 200
    first_body = first_refund.json()
    assert Decimal(first_body["refunded_credits"]) == Decimal("0.060000")
    assert Decimal(first_body["wallet_balance_after"]) == Decimal("10.000000")

    second_refund = client.post(
        "/billing/refund",
        json={
            "user_id": "u_123",
            "request_id": "refund_002",
            "original_request_id": "req_abc",
        },
    )
    assert second_refund.status_code == 400


def test_refund_rejects_user_mismatch(client):
    setup_pricing_and_balance(client)
    client.post(
        "/billing/settle",
        json={
            "user_id": "u_123",
            "request_id": "req_user_mismatch",
            "feature_code": "ai_report",
            "provider": "deepseek",
            "model_name": "deepseek-v4-pro",
            "input_tokens": 3000,
            "output_tokens": 1500,
            "provider_raw_usage": {},
        },
    )
    response = client.post(
        "/billing/refund",
        json={
            "user_id": "u_456",
            "request_id": "refund_mismatch",
            "original_request_id": "req_user_mismatch",
        },
    )
    assert response.status_code == 400
    assert response.json()["code"] == "refund_user_mismatch"
