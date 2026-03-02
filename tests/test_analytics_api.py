"""Tests for analytics API endpoints."""


def test_portfolio_summary(client, sample_contract, sample_terms):
    resp = client.get("/api/v1/analytics/summary")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_contracts"] == 1
    assert data["completed_extractions"] == 1
    assert data["total_terms_extracted"] == 5


def test_portfolio_summary_empty(client):
    resp = client.get("/api/v1/analytics/summary")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_contracts"] == 0


def test_term_distribution(client, sample_contract, sample_terms):
    resp = client.get("/api/v1/analytics/distributions/liability_cap")
    assert resp.status_code == 200
    data = resp.json()
    assert data["term_type"] == "liability_cap"
    assert data["stats"]["count"] == 1
    assert data["stats"]["mean"] == 1_000_000


def test_term_distribution_empty(client):
    resp = client.get("/api/v1/analytics/distributions/liability_cap")
    assert resp.status_code == 200
    data = resp.json()
    assert data["stats"]["count"] == 0


def test_term_trends(client, sample_contract, sample_terms):
    # sample_contract has no effective_date set, so trends will be empty
    resp = client.get("/api/v1/analytics/trends/liability_cap")
    assert resp.status_code == 200
    data = resp.json()
    assert data["term_type"] == "liability_cap"
    assert isinstance(data["data_points"], list)


def test_counterparty_comparison(client, sample_contract, sample_terms):
    resp = client.get(
        "/api/v1/analytics/counterparty-comparison?term_type=liability_cap"
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["term_type"] == "liability_cap"
    assert len(data["counterparties"]) == 1
    assert data["counterparties"][0]["counterparty"] == "Acme Corp"


def test_playbook_deviation(client, sample_contract, sample_terms, sample_targets):
    resp = client.get("/api/v1/analytics/playbook-deviation")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_terms_evaluated"] > 0
    assert 0 <= data["compliance_rate"] <= 100


def test_playbook_deviation_filtered(
    client, sample_contract, sample_terms, sample_targets
):
    resp = client.get(
        "/api/v1/analytics/playbook-deviation?term_type=liability_cap"
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["term_type"] == "liability_cap"
