from decimal import Decimal

from tests.test_billing_settle_idempotent import setup_pricing_and_balance


def test_admin_profit_statistics_aggregate_usage_and_recharge(client):
    setup_pricing_and_balance(client)
    client.post(
        "/billing/settle",
        json={
            "user_id": "u_123",
            "request_id": "req_abc",
            "feature_code": "ai_report",
            "provider": "deepseek",
            "model_name": "deepseek-v4-pro",
            "input_tokens": 3000,
            "output_tokens": 1500,
            "provider_raw_usage": {},
        },
    )
    response = client.get("/admin/billing/profit/statistics")
    assert response.status_code == 200
    payload = response.json()
    assert Decimal(payload["total_recharge_amount_cny"]) == Decimal("10.000000")
    assert Decimal(payload["total_consumed_credits"]) == Decimal("0.060000")
    assert Decimal(payload["total_actual_cost_cny"]) == Decimal("0.018000")
    assert Decimal(payload["total_gross_profit_cny"]) == Decimal("0.042000")
