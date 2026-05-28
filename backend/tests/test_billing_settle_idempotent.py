from decimal import Decimal


def setup_pricing_and_balance(client):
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
    create_response = client.post("/billing/recharge/orders", json={"user_id": "u_123", "amount_cny": "10"})
    order_no = create_response.json()["order_no"]
    client.post(f"/billing/recharge/orders/{order_no}/mock-paid")


def test_settle_is_idempotent_for_same_request_id(client):
    setup_pricing_and_balance(client)
    payload = {
        "user_id": "u_123",
        "request_id": "req_abc",
        "feature_code": "ai_report",
        "provider": "deepseek",
        "model_name": "deepseek-v4-pro",
        "input_tokens": 3000,
        "output_tokens": 1500,
        "provider_raw_usage": {},
    }
    first = client.post("/billing/settle", json=payload)
    second = client.post("/billing/settle", json=payload)
    assert first.status_code == 200
    assert second.status_code == 200
    first_body = first.json()
    second_body = second.json()
    assert Decimal(first_body["charged_credits"]) == Decimal("0.060000")
    assert first_body == second_body

    wallet = client.get("/billing/wallet", params={"user_id": "u_123"}).json()
    assert Decimal(wallet["balance"]) == Decimal("9.940000")

    transactions = client.get("/billing/wallet/transactions", params={"user_id": "u_123"}).json()
    settle_transactions = [item for item in transactions if item["transaction_type"] == "settle_debit"]
    assert len(settle_transactions) == 1
