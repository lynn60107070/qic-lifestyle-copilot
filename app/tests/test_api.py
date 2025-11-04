from fastapi.testclient import TestClient
from app.main import app
c = TestClient(app)

def test_health():
    assert c.get("/health").status_code==200

def test_recommend_cards():
    r = c.post("/recommend", json={"user_id":"u1","context_area":"West Bay"})
    assert r.status_code==200
    js = r.json(); assert "cards" in js and len(js["cards"])>=1
    assert "loyalty_points" in js

def test_loyalty_increases():
    prev = c.post("/recommend", json={"user_id":"u1"}).json()["loyalty_points"]
    c.post("/action/book", json={"user_id":"u1","card_id":"c1"})
    now = c.post("/recommend", json={"user_id":"u1"}).json()["loyalty_points"]
    assert now >= prev + 25
