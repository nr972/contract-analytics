"""Tests for contract API endpoints."""

from io import BytesIO

import pytest


def test_list_contracts_empty(client):
    resp = client.get("/api/v1/contracts/")
    assert resp.status_code == 200
    data = resp.json()
    assert data["items"] == []
    assert data["total"] == 0


def test_upload_invalid_file_type(client):
    file = BytesIO(b"not a real file")
    resp = client.post(
        "/api/v1/contracts/upload",
        files=[("files", ("test.txt", file, "text/plain"))],
    )
    assert resp.status_code == 400


def test_upload_valid_docx(client, sample_docx):
    with open(sample_docx, "rb") as f:
        resp = client.post(
            "/api/v1/contracts/upload",
            files=[("files", ("test.docx", f, "application/octet-stream"))],
        )
    assert resp.status_code == 201
    data = resp.json()
    assert len(data) == 1
    assert data[0]["file_type"] == "docx"
    assert data[0]["status"] == "pending"


def test_upload_valid_pdf(client, sample_pdf):
    with open(sample_pdf, "rb") as f:
        resp = client.post(
            "/api/v1/contracts/upload",
            files=[("files", ("test.pdf", f, "application/pdf"))],
        )
    assert resp.status_code == 201
    data = resp.json()
    assert len(data) == 1
    assert data[0]["file_type"] == "pdf"


def test_get_contract_detail(client, sample_contract, sample_terms):
    resp = client.get(f"/api/v1/contracts/{sample_contract.id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["counterparty_name"] == "Acme Corp"
    assert len(data["terms"]) == 5


def test_get_contract_not_found(client):
    resp = client.get("/api/v1/contracts/999")
    assert resp.status_code == 404


def test_update_contract(client, sample_contract):
    resp = client.patch(
        f"/api/v1/contracts/{sample_contract.id}",
        json={"counterparty_name": "New Corp"},
    )
    assert resp.status_code == 200
    assert resp.json()["counterparty_name"] == "New Corp"


def test_delete_contract(client, sample_contract, db):
    resp = client.delete(f"/api/v1/contracts/{sample_contract.id}")
    assert resp.status_code == 204

    resp = client.get(f"/api/v1/contracts/{sample_contract.id}")
    assert resp.status_code == 404


def test_list_contracts_with_filter(client, sample_contract):
    resp = client.get("/api/v1/contracts/?counterparty=Acme")
    assert resp.status_code == 200
    assert resp.json()["total"] == 1

    resp = client.get("/api/v1/contracts/?counterparty=Nonexistent")
    assert resp.status_code == 200
    assert resp.json()["total"] == 0
