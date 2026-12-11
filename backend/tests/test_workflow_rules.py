"""Business rules found broken by the 20,000-action workflow bot."""
from datetime import datetime, timezone

from backend import app as auth_app
from backend.tests.conftest import create_broker, login, patch_json, post_json, register


def make_property(owner, units):
    return post_json(owner, "/api/properties", {"title": "Willow PG Rooms", "address": "Kothrud, Pune",
                     "monthly_rent": 14500, "property_type": "PG/Hostel", "unit_count": units}).get_json()["property"]["id"]


def rent(owner, renter, property_id):
    application_id = post_json(renter, "/api/applications", {"property_id": property_id}).get_json()["id"]
    assert post_json(owner, f"/api/applications/{application_id}/decision", {"status": "Accepted"}).status_code == 200
    return application_id


def test_property_stays_listed_until_every_unit_is_rented(client):
    owner, first, second = client, auth_app.app.test_client(), auth_app.app.test_client()
    register(owner, "owner@example.test", "owner")
    register(first, "first@example.test")
    register(second, "second@example.test")
    property_id = make_property(owner, 2)

    rent(owner, first, property_id)
    # One room is still free: the listing must stay visible and accept applications.
    assert property_id in [p["id"] for p in second.get("/api/properties").get_json()["properties"]]
    rent(owner, second, property_id)
    # Now full: hidden from search.
    assert property_id not in [p["id"] for p in second.get("/api/properties").get_json()["properties"]]


def test_adding_a_unit_to_a_full_property_lists_it_again(client):
    owner, renter = client, auth_app.app.test_client()
    register(owner, "owner@example.test", "owner")
    register(renter, "renter@example.test")
    property_id = make_property(owner, 1)
    rent(owner, renter, property_id)
    assert post_json(owner, f"/api/properties/{property_id}/units", {"unit_label": "Room 2", "monthly_rent": 14500}).status_code == 201
    with auth_app.connect() as db:
        assert db.execute("SELECT status FROM properties WHERE id=?", (property_id,)).fetchone()["status"] == "Available"


def test_ending_a_rental_keeps_an_owner_marked_unavailable_listing_unavailable(client):
    owner, renter = client, auth_app.app.test_client()
    register(owner, "owner@example.test", "owner")
    register(renter, "renter@example.test")
    property_id = make_property(owner, 2)
    application_id = rent(owner, renter, property_id)
    assert patch_json(owner, f"/api/properties/{property_id}", {"title": "Willow PG Rooms", "address": "Kothrud, Pune",
                      "monthly_rent": 14500, "property_type": "PG/Hostel", "unit_count": 2,
                      "status": "Unavailable"}).status_code == 200
    assert post_json(owner, f"/api/applications/{application_id}/end", {"reason": "Moved out"}).status_code == 200
    with auth_app.connect() as db:
        assert db.execute("SELECT status FROM properties WHERE id=?", (property_id,)).fetchone()["status"] == "Unavailable"


def test_unit_count_edits_keep_units_in_step(client):
    owner, renter = client, auth_app.app.test_client()
    register(owner, "owner@example.test", "owner")
    register(renter, "renter@example.test")
    property_id = make_property(owner, 4)
    rent(owner, renter, property_id)
    edit = {"title": "Willow PG Rooms", "address": "Kothrud, Pune", "monthly_rent": 14500, "property_type": "PG/Hostel"}

    assert patch_json(owner, f"/api/properties/{property_id}", {**edit, "unit_count": 2}).status_code == 200
    with auth_app.connect() as db:
        count = db.execute("SELECT unit_count FROM properties WHERE id=?", (property_id,)).fetchone()[0]
        units = db.execute("SELECT status FROM units WHERE property_id=?", (property_id,)).fetchall()
    assert count == len(units) == 2
    assert "Rented" in [u["status"] for u in units]  # the occupied room is never removed

    # Can't shrink below the rooms that are rented.
    assert patch_json(owner, f"/api/properties/{property_id}", {**edit, "unit_count": 0}).status_code == 400


def test_new_month_charges_every_active_rental_even_if_one_was_accepted_first(client):
    owner, broker = client, auth_app.app.test_client()
    register(owner, "owner@example.test", "owner")
    create_broker()
    login(broker, "broker@example.test")
    renters = []
    for i in range(3):
        renters.append(auth_app.app.test_client())
        register(renters[-1], f"renter{i}@example.test")
    property_id = make_property(owner, 3)
    rent(owner, renters[0], property_id)
    rent(owner, renters[1], property_id)

    period = datetime.now(timezone.utc).strftime("%Y-%m")
    with auth_app.connect() as db:  # a new month starts: nothing charged yet for this period
        db.execute("DELETE FROM commission_cycles WHERE billing_period=?", (period,))
    rent(owner, renters[2], property_id)  # first event of the month is a new acceptance

    charged = {(c["application_id"], c["party"]) for c in broker.get("/api/commissions").get_json()["commissions"]
               if c["billing_period"] == period}
    assert len(charged) == 6  # 3 rentals x renter + owner


def test_startup_relists_homes_wrongly_marked_rented(client):
    owner = client
    register(owner, "owner@example.test", "owner")
    property_id = make_property(owner, 3)
    with auth_app.connect() as db:  # state left behind by the old acceptance rule
        db.execute("UPDATE properties SET status='Rented' WHERE id=?", (property_id,))
    auth_app.init_db()
    with auth_app.connect() as db:
        assert db.execute("SELECT status FROM properties WHERE id=?", (property_id,)).fetchone()["status"] == "Available"


def test_demo_seed_keeps_partly_rented_homes_listed(client):
    auth_app.run_seed(reset=True, force=True, echo=lambda *a, **k: None)
    with auth_app.connect() as db:
        hidden = db.execute("""SELECT COUNT(*) FROM properties p WHERE p.status='Rented' AND EXISTS
                               (SELECT 1 FROM units u WHERE u.property_id=p.id AND u.status='Available')""").fetchone()[0]
    assert hidden == 0


def test_ticket_list_includes_photos_and_rejects_attribute_breaking_urls(client):
    owner, renter = client, auth_app.app.test_client()
    register(owner, "owner@example.test", "owner")
    register(renter, "renter@example.test")
    property_id = make_property(owner, 1)
    rent(owner, renter, property_id)
    ticket = post_json(renter, "/api/tickets", {"property_id": property_id, "title": "Leaking tap",
                       "description": "The tap keeps dripping", "category": "Plumbing", "priority": "Low"}).get_json()["id"]
    bad = 'https://x.test/a.jpg"><img src=x onerror=alert(1)>'
    assert post_json(renter, f"/api/tickets/{ticket}/photos", {"url": bad}).status_code == 400
    assert post_json(owner, "/api/properties", {"title": "Bad image", "address": "Baner, Pune", "monthly_rent": 1000,
                     "unit_count": 1, "image_url": "https://x.test/a.jpg')\"><b>"}).status_code == 400
    assert post_json(renter, f"/api/tickets/{ticket}/photos", {"url": "https://example.test/leak.jpg"}).status_code == 201
    listed = renter.get("/api/tickets").get_json()["tickets"][0]
    assert [p["url"] for p in listed["photos"]] == ["https://example.test/leak.jpg"]


def test_csv_cells_that_spreadsheets_would_run_as_formulas_are_neutralised():
    for text in ("=HYPERLINK(\"http://x\")", "+1", "-2", "@SUM(A1)", "\tcmd", "\rcmd"):
        assert auth_app.csv_cell(text).startswith("'")
    assert auth_app.csv_cell("Leaking tap") == "Leaking tap"


def test_owner_gets_a_workspace_and_new_properties_join_it(client):
    owner = client
    register(owner, "owner@example.test", "owner")
    orgs = owner.get("/api/orgs").get_json()["organizations"]
    assert len(orgs) == 1 and orgs[0]["member_role"] == "org_admin"
    property_id = make_property(owner, 1)
    assert owner.get(f"/api/properties/{property_id}").get_json()["property"]["org_id"] == orgs[0]["id"]


def test_property_cannot_be_added_to_someone_elses_workspace(client):
    owner, other = client, auth_app.app.test_client()
    register(owner, "owner@example.test", "owner")
    register(other, "other@example.test", "owner")
    other_org = other.get("/api/orgs").get_json()["organizations"][0]["id"]
    response = post_json(owner, "/api/properties", {"title": "Willow PG Rooms", "address": "Kothrud, Pune",
                         "monthly_rent": 14500, "property_type": "PG/Hostel", "unit_count": 1, "org_id": other_org})
    assert response.status_code == 403


def test_broker_can_add_a_property(client):
    create_broker()
    login(client, "broker@example.test")
    response = post_json(client, "/api/properties", {"title": "Broker Listed Flat", "address": "Baner, Pune",
                         "monthly_rent": 21000, "property_type": "Apartment", "unit_count": 2})
    assert response.status_code == 201


def test_owner_and_broker_can_log_requests_only_for_homes_they_manage(client):
    owner, stranger, renter, broker = (client, auth_app.app.test_client(),
                                       auth_app.app.test_client(), auth_app.app.test_client())
    register(owner, "owner@example.test", "owner")
    register(stranger, "stranger@example.test", "owner")
    register(renter, "renter@example.test")
    create_broker()
    login(broker, "broker@example.test")
    property_id = make_property(owner, 2)
    rent(owner, renter, property_id)
    renter_id = renter.get("/api/auth/me").get_json()["user"]["id"]
    stranger_id = stranger.get("/api/auth/me").get_json()["user"]["id"]
    issue = {"property_id": property_id, "title": "Lift is stuck", "description": "The lift stops between floors",
             "category": "Maintenance", "priority": "High"}

    assert post_json(owner, "/api/tickets", issue).status_code == 201
    assert post_json(broker, "/api/tickets", issue).status_code == 201
    assert post_json(stranger, "/api/tickets", issue).status_code == 403
    # On behalf of the resident who rents it: allowed. Anyone else: rejected.
    assert post_json(owner, "/api/tickets", {**issue, "renter_id": renter_id}).status_code == 201
    assert post_json(owner, "/api/tickets", {**issue, "renter_id": stranger_id}).status_code == 400
    assert post_json(owner, "/api/tickets", {**issue, "property_id": 999999}).status_code == 404
    titles = [t["title"] for t in renter.get("/api/tickets").get_json()["tickets"]]
    assert titles.count("Lift is stuck") == 1


def test_owner_cannot_verify_their_own_listing(client):
    owner, broker = client, auth_app.app.test_client()
    register(owner, "owner@example.test", "owner")
    create_broker()
    login(broker, "broker@example.test")
    property_id = make_property(owner, 1)
    assert post_json(owner, f"/api/properties/{property_id}/verify", {}).status_code == 403
    assert post_json(broker, f"/api/properties/{property_id}/verify", {}).status_code == 200
