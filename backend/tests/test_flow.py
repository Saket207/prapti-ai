"""The whole story: report, match, prove, meet, return."""

import pytest

from app.demo.store import DEMO_PEOPLE, DemoClient
from app.routes import claims
from app.services import reports
from conftest import as_person, photo

OWNER, FINDER, DESK = as_person("owner"), as_person("finder"), as_person("desk")


def report_lost(api, picture, words, place, who=OWNER):
    answer = api.post("/items/lost", headers=who, files=photo(picture) if picture else None,
                      data={"location_id": place, "description": words})
    assert answer.status_code == 201, answer.text
    return answer.json()


def answer_question(api, claim_id, answer, who=OWNER):
    return api.post(f"/claims/{claim_id}/verify", headers=who, json={"answer": answer})


def test_backpack_comes_home(api, monkeypatch):
    sent = []
    monkeypatch.setattr(claims, "notify_user_by_id", lambda event, user, data, client: sent.append((event, user, data)))

    report = report_lost(api, "020_lost.webp", "blue backpack, can be used as briefcase", "block_2_library")
    best = report["matches"][0]
    assert best["found_item"]["description"] == "blue laptop bag with shoulder straps"
    assert best["found_item"]["category"] == "bag"
    assert "reporter_id" not in best["found_item"]

    ids = {"lost_item_id": report["item"]["id"], "found_item_id": best["found_item"]["id"]}
    claim = api.post("/claims", headers=OWNER, json=ids).json()
    assert claim["question"] and "answer" not in claim and claim["attempts_left"] == 3

    wrong = answer_question(api, claim["claim_id"], "blue rope").json()
    assert wrong == {"verified": False, "qr_token": None, "attempts_left": 2}
    right = answer_question(api, claim["claim_id"], "A red ribbon!").json()
    assert right["verified"] and len(right["qr_token"]) == 9

    # The finder hears about the owner, but never gets the code.
    assert {event for event, _, _ in sent} == {"handover_ready", "claim_received"}
    assert right["qr_token"] not in str(sent)

    mine = api.get("/claims/mine", headers=OWNER).json()["claims"][0]
    assert mine["qr_token"] == right["qr_token"]

    code = right["qr_token"].lower().replace("-", " ")
    assert api.post("/handover/confirm", headers=OWNER, json={"qr_token": code}).status_code == 404
    done = api.post("/handover/confirm", headers=FINDER, json={"qr_token": code})
    assert done.json() == {"status": "returned", "category": "bag"}
    assert api.post("/handover/confirm", headers=FINDER, json={"qr_token": code}).status_code == 409

    history = api.get(f"/items/{report['item']['id']}", headers=OWNER).json()["history"]
    assert [h["new_status"] for h in history] == ["lost", "matched", "returned"]


def test_three_wrong_answers_lock_the_item(api):
    first = report_lost(api, "034_lost.webp", "black headphones with orange circles", "block_19_computing_hub")
    found_id = first["matches"][0]["found_item"]["id"]
    claim = api.post("/claims", headers=OWNER, json={"lost_item_id": first["item"]["id"], "found_item_id": found_id}).json()
    assert [answer_question(api, claim["claim_id"], "no").json()["attempts_left"] for _ in range(3)] == [2, 1, 0]
    assert answer_question(api, claim["claim_id"], "Anu").status_code == 409

    # A second report must not give three more tries.
    again = report_lost(api, "034_lost.webp", "black headphones with orange circles", "block_19_computing_hub")
    ids = {"lost_item_id": again["item"]["id"], "found_item_id": found_id}
    assert api.post("/claims", headers=OWNER, json=ids).status_code == 409


def test_you_can_only_claim_a_real_match(api):
    lost = report_lost(api, None, "yellow umbrella", "parking_bays")
    items = api.get("/admin/items?kind=found&status=found", headers=DESK).json()
    other = next(i for i in items if i["category"] == "watch")
    ids = {"lost_item_id": lost["item"]["id"], "found_item_id": other["id"]}
    assert api.post("/claims", headers=OWNER, json=ids).status_code == 403


def test_a_new_found_item_alerts_the_owner(api, monkeypatch):
    sent = []
    monkeypatch.setattr(reports, "notify_user_by_id", lambda event, user, data, client: sent.append((event, user)))
    report_lost(api, "126_lost.webp", "red bluetooth speaker", "pc_sagar_auditorium")
    form = {"location_id": "pc_sagar_auditorium", "description": "red portable speaker", "secret_question": "What is on the back?", "secret_answer": "tape"}
    answer = api.post("/items/found", headers=FINDER, data=form, files=photo("126_found.webp"))
    assert answer.status_code == 201, answer.text
    assert ("match_found", DEMO_PEOPLE["demo-owner"]["id"]) in sent


def test_bad_reports_get_a_clear_message(api):
    ok = {"location_id": "block_2_library", "description": "blue bag"}
    cases = [
        ({"location_id": "block_2_library"}, "photo or write"),
        ({**ok, "location_id": "the_moon"}, "place on campus"),
        ({**ok, "event_time": "2999-01-01T00:00:00Z"}, "future"),
        ({**ok, "event_time": "yesterday"}, "date or time"),
    ]
    for data, words in cases:
        answer = api.post("/items/lost", headers=OWNER, data=data)
        assert answer.status_code == 400 and words in answer.json()["detail"], answer.text
    fake = {"photo": ("x.jpg", b"not a photo", "image/jpeg")}
    assert api.post("/items/lost", headers=OWNER, data=ok, files=fake).status_code == 400


@pytest.mark.parametrize("path", ["/admin/items", "/admin/stats"])
def test_only_the_campus_desk_sees_everything(api, path):
    assert api.get(path).status_code == 401
    assert api.get(path, headers={"Authorization": "Bearer dev-test-admin-token"}).status_code == 401
    assert api.get(path, headers=OWNER).status_code == 403
    assert api.get(path, headers=DESK).status_code == 200


def test_original_photo_is_private(api):
    item = api.get("/admin/items?kind=found", headers=DESK).json()[0]
    assert api.get(f"/admin/original/{item['id']}", headers=OWNER).status_code == 403
    link = api.get(f"/admin/original/{item['id']}", headers=DESK).json()["original_image_url"]
    assert api.get(link.replace("http://localhost:8000", "")).status_code == 200
    assert api.get("/demo/original/guess").status_code == 404
    path = DemoClient().table("items").select("*").eq("id", item["id"]).maybe_single().execute().data["original_image_path"]
    assert api.get(f"/demo/storage/v1/object/public/blurred/{path}").status_code == 404


def test_status_change_is_written_once(api):
    item = api.get("/admin/items?kind=found&status=found", headers=DESK).json()[-1]
    api.post(f"/admin/items/{item['id']}/status", headers=DESK, json={"status": "returned"})
    history = api.get(f"/items/{item['id']}", headers=DESK).json()["history"]
    assert [h["new_status"] for h in history] == ["found", "returned"]
