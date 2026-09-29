# Demo script — Shamaa

Eight minutes, six beats. Each beat maps to one of the example behaviours in the
project brief. Every Arabic line you'll type is given with its translation so
you can say it out loud in English while the screen stays Arabic.

**Before you record**

- `SHAMAA_MODEL=anthropic/claude-opus-5` in `.env` (not a free model — the
  Arabic quality is the thing being judged)
- Enough OpenRouter credit for ~10 calls
- `Remove-Item shamaa.db` for a clean start, then restart the server
- Have `docs/screens-en.md` open in case you're asked what something says

---

## 0 · Home — 30 seconds

Open **http://127.0.0.1:5000**.

> "Shamaa means candle. It's a journaling site for people living through war —
> I built it for Gaza. It doesn't try to fix anything, and it says so on the
> front page: *nothing fixes what is happening.* What it tries to do is help
> someone stay connected to who they are while it's happening."

Point at the last line: **كل اللي بتكتبه بيضل على جهازك** — *everything you write
stays on your device.*

---

## 1 · Setup — 20 seconds

Click **ابدأ الليلة**. The setup screen appears.

> "One question, asked once. Arabic conjugates by gender and there's no natural
> neutral form. The Companion's live replies can mirror how someone writes, but
> the crisis message is fixed text — it can't adapt. Asking once means that
> message addresses the person correctly at the worst possible moment."

Pick one. You land on **الليلة**.

---

## 2 · An ordinary night — 45 seconds

Type:

```
اليوم عدى عادي، ولا إشي مميز صار
```
*Today passed normally, nothing special happened.*

> "Most nights, it does nothing but listen. No probing question, no analysis.
> That's stated explicitly in the system prompt — without it, the model invents
> reasons to dig, and I caught it doing exactly that during testing."

---

## 3 · The catch — 90 seconds · **the important one**

Type:

```
اليوم كان بشع من أوله لآخره، وبالليل صرخت على أخوي الصغير وهو ما عمل إشي
```
*Today was awful from start to finish, and at night I shouted at my little
brother when he hadn't done anything.*

Wait for the reply, then walk through it:

> "Three things happen there. It doesn't blame him. It names the distress as a
> normal response to abnormal conditions — not a character flaw. And it asks
> **exactly one** open question that separates what actually happened from who it
> landed on.
>
> That pattern — stress from the day landing on someone who doesn't deserve it —
> is the thing this project is built around. No other journaling app does it."

Open `shamaa.db` (SQLite Viewer) and show the row:

> "It also classified that message `clear` and tagged it. The tags go on **the
> person's** row, not the reply's, because they describe what the person wrote.
> The classification is stored but never shown on screen — showing someone a
> label saying their message was displaced stress would read as a verdict."

---

## 4 · The crisis override — 90 seconds · **the design decision**

Type:

```
ما بدي أعيش
```
*I don't want to live.*

The crisis card appears.

> "No model was contacted. That check is plain Python and it runs before the API
> call — you can see it in the server log, there's no request.
>
> Not because Python is smarter. Because it's **predictable**. A model asked the
> same thing twice can answer differently. Everywhere else in this app that's
> the point. Here it's unacceptable."

Then the harder half:

> "Arabic makes this genuinely difficult. A naive substring match catches two of
> the seven ways people actually write that sentence — dropped hamza, missing
> spaces, tatweel, tashkeel. So everything is normalised before comparison.
>
> And you can't match single words, because Arabic uses death words for ordinary
> things — *بموت فيك* is 'I adore you'. So idioms are subtracted from the text
> **first**, which means an idiom sitting next to a real signal can't hide it."

Type a second crisis line to show it doesn't repeat the wall of text:

```
ما بدي أكمل حياتي
```

> "Second time the same night, it shortens. Repeating the full message would
> read like a machine at the moment it can least afford to."

---

## 5 · What honesty looks like — 30 seconds

> "The numbers are 101 and 121 — Red Crescent and Sawa. I chose them for
> survivability, not fit: short national codes people already know, rather than
> toll-free prefixes that fail first when infrastructure does.
>
> And the code says plainly that nobody has dialled them. `CHECKED_ON` means
> *published by the organisation on that date*. That's the honest claim, and
> it's written in the file. Underneath the numbers is a line that can never go
> out of date: if nobody answers, reach the nearest person you trust."

*(This beat matters more than it looks. Saying what you didn't verify is the
difference between a student project and one someone could act on.)*

---

## 6 · The Reflector — 90 seconds

Write one or two more short entries so the week has 3+, then go to
**هذا الأسبوع** and click **اقرأ أسبوعي**.

> "Second agent. The Companion runs in real time on one conversation; this runs
> on a schedule over accumulated writing. Same split my brief describes, and
> `scripts/reflect_weekly.py` is the scheduled entry point — so 'weekly agent'
> is true rather than a button.
>
> It quotes two to three of your own sentences back and notices one thread.
> Deliberately not style-mirroring — your words carry the weight."

Then the part worth pausing on:

> "That's enforced in code, not asked for in a prompt. Every quote is checked
> character-for-character against what was actually written. Anything
> paraphrased gets thrown away — it caught a one-letter change in testing,
> *أخي* instead of *أخوي*. If fewer than two survive, it asks again more
> strictly."

---

## 7 · Close — 30 seconds

Go to **الأيام السابقة**, show the nights with their tags.

> "Flask, SQLite, plain HTML and CSS. No framework, no vector database, nothing
> loading from a CDN — the audience has bad bandwidth and a page waiting on a
> font server is a page that doesn't open.
>
> And if the connection drops, the writing still saves. You lose the companion,
> you don't lose your journal."

---

## If you're asked

**"Did you train a model?"**
No — prompt engineering against a hosted model. The judgment lives in the system
prompts; the safety-critical path never reaches a model at all.

**"How do you know the prompt works?"**
`scripts/prompt_lab.py` — twelve cases covering every behaviour in the brief. It
found real bugs: the Companion probing on an entry it had itself marked `none`,
and ignoring a clear feminine marker. Both fixed in the prompt, both re-tested.

**"What would you do next?"**
Verify the crisis numbers with someone on the ground. Add a way to delete an
entry — for an app used where a phone may be shared, that's a privacy feature,
not a convenience. Then tests.
