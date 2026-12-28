<p align="center">
  <img src="docs/logo.svg" width="84" alt="">
</p>

<h1 align="center">Prapti</h1>

<p align="center">
  <b>Lost it on campus? Let's find its match.</b><br>
  A lost and found website for Dayananda Sagar College of Engineering, Bengaluru.<br>
  It matches items by photo and by words, hides private details, and checks who the real owner is.
</p>

<p align="center">
  <a href="https://github.com/Saket207/prapti-ai/actions/workflows/tests.yml"><img src="https://github.com/Saket207/prapti-ai/actions/workflows/tests.yml/badge.svg?branch=redesign" alt="Tests"></a>
</p>

<p align="center">
  <a href="https://cdn.jsdelivr.net/gh/Saket207/prapti-ai@redesign/docs/demo.mp4"><img src="docs/demo-poster.jpg" width="860" alt="Watch the two minute demo video"></a><br>
  <b><a href="https://cdn.jsdelivr.net/gh/Saket207/prapti-ai@redesign/docs/demo.mp4">Watch the 2 minute demo, with sound</a></b>
</p>

**[See the whole app in your browser, no setup needed](https://claude.ai/artifact/NQQH1CnqrQ5bfC3BJdmXvH)**

**Prapti** (प्राप्ति) means "getting back" in Sanskrit.

- [The problem](#the-problem)
- [How it works](#how-it-works)
- [What you see](#what-you-see)
- [How accurate is it?](#how-accurate-is-it)
- [How the matching works](#how-the-matching-works)
- [Privacy and safety](#privacy-and-safety)
- [Run it on your computer](#run-it-on-your-computer)
- [Use real accounts and data](#use-real-accounts-and-data)
- [Folders](#folders)
- [Tests](#tests)
- [What it can't do yet](#what-it-cant-do-yet)
- [Credits](#credits)

## The problem

A student loses a bag and writes in a group chat. Ten minutes later the message is gone under fifty others. The person who found the bag never sees it.

Even when they do meet, two questions stay open. Is this the real owner? And should a photo of someone's ID card be in a public chat?

Prapti answers both. It compares every lost report with every open found item, and it gives an item back only after the owner proves it is theirs.

## How it works

```mermaid
flowchart TD
    A["Rahul finds a bag<br>and adds one photo"] --> B["Prapti hides faces,<br>text and barcodes"]
    B --> C["Rahul writes a question<br>only the owner can answer"]
    D["Ananya lost a bag.<br>She adds a photo or a few words"] --> E["The model compares<br>photo, words, place and time"]
    C --> E
    E --> F["Ananya sees up to<br>three matches"]
    F --> G{"Is her answer<br>right?"}
    G -- "Yes" --> H["She gets a<br>handover code"]
    G -- "Wrong 3 times" --> I["Campus desk"]
    H --> J["They meet. Rahul types<br>the code. Item returned"]
```

1. **Report.** The finder adds a photo, a place and a secret question, for example "What is tied to the zip?". The owner adds an old photo, or a few words, or both.
2. **Match.** The owner sees up to three matches at once. If nothing is there yet, Prapti keeps the report open and sends an email when a strong match arrives.
3. **Prove it.** The owner answers the finder's question. There are three tries for each item.
4. **Meet.** The owner gets a code like `K7QM-4TXA`, also as a QR code. The finder types it in when the item is handed over, and both reports close.

Ananya and Rahul are invented people. The demo items are samples.

## What you see

| Home page with a scroll story | A match, found from two different photos |
|---|---|
| ![Home page](docs/screens/home.webp) | ![A match](docs/screens/match.webp) |
| **The test results, one matchstick for each item** | **Private details, before and after** |
| ![Test results](docs/screens/results.webp) | ![Privacy](docs/screens/privacy.webp) |
| **The campus desk** | **The 14 places on campus** |
| ![Campus desk](docs/screens/desk.webp) | ![Campus](docs/screens/campus.webp) |

Every item is drawn as an old Indian matchbox label, because Prapti finds its *match*. The colours come from the rainbow wall on the campus. The website works on phones, with a keyboard, and with animations turned off.

## How accurate is it?

We took 116 real products. Each one has two different photos: one for the owner, one for the finder. Then we asked Prapti to find each lost item among all 116 found items.

| The owner gives | Right item is first | Right item is in the top 3 |
|---|---|---|
| **Photo and words** | **79%** | **97%** |
| Words only | 76% | 96% |
| Photo only | 72% | 96% |
| Photo and words, but the finder wrote nothing | 68% | 89% |
| Photo only, and the finder wrote nothing | 52% | 76% |

The first version of Prapti, on the same test with photo and words: **32%** first and **55%** in the top 3.

| Other checks | Before | Now |
|---|---|---|
| Item type from the photo | 80% | 88% |
| Item type from photo and words | not measured | 97% |

**Please read these numbers with care.**

- The test is small, and it uses product photos. Real photos from a dark corridor are harder.
- We wrote the descriptions ourselves.
- Place and time are not in the test, because we have no real history yet.
- When the right item is *not* there, Prapti still shows something similar about 8 times out of 10, and a "very strong match" about 1 time out of 4. So a match is only a suggestion. The finder's question decides.

No photo matcher is right every time. Two black wallets can look the same to people too. That is why Prapti shows three matches and asks for proof.

The model never saw the items it is tested on: we used 5-fold cross-validation. You can repeat the test with `python evaluation/evaluate.py`. All numbers are in [evaluation/results.json](evaluation/results.json).

<details>
<summary><b>What was wrong in the first version?</b></summary>

- The old 96% number came from an unfair test: the same photo was used on both sides.
- Photos and words were mixed with fixed weights that we had guessed. Now they are learned from examples.
- Only the newest 20 to 50 items were searched. Now every open item is searched.
- Alerts for new matches were never sent.
- The privacy blur did nothing on many photos, and showed the original photo when it failed.
- The finder also got the owner's code, so a finder could confirm a handover alone.
- There was no limit on wrong answers, and students could give themselves the admin role.

All of these are fixed, and most have a test.

</details>

## How the matching works

```mermaid
flowchart LR
    LP["Owner's photo"] --> CLIP
    LW["Owner's words"] --> CLIP
    FP["Finder's photo"] --> CLIP
    FW["Finder's words"] --> CLIP
    CLIP["CLIP model<br>512 numbers each"] --> P["4 comparisons:<br>photo-photo, photo-words,<br>words-photo, words-words"]
    P --> M["Learned weights"]
    T["Place and time"] --> S
    M --> S["One score,<br>0 to 1"]
    S --> R["0.50 and more: show it<br>0.97 and more: send an alert"]
```

- **The model** is [CLIP ViT-B/32, trained on LAION-2B](https://huggingface.co/laion/CLIP-ViT-B-32-laion2B-s34B-b79K). It turns a photo or a sentence into 512 numbers, so a photo can be compared with words. It runs on a normal CPU.
- **The weights** for the four comparisons come from a small logistic regression: [evaluation/train_matcher.py](evaluation/train_matcher.py). There is a separate set for each case, for example when the owner has no photo.
- **Place and time** add or remove a little. The same building helps. An item found a day *before* it was lost almost never matches. These are simple rules that we chose, not learned ones.
- **Item type and colour** come from the photo and the words together.

The code is in [backend/app/ml](backend/app/ml).

## Privacy and safety

| Risk | What Prapti does |
|---|---|
| A found ID card shows a name and a number | Faces, text, barcodes and QR codes are hidden before the photo is public |
| The privacy step breaks | The report stops. The photo is never published without it |
| Somebody needs the original | Only the campus desk can open it, with a link that ends after 60 seconds |
| A stranger says "that's mine" | They must have a matching report *and* answer the question. Three tries, then the campus desk |
| The finder closes the report alone | The code goes only to the owner |
| A student tries the admin pages | The role is read from our own table, which students can't change |

More about this, and what is still missing: [docs/privacy.md](docs/privacy.md).

## Run it on your computer

You need [Python 3.11 or newer](https://www.python.org/downloads/), [Node.js 20.9 or newer](https://nodejs.org/) and about 3 GB of free space. **Demo mode needs no account and no keys.** Everything stays in memory and no emails are sent.

**1. Get the code**

```bash
git clone https://github.com/Saket207/prapti-ai.git
cd prapti-ai
```

**2. Start the server** (first terminal)

```bash
cp .env.example .env
cd backend
python -m venv venv
venv\Scripts\activate          # Mac and Linux: source venv/bin/activate
pip install -r requirements.txt
python -m uvicorn app.main:app --port 8000
```

The first start downloads the model (about 600 MB) and prepares the samples. Wait until you see `Application startup complete`.

**3. Start the website** (second terminal)

```bash
cd frontend
cp .env.example .env.local
npm install
npm run dev
```

**4. Open <http://localhost:3000>** and try the whole story:

1. At the top, choose **Ananya**. Open *I lost something*, write `blue backpack for my laptop`, choose the library and send.
2. Choose the blue bag. The question is "What is tied to the zip?". The answer is `red ribbon`.
3. Copy the code. Change to **Rahul**, open *My reports*, then *Confirm the handover*, and type the code.
4. Change to **Campus desk** to see all reports and the numbers.

Restart the server to get fresh samples.

<details>
<summary><b>Something doesn't work?</b></summary>

| You see | Do this |
|---|---|
| "We can't reach the server" | Is the server running? `http://localhost:8000/health` must show `"status":"ok"` |
| The first report is slow | The model loads once. After that a report takes a few seconds on a normal laptop |
| Port 8000 is in use | Use another port, and write it in `PUBLIC_API_URL` in `.env` and `NEXT_PUBLIC_API_URL` in `frontend/.env.local` |
| `cp` is not known (old Windows terminal) | Use `copy` |

</details>

## Use real accounts and data

1. Make a project on [Supabase](https://supabase.com). In the SQL editor run [supabase/schema.sql](supabase/schema.sql), then [supabase/rls.sql](supabase/rls.sql).
2. Fill in `.env`, with `DEMO_MODE=false`:

   | Name | What it is |
   |---|---|
   | `SUPABASE_URL`, `SUPABASE_SERVICE_KEY` | Supabase, *Settings*, *API*. The service key is secret. It belongs only on the server |
   | `FRONTEND_URL` | The address of your website. Only this address may call the server |
   | `PUBLIC_API_URL` | The address of the server |
   | `BREVO_API_KEY`, `SENDER_EMAIL` | For emails, from [Brevo](https://www.brevo.com). Without them Prapti works, but sends no emails |

3. Fill in `frontend/.env.local`: `NEXT_PUBLIC_API_URL`, `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_ANON_KEY`.
4. Make yourself the campus desk. Create an account on the website, then in Supabase open the table `profiles` and change your `role` to `admin`.

**Do you have data from the first version?** The new model gives different numbers, and old and new numbers can't be compared. Run this once:

```bash
cd backend
python -m scripts.reembed          # shows what it would do
python -m scripts.reembed --save   # saves it
```

Run [supabase/rls.sql](supabase/rls.sql) again too. The old access rules were too open: a finder could read the owner's code directly from the database.

**Where to host it:** the website runs on any Next.js host, for example Vercel with the root folder `frontend`. The server needs about 2 GB of memory for the model, so most free plans with 512 MB are too small.

## Folders

```text
prapti-ai
├── backend
│   ├── app
│   │   ├── ml              the model: compare, item type and colour, privacy
│   │   ├── routes          the API: items, matches, claims, admin
│   │   ├── services        what happens when a report comes in
│   │   ├── notifications   the four emails
│   │   └── demo            demo mode: samples and a database in memory
│   ├── scripts             update old data to the new model
│   └── tests               21 tests
├── frontend/src
│   ├── app                 one folder for each page
│   ├── components          home page parts, forms, matchboxes
│   ├── styles              plain CSS, no UI kit
│   └── lib                 calls to the API, sign-in, small helpers
├── evaluation              116 items, training, test and results
├── supabase                database tables and access rules
├── shared                  the 14 places on campus
└── docs                    API, privacy, video and screenshots
```

**Made with** Next.js 16, React 19 and plain CSS · FastAPI · PyTorch and Transformers · OpenCV (YuNet for faces, PP-OCR for text) · Supabase with pgvector · Brevo.

The API is described in [docs/api.md](docs/api.md). With the server running you can also try it at <http://localhost:8000/docs>.

## Tests

```bash
cd backend
pip install -r requirements-dev.txt
python -m pytest

cd ../frontend
npm run lint
npm run build
```

The backend tests use the real model, not a fake one. They follow the full story from report to handover, and they check the rules above: three tries, the code only for the owner, hidden ID cards, and no public photo when the privacy step fails. GitHub runs them on every push.

## What it can't do yet

- The accuracy is measured on product photos. It needs a test with real lost items from the campus.
- Demo mode is fully tested. The new version with a real Supabase project and real emails still needs a full test.
- The privacy step can miss a face that is turned away, or very small text.
- The finder's answer is saved as plain text. Only the server can read it, but it should be protected better.
- Anyone with an email address can make an account. A college would want only its own addresses.
- Reports are not deleted automatically after some months.

## Credits

- **Campus photos:** [dsce.edu.in](https://www.dsce.edu.in), AjZock ([Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Dayananda_Sagar_Institutions), CC0) and DSCAblr (Wikimedia Commons, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), made smaller).
- **Item photos:** [Amazon Berkeley Objects](https://amazon-berkeley-objects.s3.amazonaws.com/index.html), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We cut out the background or put the items on new surfaces.
- **Models:** CLIP by LAION, YuNet and PP-OCR from the [OpenCV Zoo](https://github.com/opencv/opencv_zoo).
- **Fonts:** Shrikhand and Anek, from Google Fonts. **Voice in the video:** Kokoro, an open text-to-speech model.

Prapti is a student project. It is not an official website of the college.
