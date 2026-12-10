from backend import app as auth_app
from backend.tests.conftest import create_broker, login, patch_json, post_json, register


def test_demo_login_fast_path(client):
    with auth_app.connect() as db:
        db.execute("INSERT INTO users(email,name,role,password_hash,created_at) VALUES(?,?,?,?,?)",
                   (auth_app.DEMO_EMAILS["owner"], "Demo Owner", "owner",
                    auth_app.hasher.hash("OwnerDemo@2026"), 1))
    ok = post_json(client, "/api/auth/login", {
        "email": auth_app.DEMO_EMAILS["owner"], "password": "OwnerDemo@2026",
    })
    assert ok.status_code == 200
    assert ok.get_json()["user"]["role"] == "owner"
    bad = post_json(client, "/api/auth/login", {
        "email": auth_app.DEMO_EMAILS["owner"], "password": "wrong",
    })
    assert bad.status_code == 401


def test_property_search_filters_and_units(client):
    owner = client
    renter = auth_app.app.test_client()
    register(owner, "owner@example.test", "owner", "Portfolio Owner")
    register(renter, "renter@example.test")

    first = post_json(owner, "/api/properties", {
        "title": "Lavender Apartments", "address": "Baner, Pune", "monthly_rent": 32000,
        "property_type": "Apartment", "unit_count": 3,
        "image_url": "https://images.example.test/lavender.jpg",
    })
    second = post_json(owner, "/api/properties", {
        "title": "Cedar Business Park", "address": "Hinjawadi, Pune", "monthly_rent": 185000,
        "property_type": "Office/Commercial", "unit_count": 2,
    })
    assert first.status_code == 201 and second.status_code == 201
    assert first.get_json()["property"]["image_url"].startswith("https://")

    found = renter.get("/api/properties?q=lavender").get_json()["properties"]
    assert [row["id"] for row in found] == [first.get_json()["property"]["id"]]
    assert renter.get("/api/properties?location=hinjawadi").get_json()["properties"][0]["id"] == second.get_json()["property"]["id"]
    assert {row["id"] for row in renter.get("/api/properties?min_rent=30000&max_rent=40000").get_json()["properties"]} == {first.get_json()["property"]["id"]}
    assert renter.get("/api/properties?property_type=Office%2FCommercial").get_json()["properties"][0]["id"] == second.get_json()["property"]["id"]
    assert renter.get("/api/properties?min_rent=bad").status_code == 400
    assert renter.get("/api/properties?property_type=Villa").status_code == 400

    property_id = first.get_json()["property"]["id"]
    units = renter.get(f"/api/properties/{property_id}/units").get_json()["units"]
    assert len(units) == 3
    assert {row["status"] for row in units} == {"Available"}
    assert renter.get("/api/properties").get_json()["properties"][0]["available_units"] == 3


def test_application_timeline_assigns_distinct_units_and_notifies(client):
    owner = client
    renter_one = auth_app.app.test_client()
    renter_two = auth_app.app.test_client()
    broker = auth_app.app.test_client()
    register(owner, "owner@example.test", "owner", "Portfolio Owner")
    register(renter_one, "one@example.test", name="Renter One")
    register(renter_two, "two@example.test", name="Renter Two")
    create_broker()
    login(broker, "broker@example.test")

    property_id = post_json(owner, "/api/properties", {
        "title": "Willow PG Rooms", "address": "Kothrud, Pune", "monthly_rent": 14500,
        "property_type": "PG/Hostel", "unit_count": 2,
    }).get_json()["property"]["id"]
    ids = []
    for renter in (renter_one, renter_two):
        application = post_json(renter, "/api/applications", {"property_id": property_id})
        assert application.status_code == 201
        ids.append(application.get_json()["id"])

    decisions = [post_json(owner, f"/api/applications/{application_id}/decision", {"status": "Accepted"}) for application_id in ids]
    assert all(response.status_code == 200 for response in decisions)
    unit_ids = {response.get_json()["unit_id"] for response in decisions}
    assert len(unit_ids) == 2
    assert all(row["status"] == "Rented" for row in owner.get(f"/api/properties/{property_id}/units").get_json()["units"])

    detail = renter_one.get(f"/api/applications/{ids[0]}").get_json()
    assert [event["event_type"] for event in detail["history"]] == ["submitted", "decision"]
    assert detail["history"][1]["actor_name"] == "Portfolio Owner"
    assert renter_two.get(f"/api/applications/{ids[0]}").status_code == 404
    assert renter_one.get("/api/notifications").get_json()["unread"] >= 1
    assert broker.get("/api/notifications").get_json()["unread"] >= 2


def test_ticket_priority_sort_exposes_decision_factors(client):
    owner = client
    renter = auth_app.app.test_client()
    broker = auth_app.app.test_client()
    register(owner, "owner@example.test", "owner")
    register(renter, "renter@example.test")
    create_broker()
    login(broker, "broker@example.test")

    property_id = post_json(owner, "/api/properties", {
        "title": "Garden Flat", "address": "12 Park Road, Pune", "monthly_rent": 28000,
    }).get_json()["property"]["id"]
    application_id = post_json(renter, "/api/applications", {"property_id": property_id}).get_json()["id"]
    post_json(owner, f"/api/applications/{application_id}/decision", {"status": "Accepted"})
    for priority in ("Low", "Urgent", "High"):
        assert post_json(renter, "/api/tickets", {
            "property_id": property_id, "title": f"{priority} issue", "description": "A test issue",
            "priority": priority,
        }).status_code == 201

    tickets = broker.get("/api/tickets?sort=priority").get_json()["tickets"]
    assert [row["priority"] for row in tickets] == ["Urgent", "High", "Low"]
    assert all("age_hours" in row and "similar_resident_count" in row for row in tickets)


def test_notifications_can_be_read_individually_and_in_bulk(client):
    owner = client
    renter = auth_app.app.test_client()
    register(owner, "owner@example.test", "owner")
    register(renter, "renter@example.test")
    property_id = post_json(owner, "/api/properties", {
        "title": "Garden Flat", "address": "12 Park Road, Pune", "monthly_rent": 28000,
    }).get_json()["property"]["id"]
    application_id = post_json(renter, "/api/applications", {"property_id": property_id}).get_json()["id"]
    post_json(owner, f"/api/applications/{application_id}/decision", {"status": "Accepted"})

    response = renter.get("/api/notifications")
    assert response.status_code == 200
    notification_id = response.get_json()["notifications"][0]["id"]
    assert response.get_json()["unread"] >= 1
    assert patch_json(renter, f"/api/notifications/{notification_id}/read", {}).status_code == 200
    assert post_json(renter, "/api/notifications/read-all", {}).status_code == 200
    assert renter.get("/api/notifications").get_json()["unread"] == 0


def test_hosted_seed_requires_token(client, monkeypatch):
    monkeypatch.setattr(auth_app, "SEED_TOKEN", "secret-token")
    assert post_json(client, "/api/admin/seed-demo", {}).status_code == 403
    response = client.post("/api/admin/seed-demo", headers={"X-Seed-Token": "secret-token"})
    # SQLite test client cannot use the hosted-only route, but it must not 500.
    assert response.status_code in (400, 200)


def test_seed_demo_cli_is_idempotent_and_resettable(client):
    runner = auth_app.app.test_cli_runner()
    first = runner.invoke(args=["seed-demo"])
    assert first.exit_code == 0, first.output
    with auth_app.connect() as db:
        assert db.execute("SELECT COUNT(*) FROM properties").fetchone()[0] == 8
        assert db.execute("SELECT COUNT(*) FROM maintenance_tickets").fetchone()[0] >= 8
        assert db.execute("SELECT COUNT(*) FROM notifications").fetchone()[0] >= 5
    assert login(auth_app.app.test_client(), auth_app.DEMO_EMAILS["owner"],
                 auth_app.DEMO_PASSWORDS[auth_app.DEMO_EMAILS["owner"]]).status_code == 200

    again = runner.invoke(args=["seed-demo"])
    assert again.exit_code != 0
    assert "already seeded" in again.output

    reset = runner.invoke(args=["seed-demo", "--reset"])
    assert reset.exit_code == 0, reset.output
    with auth_app.connect() as db:
        assert db.execute("SELECT COUNT(*) FROM users WHERE email LIKE '%@propmanager.demo'").fetchone()[0] == 5


def test_renter_can_view_their_rented_home_but_others_cannot(client):
    owner = client
    tenant = auth_app.app.test_client()
    stranger = auth_app.app.test_client()
    register(owner, "owner@example.test", "owner", "Portfolio Owner")
    register(tenant, "tenant@example.test", name="Tenant")
    register(stranger, "stranger@example.test", name="Stranger")

    property_id = post_json(owner, "/api/properties", {
        "title": "Lavender Apartments", "address": "Baner, Pune", "monthly_rent": 32000,
        "property_type": "Apartment", "unit_count": 1,
    }).get_json()["property"]["id"]
    application_id = post_json(tenant, "/api/applications", {"property_id": property_id}).get_json()["id"]
    assert post_json(owner, f"/api/applications/{application_id}/decision", {"status": "Accepted"}).status_code == 200

    # Once rented, the listing leaves public search, but its tenant still needs it to report issues.
    assert property_id not in [row["id"] for row in tenant.get("/api/properties").get_json()["properties"]]
    home = tenant.get(f"/api/properties/{property_id}")
    assert home.status_code == 200
    assert home.get_json()["property"]["status"] == "Rented"
    assert stranger.get(f"/api/properties/{property_id}").status_code == 404


def test_demo_domain_cannot_be_registered_or_signed_into_without_a_password(client):
    response = post_json(client, "/api/auth/register", {"name": "Real Person", "email": "someone@propmanager.demo",
                                                        "password": "a very long real password", "role": "owner"})
    assert response.status_code == 400
    with auth_app.connect() as db:  # even if such a row existed, an empty password must not open it
        db.execute("INSERT INTO users(email,name,role,password_hash,created_at) VALUES(?,?,?,?,?)",
                   ("someone@propmanager.demo", "Real Person", "owner", auth_app.hasher.hash("a very long real password"), 1))
    assert login(auth_app.app.test_client(), "someone@propmanager.demo", "").status_code == 401


def test_non_object_json_bodies_and_huge_ids_are_rejected_not_crashed(client):
    register(client, "owner@example.test", "owner")
    csrf = client.get("/api/auth/csrf").get_json()["csrfToken"]
    for raw in (b"[1,2]", b'"text"', b"123"):
        response = client.post("/api/properties", data=raw, content_type="application/json", headers={"X-CSRF-Token": csrf})
        assert response.status_code == 400
    assert client.post(f"/api/shortlists/{2**63}", headers={"X-CSRF-Token": csrf}).status_code in (400, 403, 404)


def test_signed_out_session_stops_working_immediately(client):
    import hashlib
    register(client, "renter@example.test")
    assert client.get("/api/auth/me").status_code == 200
    token = client.get_cookie("pm_session").value
    with auth_app.connect() as db:  # sign-out handled by a different Gunicorn worker
        db.execute("DELETE FROM auth_sessions WHERE token_hash=?", (hashlib.sha256(token.encode()).hexdigest(),))
    assert client.get("/api/auth/me").status_code == 401


def test_broker_cannot_link_property_to_missing_organization(client):
    owner = client
    register(owner, "owner@example.test", "owner")
    property_id = post_json(owner, "/api/properties", {"title": "Lavender Apartments", "address": "Baner, Pune",
                            "monthly_rent": 32000, "property_type": "Apartment", "unit_count": 1}).get_json()["property"]["id"]
    broker = auth_app.app.test_client()
    create_broker()
    login(broker, "broker@example.test")
    assert post_json(broker, f"/api/orgs/999/properties/{property_id}", {}).status_code == 403


def test_unlinked_ticket_rejects_unknown_assignee_and_vendor(client):
    owner, renter, broker = client, auth_app.app.test_client(), auth_app.app.test_client()
    register(owner, "owner@example.test", "owner")
    register(renter, "renter@example.test")
    create_broker()
    login(broker, "broker@example.test")
    property_id = post_json(owner, "/api/properties", {"title": "Lavender Apartments", "address": "Baner, Pune",
                            "monthly_rent": 32000, "property_type": "Apartment", "unit_count": 1}).get_json()["property"]["id"]
    application_id = post_json(renter, "/api/applications", {"property_id": property_id}).get_json()["id"]
    post_json(owner, f"/api/applications/{application_id}/decision", {"status": "Accepted"})
    ticket_id = post_json(renter, "/api/tickets", {"property_id": property_id, "title": "Leaking tap",
                          "description": "The tap keeps dripping", "category": "Plumbing", "priority": "Low"}).get_json()["id"]
    assert patch_json(broker, f"/api/tickets/{ticket_id}/operations", {"assignee_id": 999999}).status_code == 400
    assert patch_json(broker, f"/api/tickets/{ticket_id}/operations", {"vendor_id": 999999}).status_code == 400
    broker_id = broker.get("/api/auth/me").get_json()["user"]["id"]
    assert patch_json(broker, f"/api/tickets/{ticket_id}/operations", {"assignee_id": broker_id}).status_code == 200
