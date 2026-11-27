from backend import app as auth_app
from backend.tests.conftest import create_broker, login, patch_json, post_json, register


def delete_json(client, path):
    csrf = client.get("/api/auth/csrf").get_json()["csrfToken"]
    return client.delete(path, headers={"X-CSRF-Token": csrf})


def test_rich_filters_map_radius_and_property_detail(client):
    owner = client
    broker = auth_app.app.test_client()
    register(owner, "owner@example.test", "owner", "Portfolio Owner")
    create_broker()
    login(broker, "broker@example.test")
    created = post_json(owner, "/api/properties", {
        "title": "Lavender Apartments", "address": "Baner, Pune", "monthly_rent": 32000,
        "bedrooms": 2, "unit_count": 2, "amenities": "Parking,Lift,Security",
        "furnished": "Semi-furnished", "latitude": 18.559, "longitude": 73.786,
        "deposit_paise": 6400000,
    })
    assert created.status_code == 201
    property_id = created.get_json()["property"]["id"]

    assert owner.get("/api/properties?furnished=Semi-furnished").get_json()["properties"][0]["id"] == property_id
    assert owner.get("/api/properties?amenities=Lift").get_json()["properties"][0]["id"] == property_id
    assert owner.get("/api/properties?bedrooms=2").get_json()["properties"][0]["id"] == property_id
    assert owner.get("/api/properties?min_deposit=6000000&max_deposit=7000000").get_json()["properties"][0]["id"] == property_id
    assert owner.get("/api/properties?lat=18.56&lng=73.79&radius_km=2").get_json()["properties"][0]["id"] == property_id
    assert owner.get("/api/properties?lat=19.076&lng=72.877&radius_km=5").get_json()["properties"] == []

    detail = owner.get(f"/api/properties/{property_id}").get_json()
    assert detail["property"]["amenities"] == "Parking,Lift,Security"
    assert len(detail["units"]) == 2
    assert detail["area"]["count"] >= 1

    assert post_json(broker, f"/api/properties/{property_id}/verify", {}).status_code == 200
    assert owner.get("/api/properties?verified_only=1").get_json()["properties"][0]["verification_status"] == "Verified"


def test_saved_searches_shortlists_and_enquiry_to_lead(client):
    owner = client
    broker = auth_app.app.test_client()
    renter = auth_app.app.test_client()
    register(owner, "owner@example.test", "owner", "Portfolio Owner")
    register(renter, "renter@example.test")
    create_broker()
    login(broker, "broker@example.test")
    org_id = post_json(owner, "/api/orgs", {"name": "Northstar", "slug": "northstar"}).get_json()["organization"]["id"]
    property_id = post_json(owner, "/api/properties", {
        "title": "Garden Flats", "address": "12 Park Road, Pune", "monthly_rent": 28000,
    }).get_json()["property"]["id"]
    post_json(owner, f"/api/orgs/{org_id}/properties/{property_id}", {})

    saved = post_json(renter, "/api/saved-searches", {
        "name": "Pune under 30k", "filters": {"location": "Pune", "max_rent": 30000}, "is_alert": True,
    })
    assert saved.status_code == 201
    assert renter.get("/api/saved-searches").get_json()["searches"][0]["name"] == "Pune under 30k"
    assert post_json(renter, f"/api/shortlists/{property_id}", {}).status_code == 201
    assert renter.get("/api/shortlists").get_json()["properties"][0]["id"] == property_id
    assert delete_json(renter, f"/api/shortlists/{property_id}").status_code == 200

    enquiry = post_json(renter, f"/api/properties/{property_id}/enquiries", {
        "message": "Can I view it Saturday?", "visit_date": "Saturday 4pm",
    })
    assert enquiry.status_code == 201
    leads = owner.get(f"/api/orgs/{org_id}/leads").get_json()["leads"]
    assert any(lead["source"] == "Website" and "Saturday 4pm" in lead["notes"] for lead in leads)
    assert any(row["property_id"] == property_id for row in renter.get("/api/enquiries").get_json()["enquiries"])
    assert broker.get("/api/enquiries").get_json()["enquiries"]
