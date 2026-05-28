from decimal import Decimal


def test_recharge_order_and_mock_paid_updates_wallet(client):
    create_response = client.post(
        "/billing/recharge/orders",
        json={"user_id": "u_123", "amount_cny": "10"},
    )
    assert create_response.status_code == 200
    order = create_response.json()
    assert Decimal(order["credits"]) == Decimal("10.000000")
    assert order["status"] == "pending"

    paid_response = client.post(f"/billing/recharge/orders/{order['order_no']}/mock-paid")
    assert paid_response.status_code == 200
    paid_order = paid_response.json()
    assert paid_order["status"] == "paid"

    wallet_response = client.get("/billing/wallet", params={"user_id": "u_123"})
    assert wallet_response.status_code == 200
    wallet = wallet_response.json()
    assert Decimal(wallet["balance"]) == Decimal("10.000000")
