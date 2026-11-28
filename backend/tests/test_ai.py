from backend import app as auth_app
from backend.tests.conftest import create_broker, login, patch_json, post_json, register


def test_assistant_fallback_navigation(client, monkeypatch):
    monkeypatch.setattr(auth_app, "AI_API_KEY", "")
    assert post_json(client, "/api/assistant", {"message": "show urgent issues"}).status_code == 401
    register(client, "owner@example.test", "owner")
    result = post_json(client, "/api/assistant", {"message": "open the priority queue"})
    assert result.status_code == 200
    data = result.get_json()
    assert data["source"] == "rules"
    assert data["command"]["page"] == "issues"
    again = post_json(client, "/api/assistant", {"message": "show urgent issues"})
    assert again.get_json()["command"]["page"] == "issues"


def test_ai_suggest_and_ticket_summary_fallback(client, monkeypatch):
    monkeypatch.setattr(auth_app, "AI_API_KEY", "")
    owner = client
    renter = auth_app.app.test_client()
    broker = auth_app.app.test_client()
    register(owner, "owner@example.test", "owner", "Portfolio Owner")
    register(renter, "renter@example.test")
    create_broker()
    login(broker, "broker@example.test")

    suggestion = post_json(renter, "/api/ai/suggest-ticket", {
        "title": "Leaking tap", "description": "The kitchen tap is leaking all day",
    })
    assert suggestion.status_code == 200
    assert suggestion.get_json()["category"] == "Plumbing"
    assert suggestion.get_json()["source"] == "rules"

    property_id = post_json(owner, "/api/properties", {
        "title": "Garden Flats", "address": "12 Park Road, Pune", "monthly_rent": 28000,
    }).get_json()["property"]["id"]
    application_id = post_json(renter, "/api/applications", {"property_id": property_id}).get_json()["id"]
    post_json(owner, f"/api/applications/{application_id}/decision", {"status": "Accepted"})
    ticket_id = post_json(renter, "/api/tickets", {
        "property_id": property_id, "title": "Leaking tap", "description": "The tap keeps dripping",
    }).get_json()["id"]

    assert post_json(renter, f"/api/tickets/{ticket_id}/ai-summary", {}).status_code == 403
    summary = post_json(broker, f"/api/tickets/{ticket_id}/ai-summary", {})
    assert summary.status_code == 200
    assert summary.get_json()["source"] == "rules"
    assert "Garden Flats" in summary.get_json()["summary"]
