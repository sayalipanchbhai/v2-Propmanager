from backend import app as auth_app
from backend.tests.conftest import create_broker, login, patch_json, post_json, register


def test_feedback_documents_and_preventive_endpoints(client):
    owner = client
    renter = auth_app.app.test_client()
    broker = auth_app.app.test_client()
    register(owner, "owner@example.test", "owner", "Portfolio Owner")
    register(renter, "renter@example.test")
    create_broker()
    login(broker, "broker@example.test")
    org_id = post_json(owner, "/api/orgs", {"name": "Northstar", "slug": "northstar"}).get_json()["organization"]["id"]
    property_id = post_json(owner, "/api/properties", {
        "title": "Garden Flats", "address": "12 Park Road, Pune", "monthly_rent": 28000,
    }).get_json()["property"]["id"]
    post_json(owner, f"/api/orgs/{org_id}/properties/{property_id}", {})
    application_id = post_json(renter, "/api/applications", {"property_id": property_id}).get_json()["id"]
    post_json(owner, f"/api/applications/{application_id}/decision", {"status": "Accepted"})
    ticket_id = post_json(renter, "/api/tickets", {
        "property_id": property_id, "title": "Leaking tap", "description": "The tap keeps dripping",
    }).get_json()["id"]
    patch_json(broker, f"/api/tickets/{ticket_id}", {"status": "Resolved", "manager_note": "Fixed"})

    feedback = post_json(renter, f"/api/tickets/{ticket_id}/feedback", {"rating": 5, "comment": "Quick fix"})
    assert feedback.status_code == 200
    assert feedback.get_json()["rating"] == 5

    doc = post_json(owner, f"/api/orgs/{org_id}/documents", {
        "name": "Safety inspection.pdf", "url": "https://example.test/safety.pdf",
        "property_id": property_id, "type": "PDF",
    })
    assert doc.status_code == 201
    assert owner.get(f"/api/orgs/{org_id}/documents").get_json()["documents"][0]["name"] == "Safety inspection.pdf"

    preventive = post_json(owner, f"/api/orgs/{org_id}/preventive", {
        "title": "Quarterly HVAC check", "property_id": property_id,
        "frequency": "Every 3 months", "next_date": 1990000000,
    })
    assert preventive.status_code == 201
    assert owner.get(f"/api/orgs/{org_id}/preventive").get_json()["preventive"][0]["title"] == "Quarterly HVAC check"
    # A missing, unknown or other-organization property/vendor is a clear 400, not a server crash.
    for bad in ({}, {"property_id": 0}, {"property_id": 999999}, {"property_id": property_id, "vendor_id": 999999}):
        response = post_json(owner, f"/api/orgs/{org_id}/preventive", {"title": "Check", "next_date": 1990000000, **bad})
        assert response.status_code == 400, bad
