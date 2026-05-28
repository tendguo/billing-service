from decimal import Decimal

from app.services.llm_client import LLMChatResult, LLMClient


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


def fake_chat_completion(self, *, model_name, messages):
    return LLMChatResult(
        assistant_message="你好，这是一条真实对话计费测试回复。",
        input_tokens=800,
        output_tokens=200,
        provider_raw_usage={
            "id": "chatcmpl_demo",
            "model": model_name,
            "usage": {"prompt_tokens": 800, "completion_tokens": 200},
            "finish_reason": "stop",
        },
    )


def test_chat_completion_charges_wallet_and_records_usage(client, monkeypatch):
    setup_pricing_and_balance(client)
    monkeypatch.setattr(LLMClient, "create_chat_completion", fake_chat_completion)

    response = client.post(
        "/chat/completions",
        json={
            "user_id": "u_123",
            "request_id": "chat_req_001",
            "messages": [{"role": "user", "content": "帮我润色这个岗位描述"}],
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["assistant_message"] == "你好，这是一条真实对话计费测试回复。"
    assert body["input_tokens"] == 800
    assert body["output_tokens"] == 200
    assert Decimal(body["charged_credits"]) == Decimal("0.012000")
    assert Decimal(body["wallet_balance_after"]) == Decimal("9.988000")

    wallet = client.get("/billing/wallet", params={"user_id": "u_123"}).json()
    assert Decimal(wallet["balance"]) == Decimal("9.988000")

    usage_records = client.get("/billing/usage/records", params={"user_id": "u_123"}).json()
    assert len(usage_records) == 1
    assert usage_records[0]["request_id"] == "chat_req_001"
    assert usage_records[0]["input_tokens"] == 800
    assert usage_records[0]["output_tokens"] == 200


def test_chat_completion_is_idempotent_for_same_request_id(client, monkeypatch):
    setup_pricing_and_balance(client)
    call_count = {"value": 0}

    def counted_fake_chat_completion(self, *, model_name, messages):
        call_count["value"] += 1
        return fake_chat_completion(self, model_name=model_name, messages=messages)

    monkeypatch.setattr(LLMClient, "create_chat_completion", counted_fake_chat_completion)

    payload = {
        "user_id": "u_123",
        "request_id": "chat_req_same",
        "messages": [{"role": "user", "content": "给我一句招聘文案"}],
    }
    first = client.post("/chat/completions", json=payload)
    second = client.post("/chat/completions", json=payload)

    assert first.status_code == 200
    assert second.status_code == 200
    assert Decimal(first.json()["charged_credits"]) == Decimal("0.012000")
    assert Decimal(second.json()["charged_credits"]) == Decimal("0.012000")
    assert second.json()["assistant_message"] == "你好，这是一条真实对话计费测试回复。"
    assert call_count["value"] == 1

    wallet = client.get("/billing/wallet", params={"user_id": "u_123"}).json()
    assert Decimal(wallet["balance"]) == Decimal("9.988000")

    transactions = client.get("/billing/wallet/transactions", params={"user_id": "u_123"}).json()
    settle_transactions = [item for item in transactions if item["transaction_type"] == "settle_debit"]
    assert len(settle_transactions) == 1
