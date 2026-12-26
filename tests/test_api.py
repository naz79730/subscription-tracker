def new_subscription(**changes):
    data = {"name": "Spotify", "price": 23.99, "billing_cycle": "monthly", "next_payment": "2027-01-10"}
    data.update(changes)
    return data


def test_create_read_update_delete(client):
    created = client.post("/api/subscriptions", json=new_subscription())
    assert created.status_code == 201
    url = f"/api/subscriptions/{created.json()['id']}"

    assert client.get(url).json()["name"] == "Spotify"
    updated = client.put(url, json=new_subscription(price=29.99))
    assert updated.json()["price"] == 29.99
    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404
    assert client.put(url, json=new_subscription()).status_code == 404
    assert client.delete(url).status_code == 404


def test_invalid_data_is_rejected(client):
    for bad in ({"name": "   "}, {"price": 0}, {"billing_cycle": "weekly"}, {"next_payment": "soon"}):
        assert client.post("/api/subscriptions", json=new_subscription(**bad)).status_code == 422
    assert client.post("/api/subscriptions", json=new_subscription(category_id=999)).status_code == 400


def test_summary_counts_only_active_and_divides_yearly(client):
    client.post("/api/subscriptions", json=new_subscription(price=20))
    client.post("/api/subscriptions", json=new_subscription(price=120, billing_cycle="yearly"))
    client.post("/api/subscriptions", json=new_subscription(price=50, active=False))
    assert client.get("/api/summary").json() == {
        "active_count": 2, "monthly_total": 30.0, "yearly_total": 360.0}


def test_categories_and_filter(client):
    created = client.post("/api/categories", json={"name": "Music"})
    assert created.status_code == 201
    assert client.post("/api/categories", json={"name": "Music"}).status_code == 409
    music = created.json()["id"]
    client.post("/api/subscriptions", json=new_subscription(category_id=music))
    client.post("/api/subscriptions", json=new_subscription(name="Gym"))
    names = [s["name"] for s in client.get(f"/api/subscriptions?category_id={music}").json()]
    assert names == ["Spotify"]

    # Deleting a category keeps the subscription
    assert client.delete(f"/api/categories/{music}").status_code == 204
    assert len(client.get("/api/subscriptions").json()) == 2
