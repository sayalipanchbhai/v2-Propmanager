"""Postgres-only behaviour. The wrapper tests always run; the integration tests
need a real server: set PM_TEST_PG_URL=postgresql://... (an empty database)."""
import os

import pytest

from backend import app as auth_app


class FakeRawCursor:
    def __init__(self, log, rows):
        self.log, self.rows, self.rowcount = log, rows, 0

    def execute(self, sql, params=()):
        self.log.append(sql)
        self.rowcount = 1
        return self

    def fetchone(self):
        return self.rows.pop(0) if self.rows else None


class FakeRaw:
    def __init__(self):
        self.log, self.rows, self.cursors = [], [], 0

    def cursor(self):
        self.cursors += 1
        return FakeRawCursor(self.log, self.rows)


def fake_connection():
    conn = auth_app.PostgresConnection.__new__(auth_app.PostgresConnection)
    conn.raw = FakeRaw()
    return conn


def test_insert_captures_its_own_id_even_after_later_inserts():
    conn = fake_connection()
    conn.raw.rows = [{"id": 41}, {"id": 900}]
    vendor = conn.execute("INSERT INTO vendors(name) VALUES(?)", ("Fixers",))
    conn.execute("INSERT INTO audit_log(action) VALUES(?)", ("vendor.created",))
    assert vendor.lastrowid == 41  # not the audit row's id
    assert conn.raw.log[0].endswith("RETURNING *")
    assert conn.raw.cursors == 2  # one cursor per statement


def test_existing_returning_clause_is_left_alone():
    conn = fake_connection()
    conn.execute("INSERT INTO units(label) VALUES(?) RETURNING id,label", ("A",))
    assert conn.raw.log[0].count("RETURNING") == 1


PG_URL = os.environ.get("PM_TEST_PG_URL")
if os.environ.get("PM_REQUIRE_POSTGRES") and not PG_URL:
    # The CI Postgres job sets this: never let its tests skip silently.
    raise RuntimeError("PM_REQUIRE_POSTGRES is set but PM_TEST_PG_URL is missing.")
needs_pg = pytest.mark.skipif(not PG_URL, reason="set PM_TEST_PG_URL to run Postgres integration tests")


@pytest.fixture
def pg_client(monkeypatch):
    monkeypatch.setattr(auth_app, "DATABASE_URL", PG_URL)
    monkeypatch.setattr(auth_app, "USING_POSTGRES", True)
    monkeypatch.setattr(auth_app, "COOKIE_SECURE", False)
    monkeypatch.setattr(auth_app, "_pg_pool", None)
    monkeypatch.setattr(auth_app, "_cached_postgres", None)
    auth_app._initialized_database = None
    auth_app.init_db()
    auth_app.run_seed(reset=True, force=True, echo=lambda *a, **k: None)
    yield
    auth_app._initialized_database = None


def signed_in(email, password):
    client = auth_app.app.test_client()
    csrf = client.get("/api/auth/csrf").get_json()["csrfToken"]
    assert client.post("/api/auth/login", json={"email": email, "password": password},
                       headers={"X-CSRF-Token": csrf}).status_code == 200
    return client


def send(client, method, path, body):
    csrf = client.get("/api/auth/csrf").get_json()["csrfToken"]
    return client.open(path, method=method, json=body, headers={"X-CSRF-Token": csrf})


@needs_pg
def test_postgres_create_vendor_enquiry_and_photo(pg_client):
    broker = signed_in("asha.broker@propmanager.demo", "BrokerDemo@2026")
    renter = signed_in("meera.renter@propmanager.demo", "RenterDemo@2026")
    org_id = broker.get("/api/orgs").get_json()["organizations"][0]["id"]

    vendor = send(broker, "POST", f"/api/orgs/{org_id}/vendors", {"name": "QuickFix Plumbing", "service_type": "Plumbing"})
    assert vendor.status_code == 201 and vendor.get_json()["vendor"]["name"] == "QuickFix Plumbing"

    listing = renter.get("/api/properties").get_json()["properties"][0]["id"]
    enquiry = send(renter, "POST", f"/api/properties/{listing}/enquiries", {"message": "Can I visit?", "visit_date": "Saturday"})
    assert enquiry.status_code == 201 and enquiry.get_json()["id"]

    ticket = renter.get("/api/tickets").get_json()["tickets"][0]["id"]
    photo = send(renter, "POST", f"/api/tickets/{ticket}/photos", {"url": "https://example.test/leak.jpg"})
    assert photo.status_code == 201 and photo.get_json()["id"]


@needs_pg
def test_postgres_rejects_nul_text_and_huge_numbers_cleanly(pg_client):
    owner = signed_in("rohan.owner@propmanager.demo", "OwnerDemo@2026")
    assert send(owner, "PATCH", "/api/auth/me", {"name": "Bad\u0000Name"}).status_code == 400
    prop = owner.get("/api/properties?mine=1").get_json()["properties"][0]["id"]
    assert send(owner, "POST", f"/api/properties/{prop}/units", {"unit_label": "Z", "monthly_rent": 2**40}).status_code == 400


@needs_pg
def test_postgres_simultaneous_accepts_never_double_book_the_last_room(pg_client):
    import threading
    owner = auth_app.app.test_client()
    send(owner, "POST", "/api/auth/register", {"name": "Race Owner", "email": "race.owner@example.test",
         "password": "correct horse battery staple", "role": "owner"})
    property_id = send(owner, "POST", "/api/properties", {"title": "Last Room", "address": "Baner, Pune",
                       "monthly_rent": 9000, "unit_count": 1, "property_type": "PG/Hostel"}).get_json()["property"]["id"]
    applications = []
    for i in range(6):
        renter = auth_app.app.test_client()
        send(renter, "POST", "/api/auth/register", {"name": f"Renter {i}", "email": f"race{i}@example.test",
             "password": "correct horse battery staple", "role": "renter"})
        applications.append(send(renter, "POST", "/api/applications", {"property_id": property_id}).get_json()["id"])
    tabs = [signed_in("race.owner@example.test", "correct horse battery staple") for _ in applications]
    barrier, codes = threading.Barrier(len(tabs)), []

    def accept(tab, application_id):
        barrier.wait()
        codes.append(send(tab, "POST", f"/api/applications/{application_id}/decision", {"status": "Accepted"}).status_code)

    threads = [threading.Thread(target=accept, args=pair) for pair in zip(tabs, applications)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert sorted(codes).count(200) == 1
    with auth_app.connect() as db:
        assert db.execute("SELECT COUNT(*) c FROM applications WHERE property_id=? AND status='Accepted'",
                          (property_id,)).fetchone()["c"] == 1
