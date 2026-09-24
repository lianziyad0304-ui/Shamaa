<!-- Shamaa build plan — written 2026-09-14 from shamaa-project-brief.md -->

# Shamaa (شمعة) — Implementation Plan

## Context

`C:\Users\p8036\Desktop\final` is empty. The brief (`Desktop\shamaa-project-brief.md`) describes a single-user, Arabic-first reflective-journaling website for people living through war in Gaza, built solo in 6 days: a **Companion** agent for a nightly conversation (tags + saves entries, catches "stress landing on the wrong person", normalizes distress, hard crisis override before the LLM) and a **Reflector** agent that runs weekly over saved entries and quotes the person's own words back with one connecting thread.

This plan turns that brief into a concrete build. Decisions confirmed with you: **OpenRouter** as the LLM provider, **Arabic-first RTL** site (Companion and Reflector always reply in Arabic).

Environment facts: Python 3.14.6 + pip available; Flask / SDKs not installed yet; no API key set; not a git repo.

## Locked decisions

| Area | Decision |
|---|---|
| LLM access | OpenRouter through the official `openai` Python SDK: `OpenAI(base_url="https://openrouter.ai/api/v1", api_key=OPENROUTER_API_KEY)`. Default model `anthropic/claude-opus-5` (verified listed on OpenRouter today, supports `response_format` / `structured_outputs`); overridable with `SHAMAA_MODEL`. |
| Structured replies | Both agents return JSON via `response_format={"type":"json_schema", ...}` generated from Pydantic models, plus tolerant parsing (strip fences, find `{…}`), Pydantic validation, one retry, then a safe fallback — so a model without schema support still works. |
| Language | All page copy in Arabic, `<html lang="ar" dir="rtl">`. Agents write warm, simple Arabic with a light Palestinian colloquial feel (not stiff MSA); `dir="auto"` on user text so an English entry still renders correctly. |
| Storage | SQLite via stdlib `sqlite3`, one file `shamaa.db`, two tables (below). No ORM. |
| Frontend | Flask + Jinja templates + one hand-written CSS file. No framework, no CDN/fonts/external assets (bandwidth in Gaza is poor). ~15 lines of vanilla JS only for scroll-to-bottom and Ctrl+Enter submit. |
| Tonight page | Multi-turn chat for one "night", plain form POST → redirect (PRG). A night = local date shifted by −4h, so a 1 a.m. entry still belongs to "tonight". |
| Weekly reflection | Keyed by ISO week (Mon–Sun). Generated on demand from a button on "This Week" (demo-friendly) and by `scripts/reflect_weekly.py` for a real scheduled run (Task Scheduler / cron). Same code path. |
| Crisis override | Pure-Python keyword/phrase check (Arabic + English, normalized) runs before any LLM call. On a hit: fixed Arabic message + resource list, stored as a transcript row; the person can keep writing afterwards. Resources are hard-coded in one file and **must be verified by you** before the demo. |
| Testing | `pytest` with a fake LLM injected into the app factory (no key needed), plus `scripts/prompt_lab.py` that runs ~12 sample entries through the real Companion for prompt iteration. |
| Repo | `git init` + `.gitignore` (`.env`, `shamaa.db`, `.venv/`, `__pycache__/`). |

## Project layout

```
final/
├── app.py                      # create_app(llm=None) + routes: / , /tonight (GET/POST), /week (GET/POST), /history
├── shamaa/
│   ├── config.py               # env: OPENROUTER_API_KEY, SHAMAA_MODEL, SHAMAA_DB; loads .env (python-dotenv)
│   ├── db.py                   # init_db, add_row, rows_for_night, user_entries_between, save_reflection, get_reflection, all_nights
│   ├── llm.py                  # OpenRouterLLM.complete_json(system, messages, schema_model) -> validated model; FakeLLM for tests
│   ├── crisis.py               # normalize(), detect_crisis(text) -> bool, CRISIS_MESSAGE
│   ├── resources.py            # hard-coded crisis resources (name, number/url, note, verified_on)
│   ├── companion.py            # CompanionReply schema, SYSTEM_PROMPT, respond(llm, history, message)
│   ├── reflector.py            # WeeklyReflection schema, SYSTEM_PROMPT, reflect(llm, entries), verbatim-quote validation
│   └── nights.py               # night_key(now) / week bounds helpers
├── templates/ base.html, index.html, tonight.html, week.html, history.html
├── static/style.css
├── scripts/ smoke_llm.py, prompt_lab.py, reflect_weekly.py
├── tests/ test_crisis.py, test_db.py, test_companion.py, test_reflector.py, test_routes.py
├── requirements.txt            # flask, openai, pydantic, python-dotenv, pytest
├── .env.example  .gitignore  README.md
```

## Data model (SQLite)

```sql
entries(id, created_at TEXT, night TEXT /*YYYY-MM-DD*/, role TEXT /*user|companion|crisis*/,
        text TEXT, tags TEXT /*JSON list, user rows*/, flags TEXT /*JSON: {"pattern": "none|possible|clear"}*/)
reflections(id, week_start TEXT UNIQUE, created_at TEXT, quotes TEXT /*JSON [{night,text}]*/, thread TEXT, closing TEXT)
```

The `entries` table is the brief's `user_id, date, text, tags` with a `role` column so the Companion's replies are kept for conversation context; Reflector reads only `role='user'` rows.

## Agent design

### Companion (`shamaa/companion.py`) — one LLM call per message
Schema returned by the model:
```python
class CompanionReply(BaseModel):
    reply: str                                   # shown to the person, Arabic, 2–5 sentences
    tags: list[str]                              # 1–4 short Arabic tags for the person's message
    pattern: Literal["none", "possible", "clear"] # displaced-stress detection for THIS message
```
Prompt rules (written in the system prompt, English instructions + Arabic examples):
- Voice: warm, unhurried, never judging, never lecturing, no advice unless asked, no toxic positivity, doesn't pretend the war isn't happening. Never claims to be human or a therapist. Replies in Arabic always.
- Grounded in WHO Psychological First Aid: look / listen / link; don't pressure to talk; validate reactions as **normal responses to abnormal conditions** ("هذا رد فعل طبيعي على ضغط غير طبيعي، مش عيب فيك").
- `pattern == "clear"` (stress from the day landed on a child/sibling/spouse who didn't deserve it): the reply ends with **one** gentle question separating what happened from who they took it out on (example behavior #2). Never more than one question, never "you should".
- `pattern == "possible"` (borderline/vague): stay humble, no intervention question, leave room (example behavior #4).
- `pattern == "none"`: listen and validate (example behavior #1).
- Context sent: tonight's transcript only (user + companion rows). If a crisis message was shown earlier tonight, a one-line note is added so the Companion stays gentle and doesn't re-list resources.
- Call params: `max_tokens` 4096, OpenRouter `reasoning: {"effort": "low"}` for latency. On API error / refusal / unparseable output → fixed gentle Arabic fallback reply, no tags, `pattern="none"`; the user's entry is still saved.

### Crisis override (`shamaa/crisis.py`) — runs first, no LLM
- `normalize()`: lowercase; strip Arabic tashkeel/tatweel; unify أإآ→ا, ة→ه, ى→ي; collapse whitespace.
- Phrase lists (AR + EN) for suicidal ideation / self-harm / wanting to die / imminent harm to others, matched on normalized text (word boundaries for short English tokens so "die" ≠ "diet"). Conservative on purpose: a false positive shows resources and lets them continue; a miss is worse.
- On hit: save user row (tag `أزمة`), save a `crisis` row with `CRISIS_MESSAGE` (fixed Arabic text + resources from `resources.py`), redirect. The row stays in the transcript.
- `resources.py` ships with clearly labelled candidates I will look up during Phase 4 (leads: Palestine Red Crescent 101, GCMHP free helpline, SAWA 121, findahelpline.com as international fallback). **I'll present what I find for your confirmation before they are treated as final**; README will state the verification date.

### Reflector (`shamaa/reflector.py`) — one LLM call per week
```python
class Quote(BaseModel): night: str; text: str
class WeeklyReflection(BaseModel):
    quotes: list[Quote]      # 2–3, verbatim sentences from that week's user entries
    thread: str              # ONE light connecting observation, tentative wording, 1–3 sentences
    closing: str             # one warm line
```
- Input: that ISO week's `role='user'` entries, each prefixed with its night. Needs ≥ 2 entries, else the page shows "اكتب ليلتين أو أكثر أولًا…".
- **Verbatim guard** (pure Python, testable): each quote must be a substring of some entry after whitespace normalization; non-matching quotes are dropped; if < 2 remain, retry once with a stricter nudge; else show what survived. This is what makes "the person's own words carry the weight" true, not just prompted.
- No style-mirroring; the prompt forbids paraphrasing quotes and forbids diagnosing.
- `save_reflection` upserts by `week_start`; "This Week" renders the stored one; the button regenerates.

## Pages (Arabic, RTL, candlelight palette)

- Palette: bg `#17110c`, surface `#241a12`, amber `#f0a832`, flame `#ffd27a`, cream text `#f3e7d3`, muted `#a8917a`. System Arabic-friendly font stack (Segoe UI / Noto Naskh Arabic / Tahoma). Pure-CSS animated candle flame on the landing page (no images).
- **/** الرئيسية — what Shamaa is, why it exists (short, in Arabic), the candle, one button to "الليلة".
- **/tonight** الليلة — tonight's transcript as bubbles (user right-aligned amber, companion soft, crisis card distinct), textarea + "أرسل". Empty state invites the first line.
- **/week** هذا الأسبوع — quotes rendered as large pull-quotes with their night, the thread beneath, closing line; "اعكس هذا الأسبوع" button; not-enough-entries state.
- **/history** الأيام السابقة — nights grouped by date, user entries + tag chips (the `pattern` flag is never shown to the user — it would read as a judgment).
- Graceful states: API down → warm Arabic error banner, entry still saved; missing key → clear startup message.

## Phases (map to the brief's 6 days; Phases 1–3 can be done in one sitting)

**Phase 1 — Skeleton + first API call (Day 1)**
venv + `requirements.txt`; `.env.example` (`OPENROUTER_API_KEY`, `SHAMAA_MODEL`); `git init`; `config.py`, `llm.py` (OpenRouter client + `complete_json`), `app.py` with the four routes, `base.html` RTL shell + `style.css`; `scripts/smoke_llm.py` prints one Arabic reply. Storage + `nights.py` included here since it's small.

**Phase 2 — Companion + prompt testing (Day 2)**
`db.py` wired into `/tonight` (PRG flow); `companion.py` schema + full system prompt; `scripts/prompt_lab.py` with ~12 cases covering the six example behaviors in Arabic (ordinary day, parenting snap, sibling snap, distress needing normalizing, vague/borderline, Arabic + English input, crisis phrasing that must never reach the LLM); iterate the prompt until the lab output matches the intended behaviors. Tests: `test_db.py`, `test_companion.py` (parsing/fallback with FakeLLM), `test_routes.py`.

**Phase 3 — Reflector + This Week page (Day 3)**
`reflector.py` + verbatim guard + `test_reflector.py`; `/week` GET/POST; `scripts/reflect_weekly.py`.

**Phase 4 — Crisis override + Landing (Day 4)**
`crisis.py` + `test_crisis.py` (AR/EN hits, normalization, non-hits like "died laughing"/"deadline"); `resources.py` + `CRISIS_MESSAGE`; wire into `/tonight` before the LLM; look up resources (WebSearch) and hand you the list to verify; landing copy + candle CSS.

**Phase 5 — History + polish (Day 5)**
`/history`; responsive pass (phone width, RTL edge cases); empty/error states; inline SVG candle favicon; final Arabic copy read-through.

**Phase 6 — End-to-end + docs (Day 6)**
Full run with a real key through all six example behaviors; `README.md` (setup, `.env`, run, architecture, the two agents, crisis-override design + resource verification date, limits/ethics); short demo script for the recording; `pytest` green.

## Verification

- `python -m pytest` — no key required (FakeLLM).
- `python scripts/smoke_llm.py` — proves the OpenRouter key + model work.
- `python scripts/prompt_lab.py` — prints reply / tags / pattern per sample case; compare against the six intended behaviors.
- `flask --app app run` (I'll launch it with the Browser pane, mobile + desktop widths, RTL) and walk: landing → write 3 nights (ordinary, parenting snap, borderline) → crisis phrase (resources shown, nothing sent to the LLM — confirmed by logging) → "This Week" reflection with verbatim quotes → History.
- `python scripts/reflect_weekly.py` — creates/updates the current week's reflection from the CLI.

## Things I still need from you (not blocking the start)

1. An OpenRouter key pasted into `.env` (needed from Phase 1's smoke test onward; everything else runs on the FakeLLM).
2. Confirmation of the crisis resources once I present the researched list (Phase 4).
3. Optional: your preferred Arabic name/tagline wording if you have one in mind — otherwise I'll draft it.
