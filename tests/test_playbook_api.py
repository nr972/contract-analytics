"""Tests for playbook target API endpoints."""


def test_list_targets_empty(client):
    resp = client.get("/api/v1/playbook/")
    assert resp.status_code == 200
    assert resp.json() == []


def test_create_target(client):
    resp = client.post(
        "/api/v1/playbook/",
        json={
            "term_type": "liability_cap",
            "term_subtype": "absolute_cap",
            "target_value_text": "$500,000",
            "target_value_numeric": 500000,
            "target_value_unit": "usd",
            "direction": "at_or_below",
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["term_type"] == "liability_cap"
    assert data["target_value_numeric"] == 500000


def test_update_target(client):
    # Create
    resp = client.post(
        "/api/v1/playbook/",
        json={
            "term_type": "payment_terms",
            "target_value_text": "Net 30",
            "target_value_numeric": 30,
        },
    )
    target_id = resp.json()["id"]

    # Update
    resp = client.put(
        f"/api/v1/playbook/{target_id}",
        json={"target_value_text": "Net 45", "target_value_numeric": 45},
    )
    assert resp.status_code == 200
    assert resp.json()["target_value_numeric"] == 45


def test_delete_target(client):
    # Create
    resp = client.post(
        "/api/v1/playbook/",
        json={"term_type": "warranty", "target_value_text": "12 months"},
    )
    target_id = resp.json()["id"]

    # Delete
    resp = client.delete(f"/api/v1/playbook/{target_id}")
    assert resp.status_code == 204

    # Verify gone
    resp = client.get("/api/v1/playbook/")
    assert len(resp.json()) == 0


def test_delete_target_not_found(client):
    resp = client.delete("/api/v1/playbook/999")
    assert resp.status_code == 404


def test_seed_defaults(client):
    resp = client.post("/api/v1/playbook/seed-defaults")
    assert resp.status_code == 200
    assert resp.json()["created"] > 0

    # Seeding again should create 0
    resp = client.post("/api/v1/playbook/seed-defaults")
    assert resp.json()["created"] == 0
