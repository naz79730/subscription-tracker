from datetime import date, timedelta


def add_subscription(client, **changes):
    data = {"name": "Spotify", "price": 23.99, "billing_cycle": "monthly", "next_payment": "2027-01-10"}
    data.update(changes)
    response = client.post("/api/subscriptions", json=data)
    assert response.status_code == 201
    return response.json()["id"]


def test_paying_moves_next_payment_one_month_or_one_year(client):
    monthly = add_subscription(client)
    yearly = add_subscription(client, name="Domain", price=60, billing_cycle="yearly")

    paid = client.post(f"/api/subscriptions/{monthly}/pay")
    assert paid.status_code == 201
    assert paid.json()["amount"] == 23.99
    assert paid.json()["next_payment"] == "2027-02-10"
    assert client.get(f"/api/subscriptions/{monthly}").json()["next_payment"] == "2027-02-10"

    client.post(f"/api/subscriptions/{yearly}/pay")
    assert client.get(f"/api/subscriptions/{yearly}").json()["next_payment"] == "2028-01-10"

    history = client.get("/api/payments").json()
    assert [p["subscription"] for p in history] == ["Domain", "Spotify"]
    assert len(client.get(f"/api/payments?subscription_id={monthly}").json()) == 1


def test_pay_unknown_or_inactive_subscription(client):
    assert client.post("/api/subscriptions/999/pay").status_code == 404
    inactive = add_subscription(client, active=False)
    assert client.post(f"/api/subscriptions/{inactive}/pay").status_code == 409
    assert client.get("/api/payments").json() == []


def test_upcoming_lists_due_and_overdue_active_subscriptions(client):
    today = date.today()
    add_subscription(client, name="Late", next_payment=str(today - timedelta(days=2)))
    add_subscription(client, name="Soon", next_payment=str(today + timedelta(days=10)))
    add_subscription(client, name="Later", next_payment=str(today + timedelta(days=100)))
    add_subscription(client, name="Paused", next_payment=str(today), active=False)

    items = client.get("/api/upcoming?days=30").json()
    assert [(i["name"], i["overdue"]) for i in items] == [("Late", True), ("Soon", False)]
    assert len(client.get("/api/upcoming?days=365").json()) == 3
    assert client.get("/api/upcoming?days=0").status_code == 422
    assert client.get("/api/upcoming?days=366").status_code == 422


def test_spending_by_category(client):
    music = client.post("/api/categories", json={"name": "Music"}).json()["id"]
    add_subscription(client, price=20, category_id=music)
    add_subscription(client, price=120, billing_cycle="yearly", category_id=music)
    add_subscription(client, name="Gym", price=99)
    add_subscription(client, name="Old", price=500, active=False)

    assert client.get("/api/spending-by-category").json() == [
        {"category": "No category", "monthly_cost": 99.0},
        {"category": "Music", "monthly_cost": 30.0},
    ]


def test_deleting_subscription_deletes_its_payments(client):
    subscription = add_subscription(client)
    client.post(f"/api/subscriptions/{subscription}/pay")
    assert client.delete(f"/api/subscriptions/{subscription}").status_code == 204
    assert client.get("/api/payments").json() == []
