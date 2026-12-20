# The API

The server is in [backend](../backend). When it runs, you can try every call at `/docs`, for example <http://localhost:8000/docs>.

- **Sign-in:** send `Authorization: Bearer <token>`. The token comes from Supabase. In demo mode use `demo-owner`, `demo-finder` or `demo-desk`.
- **Photos:** JPG, PNG or WebP, up to 5 MB. Calls with a photo use `multipart/form-data`. All other calls use JSON.
- **Errors:** always `{"detail": "a sentence that people can read"}`.

## Calls

| Call | Who | What it does |
|---|---|---|
| `GET /health` | everybody | `{"status": "ok", "demo": true}` |
| `POST /items/lost` | signed in | Report a lost item. Returns the item and up to 3 matches |
| `POST /items/found` | signed in | Report a found item, with a question for the owner |
| `GET /items/mine` | signed in | My reports |
| `GET /items/{id}` | signed in | One item and its history |
| `GET /matches/{lost_id}` | the owner | Look for matches again |
| `POST /claims` | the owner | Start a claim. Returns the finder's question |
| `POST /claims/{id}/verify` | the owner | Answer the question. Returns the handover code if it is right |
| `GET /claims/mine` | signed in | My claims |
| `POST /handover/confirm` | the finder | Type the owner's code. Both reports close |
| `GET /admin/items` | campus desk | All items. Filters: `status`, `location_id`, `kind`, `limit`, `offset` |
| `POST /admin/items/{id}/status` | campus desk | Change the status, with an optional `note` |
| `GET /admin/original/{id}` | campus desk | A link to the original photo. It ends after 60 seconds |
| `GET /admin/stats` | campus desk | Numbers by status, place and item type |

## Report an item

| Field | Lost | Found |
|---|---|---|
| `photo` | optional | needed |
| `description` | optional, but a lost report needs a photo or a description | optional |
| `location_id` | needed | needed |
| `event_time` | optional, ISO time | optional |
| `secret_question`, `secret_answer` | no | needed |

The ids of the places are in [shared/campus_locations.json](../shared/campus_locations.json).

```bash
curl -X POST http://localhost:8000/items/lost \
  -H "Authorization: Bearer demo-owner" \
  -F "description=blue backpack for my laptop" \
  -F "location_id=block_2_library"
```

```json
{
  "item": { "id": "…", "kind": "lost", "status": "lost", "category": "bag", "color": "blue", "…": "…" },
  "matches": [
    {
      "found_item": { "id": "…", "category": "bag", "blurred_image_url": "…", "…": "…" },
      "score": 0.98,
      "strong": true,
      "breakdown": { "visual": 0.9, "text": 0.97, "location": 1.0, "time": 1.0 }
    }
  ]
}
```

The numbers are an example. `strong` is true from 0.97. Matches below 0.50 are not sent.

**Status of an item:** `lost` or `found`, then `matched` (the owner gave the right answer), then `returned`.

**Never sent to students:** the original photo, the secret answer, and who reported the item.

## Claim an item

```text
POST /claims                  {"lost_item_id": "…", "found_item_id": "…"}
                           -> {"claim_id": "…", "question": "What is tied to the zip?", "attempts_left": 3}

POST /claims/{id}/verify      {"answer": "a red ribbon"}
                           -> {"verified": true,  "qr_token": "K7QM-4TXA"}
                           or {"verified": false, "attempts_left": 2}

POST /handover/confirm        {"qr_token": "K7QM-4TXA"}
                           -> {"status": "returned", "category": "bag"}
```

Capital letters, signs and small words like "a" and "the" do not matter in the answer.

| Code | When |
|---|---|
| 400 | A field is missing or wrong, or the item is not open any more |
| 401 | Not signed in |
| 403 | The items don't match, or the page is only for the campus desk |
| 404 | We can't find it, or it is not yours |
| 409 | All 3 tries are used, or somebody else has claimed the item |
