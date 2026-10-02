# Shamaa — every screen in English

> **Capturing screenshots.** `docs/make-demo-data.py` starts the app on port
> 5001 against a throwaway database seeded with realistic entries, so the real
> `shamaa.db` is never touched and no API calls are made. Run it, open
> http://127.0.0.1:5001, and capture with Win+Shift+S at a phone-width window.

---

## What each screen looks like

The whole site is one stylesheet — no framework, no web fonts, nothing loaded
from outside. Right-to-left throughout, with `dir="auto"` on anything the
person wrote so an English entry still renders correctly inside an Arabic page.

**Home** — the nav, then a CSS candle (no image file) with a flame that
flickers, unless the viewer's system asks for reduced motion. The name in the
light colour, three short paragraphs, and one link onward. Nothing else.

**Tonight** — the night's conversation, oldest first. The person's own entries
sit in a raised card with a bright edge on the start side. The Companion's
replies have no card at all: plain text, set back from the opposite margin, so
the two voices are told apart by *position and weight* rather than by colour.
The crisis card is the one place a warm red appears anywhere in the site — the
only element with a full border, so it reads as different in peripheral vision
before a word is read. Then the writing box and one button.

**This Week** — the week's range and how many nights were written, then the
quotes as large pull-quotes in the light colour, each with its date beneath in
small muted text. The connecting thread and the closing line follow in ordinary
body text, so the person's own words stay the largest thing on the page. Below
that, a button to regenerate.

**Past Days** — nights newest first, each date as a small muted heading with
that night's entries under it, tags as rounded chips. The Companion's replies
are not shown here; this page is the person's own record.

Layout caps line length at 40rem — longer lines are tiring — and at phone width
everything drops to full-width with tighter spacing. Arabic runs at line-height
1.85 throughout, noticeably looser than a Latin default, because the script
needs the vertical room.

---

Shamaa's interface is Arabic, written for people in Gaza. This file translates
every visible string so a reader who does not read Arabic can follow the app
screen by screen.

Translations are literal where that helps understanding, and looser where the
Arabic is colloquial Palestinian and a word-for-word rendering would mislead.
Notes flag places where the English loses something.

---

## Navigation (on every page)

| Arabic | English |
|---|---|
| شمعة | Shamaa — "candle" |
| الرئيسية | Home |
| الليلة | Tonight |
| هذا الأسبوع | This Week |
| الأيام السابقة | Past Days |

---

## `/` — Home

| Arabic | English |
|---|---|
| مساحة تكتب فيها ليلتك، بهدوء، بدون ما حدا يحكم عليك. | A space to write your night into, quietly, without anyone judging you. |
| شمعة مش برنامج بيصلّح الوضع — ما في إشي بيصلّح اللي صاير. | Shamaa is not a program that fixes the situation — nothing fixes what is happening. |
| بس لما يكون الضغط طويل، بينسى الواحد مين هو، وكيف بيحب يعامل أقرب الناس إله. | But when pressure lasts a long time, a person forgets who they are, and how they want to treat the people closest to them. |
| هون بتكتب، وبنقرأ سوا كل أسبوع شو كنت عم بتحكي. | Here you write, and each week we read together what you have been saying. |
| اللي بتكتبه بينحفظ على جهازك. وعشان شمعة ترد عليك، بينبعت كمان لخدمة ذكاء اصطناعي برّا الجهاز. | What you write is saved on your own device. To answer you, it is also sent to an AI service outside it. |
| ابدأ الليلة ← | Start tonight → |

---

## `/setup` — asked once, before the first night

| Arabic | English |
|---|---|
| قبل ما نبدأ | Before we start |
| سؤال واحد بس، عشان أحكي معك بالشكل الصح. بتقدر تغيّره بعدين. | Just one question, so I speak to you the right way. You can change it later. |
| أنثى · ذكر | Female · Male |
| يلّا نبدأ | Let's begin |

**Why this screen exists.** Arabic conjugates verbs and pronouns by gender, and
there is no natural neutral form in speech. The Companion's live replies can
mirror how the person writes about themselves, but the crisis message is fixed
text that cannot adapt. Asking once means that message can address the person
correctly at the worst possible moment. See `shamaa/crisis.py` → `CRISIS_MESSAGES`.

---

## `/tonight` — the nightly conversation

| Arabic | English |
|---|---|
| الليلة | Tonight |
| أنت | You — label on the person's own entries |
| شمعة | Shamaa — label on the Companion's replies |
| وقفة | *A pause* — label on the crisis card. Deliberately not "warning" or "alert" |
| ما في شي مكتوب لهلّق. ابدأ بأي جملة — ولا لازم تكون مرتّبة. | Nothing written yet. Start with any sentence — it doesn't have to be tidy. |
| كيف كان يومك؟ | How was your day? — the placeholder in the writing box |
| أرسل | Send |

### The Companion's fallback, when the API cannot be reached

Masculine and feminine versions exist; the feminine reads:

> ما قدرت أرد عليكِ هلّق — يمكن النت ضعيف أو في مشكلة بسيطة عندي. بس كل اللي كتبتيه محفوظ، وأنا هون لما ترجعي.

> I couldn't answer you just now — maybe the connection is weak, or something
> small is wrong on my side. But everything you wrote is saved, and I'm here
> when you come back.

This is what appears instead of an error page when there is no internet, no API
credit, or the provider fails. The entry is saved either way.

---

## The crisis message

Shown when `detect_crisis()` matches — **before** any model is contacted. Fixed
text; the model is never asked to produce it. The feminine version:

> اللي كتبتيه هون تقيل، وما بدي أمرّ عنه بخفّة.
>
> في ناس كتير مرّوا بهاد الإحساس بالضبط، وما ضلّوا فيه — بس ولا واحد فيهم طلع منه لحاله.
>
> مين أقرب إنسان تقدري تبعتيله خبر هلّق؟ أهلك، صاحبتك، جارتك. والأفضل ما تضلّي لحالك هالليلة.
>
> أنا تطبيق — مش قادر أكون هاد الإنسان. بس هدول جهات فيها ناس حقيقيين:
>
> — الهلال الأحمر الفلسطيني: 101 — طوارئ وإسعاف
> — مؤسسة سوا: 121 — دعم نفسي، مجاني، 24 ساعة، بيشتغل بغزة والضفة
> — وإذا ما حدا رد، الأفضل الوصول لأقرب حدا محلّ ثقة، أو لأقرب طاقم طبي أو نقطة إسعاف قريبة.
>
> كل اللي كتبتيه محفوظ، والمساحة ضايلة مفتوحة.

**English:**

> What you wrote here is heavy, and I don't want to pass over it lightly.
>
> Many people have felt exactly this, and did not stay in it — but not one of
> them got out of it alone.
>
> Who is the closest person you could get word to right now? Your family, a
> friend, a neighbour. And if you can, better not to stay alone tonight.
>
> I am an app — I can't be that person. But these are places with real people in them:
>
> — Palestine Red Crescent: 101 — emergency and ambulance
> — Sawa: 121 — psychological support, free, 24 hours, works in Gaza and the West Bank
> — And if nobody answers, better to reach the nearest person you trust, or the
>   nearest medical team or aid point.
>
> Everything you wrote is saved, and the space stays open.

### If the crisis path fires a second time the same night

> أنا لسا هون، والأرقام فوق ما راحت.
> مش لازم ينكتب شي معيّن. المساحة مفتوحة.

> I'm still here, and the numbers above haven't gone anywhere.
> Nothing in particular has to be written. The space is open.

Repeating the full message would read like a machine at the moment it can least
afford to.

---

## `/week` — the Reflector

| Arabic | English |
|---|---|
| هذا الأسبوع | This Week |
| من … لـ … — ٣ ليالي مكتوبة | From … to … — 3 nights written |
| اقرأ أسبوعي | Read my week |
| اعكس الأسبوع من جديد | Reflect on the week again |
| لسا ما في كفاية كلام لهالأسبوع. اكتب ليلتين أو أكتر، وبنرجع نقرأهم سوا. | Not enough written this week yet. Write two nights or more, and we'll read them together. |
| اكتب الليلة | Write tonight |

The quotes shown on this page are the person's **own sentences**, checked
character-for-character against what they wrote. See `keep_verbatim()` in
`shamaa/reflector.py`.

---

## `/history` — Past Days

| Arabic | English |
|---|---|
| الأيام السابقة | Past Days |
| ما في ليالي محفوظة لهلّق. | No nights saved yet. |

Dates render in Arabic — `الاثنين ٢٨ سبتمبر` is "Monday 28 September"
(`arabic_date` in `shamaa/nights.py`).

Each entry shows its tags, which the Companion produced. The `pattern`
classification is stored but **never displayed** — showing someone a label that
says their message was "clear" displaced stress would read as a verdict on them.

---

## Companion replies — a real example

The person wrote:

> اليوم كان يوم تعبان، صرخت على أخوي الصغير بدون سبب
>
> *Today was an exhausting day, I shouted at my little brother for no reason*

Shamaa answered:

> يوم تعبان فعلًا، وباين إنه تقل عليك كثير. الصراخ اللي طلع منك مش دليل إنك سيء،
> هو دليل إنك محمّل أكثر من طاقتك، وهاد رد طبيعي جدًا على وضع مش طبيعي أبدًا.
>
> بسألك سؤال واحد بهدوء: قبل ما تصرخ عليه، شو كان صاير فعليًا بيومك؟

> A tiring day, really, and it looks like it weighed on you a lot. The shouting
> that came out of you isn't proof you're bad — it's proof you're carrying more
> than you can hold, and that is a completely normal response to a situation
> that is not normal at all.
>
> Let me ask one thing, gently: before you shouted at him, what was actually
> happening in your day?

`pattern: clear` · `tags: ['تعب', 'غضب', 'ضغط يومي', 'علاقات عائلية', 'تفريغ على الأقرب']`
(exhaustion · anger · daily pressure · family relationships · unloading on the closest person)

Three things happen in that reply, and all three are in the system prompt:
it refuses to blame, it names the distress as a normal response to abnormal
conditions, and it asks **exactly one** open question separating what happened
from who it landed on.
