"""Tests for report generation."""

import csv
import io
import json


def test_portfolio_report_json(client, sample_contract, sample_terms):
    resp = client.get("/api/v1/reports/portfolio?format=json")
    assert resp.status_code == 200
    data = resp.json()
    assert "generated_at" in data
    assert "summary" in data
    assert "contracts" in data
    assert len(data["contracts"]) == 1
    assert len(data["contracts"][0]["terms"]) == 5


def test_portfolio_report_csv(client, sample_contract, sample_terms):
    resp = client.get("/api/v1/reports/portfolio?format=csv")
    assert resp.status_code == 200
    assert "text/csv" in resp.headers["content-type"]

    reader = csv.reader(io.StringIO(resp.text))
    rows = list(reader)
    # Header + 5 terms
    assert len(rows) == 6
    assert rows[0][0] == "Contract ID"


def test_contract_report(client, sample_contract, sample_terms):
    resp = client.get(f"/api/v1/reports/contract/{sample_contract.id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["contract"]["id"] == sample_contract.id
    assert len(data["contract"]["terms"]) == 5


def test_contract_report_not_found(client):
    resp = client.get("/api/v1/reports/contract/999")
    assert resp.status_code == 404
