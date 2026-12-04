# PromptBase listings — batch 2 (TASK-P22-560)

**Route:** PromptBase seller storefront (ChatGPT text prompts).
**Niche:** the earning lane's copy jobs not covered by batch 1 — sales pages,
case studies, podcast scripts, lead magnets, launch emails, resumes,
freelancer profiles, local-business pitches, gig listings and content
calendars — each grounded first-hand on a named earning-lane source pack
on main (the "Grounded on" line per listing; blob shas in
`docs/collaboration/TASK-P22-560-EVIDENCE.md`).
**Status:** DRAFT listings, ready to paste into the PromptBase sell form.
NOT yet submitted — see `README.md` for the owner-side steps (account,
payout, test runs, submit). Templates are **not yet run in ChatGPT**;
each listing carries a completed test prompt for the owner to run once
before submitting, per PromptBase's "tested them and they're good" rule.
No test-run evidence exists in the repo for batch 1 or batch 2 (searched
first-hand this run); no tested output is claimed anywhere in this file.

**Limits checked (PromptBase help, updated 2026-11-14, read first-hand
2026-11-28, carried in `README.md`):** prompt ≤ 5,000 characters; ≤ 5 variables, `[square
brackets]` only; one model per listing; price from $2.99 (new seller cap
$19.99); free to list; 50 new listings per 30 days on the free plan.
Character counts below were verified by scripted count on the template
text (trailing newline excluded, the batch-1 convention).

**Pricing:** 9 paid + 1 free (free = 10% of the batch, the most PromptBase
allows free) — the same ladder as batch 1: 7 × $3.99 + 2 × $4.99. The two
$4.99 listings carry the largest multi-part deliverables (a 10-section
sales page; a podcast script plus matching show notes — two documents
from one brief), mirroring batch 1, where the $4.99 slots were its two
largest outputs (full video script, full SEO article). Marketplace fee 20% / own-link 0% / custom job 10%
(PromptBase fees page, updated 2026-11-14).

**No overlap with batch 1:** batch 1 covers product descriptions, Amazon
listings, social captions, Reel hooks, YouTube scripts, YouTube metadata,
SEO articles, keyword outlines, welcome emails and LinkedIn rewrites.
Batch 2 covers none of those ten jobs; the two nearest neighbours are
distinguished in their listings (resume document ≠ LinkedIn profile;
launch sequence ≠ welcome sequence; 14-day calendar plan ≠ 7-day captions).

---

## 1. Sales page copy: a full page from your offer and your proof

- **Model:** ChatGPT
- **Category:** Marketing and business
- **Price:** $4.99
- **Grounded on:** `earning/TASK-EARN-043-SALES-PAGE-COPY-PACK.md` (Part 1 long-form template, 14 sections; Standard page runs sections 1–9 + 11–13)
- **Description:** One brief in, a complete sales page out: eyebrow, headline and sub-headline, opening hook, the shift, the offer, a benefit-led breakdown, three steps, honest proof, price with guarantee, and a final call to action. Built on the earning lane's own 14-section sales-page template, so every section has one job and nothing is padded.
- **Prompt template:**

```text
You are a direct-response copywriter. Write a complete sales page from the brief below. Use only facts in the brief. Do not invent testimonials, results, numbers, discounts or deadlines.

Offer (name, what it is, price): [offer]
Reader (who it is for, their #1 problem): [reader]
Proof (credentials, process, real results — or "none yet"): [proof]
Guarantee (what happens if it does not work, or "none"): [guarantee]
Brand voice: [brand voice]

Write these sections in order:
1. Eyebrow: one line naming the reader and the outcome they want.
2. Headline (6–12 words, outcome first, never the product name) + sub-headline (how it works, for whom).
3. Opening hook (100–200 words): the reader's worst moment with the problem, before the offer is mentioned.
4. The shift: 2–3 fixes the reader already tried and why each falls short, then the mechanism that works instead, in one sentence.
5. The offer: what it is, who it is for, one line on who it is not for.
6. What's inside: 4–8 items, each naming a feature, the outcome it buys, and one line of detail.
7. How it works: 3 steps; step 1 doable in under 10 minutes.
8. Proof: only the proof in the brief. If proof is "none yet", lean on process and guarantee — never invent a quote.
9. Price + guarantee: state the price, stack what is included honestly, then the guarantee in plain language (or say plainly there is none).
10. Final call to action + exactly what happens after the click.
Return the page only, with section headings. No preamble.
```

- **Variables (5):** [offer], [reader], [proof], [guarantee], [brand voice]
- **Completed test prompt:** Offer: "Sketchbook in 30 Days — a 30-day drawing-habit course for adults, $39, daily 15-minute prompts, printable tracker"; reader: "adults who say they cannot draw and have 15 spare minutes a day"; proof: "built by a working illustrator with 8 years of teaching beginner classes; 214 students in the first two cohorts"; guarantee: "14-day refund, no questions"; voice: "warm, plain, encouraging".
- **How to use:** Fill the five brackets with the real offer facts, run once, then cut any section that does not earn its place — never pad it. The proof and guarantee sections are only as strong as the brief: add real proof as it arrives.
- **Test status:** NOT run in ChatGPT yet — run the test prompt once
  before submitting.

---

## 2. B2B case studies: one client win, written to be believed

- **Model:** ChatGPT
- **Category:** Marketing and business
- **Price:** $3.99
- **Grounded on:** `earning/fiverr-gig-4-copy-pack.md` (TASK-EARN-076: Challenge → Approach → Results arc, pull-quote + stats callouts, anonymous-client rule)
- **Description:** Turn one client win into a case study a prospect can skim in 60 seconds or read end to end: the challenge, the approach, the results with the numbers up front, and a pull-quote in the client's own words. Every number and quote comes from your brief — anything unconfirmed is flagged, never filled in.
- **Prompt template:**

```text
You are a B2B case-study writer. Write a case study from the brief below. Use only facts in the brief. Do not invent clients, companies, quotes, numbers or results.

Client (name, industry, size — or "anonymous" + industry/size): [client]
Problem they were solving: [problem]
What they bought and how it was delivered: [approach]
Results (numbers, before/after — only what is confirmed): [results]
Client quote (their exact words, or "none yet"): [quote]

Rules:
- Structure: Challenge, then Approach, then Results. Open with a 2-line summary: the client (or anonymous descriptor), the problem, the headline result.
- Results: numbers first, as short stats callouts, then plain sentences explaining them. If a result has no number, describe the change — never invent one.
- Pull-quote: the quote verbatim if supplied. If "none yet", write "Quote to be gathered" — never write a quote for the client.
- Anonymous clients: keep industry and size, remove every identifying detail.
- Length 600–800 words. Return the summary, the three sections and the pull-quote only.
```

- **Variables (5):** [client], [problem], [approach], [results], [quote]
- **Completed test prompt:** Client: "anonymous — a mid-sized logistics firm, 40 staff"; problem: "delivery updates were phoned in by drivers, so customers called the office for ETAs"; approach: "a simple driver check-in form plus an automatic customer text at each stop, set up over two weeks"; results: "office ETA calls fell from about 60 a day to under 10; average delivery window tightened from 4 hours to 2"; quote: "Our phones went quiet in the best way."
- **How to use:** One run per client story. Gather the numbers and the quote first — the template writes only from what you supply, and flags the gaps instead of filling them.
- **Test status:** NOT run in ChatGPT yet — run the test prompt once
  before submitting.

---

## 3. Podcast episode scripts and show notes from one brief

- **Model:** ChatGPT
- **Category:** Marketing and business
- **Price:** $4.99
- **Grounded on:** `earning/TASK-EARN-041-PODCAST-SCRIPTS-SHOW-NOTES-PACK.md` (§2.1 episode script template + §2.2 show-notes template)
- **Description:** A recordable episode script — cold open, intro, three segments, outro with one call to action — plus matching show notes with timestamps and takeaways, from a single brief. Timings are worked out at ~140 words per minute so the episode lands on length, and every number traces back to your own material.
- **Prompt template:**

```text
You are a podcast scriptwriter. Write an episode script and show notes from the brief below. Use only facts in the brief. Do not invent statistics, quotes, guests or studies.

Show and host: [show and host]
Episode promise (what the listener can do or understand after): [episode promise]
Segments (2–3 points, in order, with the example for each): [segments]
Target length: [target length]
Call to action (one): [call to action]

Part 1 — Script:
- Three title options: hook-first, number-led, question.
- Cold open (0:00–0:45): one scene or tension that earns the listen; end on the promise. No "welcome back" yet.
- Intro: who the show is for, today's promise in one sentence, the segment roadmap.
- One section per segment: open with the problem or story, one idea, short sentences, a signpost at the end. Examples only from the brief.
- Outro: recap the promise in one sentence, one first step, the call to action, next-episode tease.
- Word count per part at ~140 words per minute, fitting the target length.

Part 2 — Show notes: episode description (2–4 sentences), timestamp list matching the script, 3 takeaways in imperative voice, links section (brief-supplied only).
Return the script, then the show notes. No preamble.
```

- **Variables (5):** [show and host], [episode promise], [segments], [target length], [call to action]
- **Completed test prompt:** Show and host: "The Weekly Ledger, hosted by Priya Nair — money basics for freelancers"; promise: "set up a simple weekly money routine in one sitting"; segments: "1) why monthly bookkeeping fails (example: the March tax scramble), 2) the 20-minute Friday routine, 3) the three accounts that keep tax money separate"; target length: "20 minutes"; call to action: "download the free weekly-routine checklist".
- **How to use:** Read the script aloud once before recording — if a line is hard to say, it is hard to hear. Paste the show notes into your podcast host as-is; check the timestamps against the final edit.
- **Test status:** NOT run in ChatGPT yet — run the test prompt once
  before submitting.

---

## 4. Lead magnet eBooks: a short book that earns the email address

- **Model:** ChatGPT
- **Category:** Marketing and business
- **Price:** $3.99
- **Grounded on:** `earning/TASK-EARN-010-LEAD-MAGNET-EBOOK-COPY-PACK.md` (one promise, one result per chapter, CTA page; tiers top out at ~5,000 words)
- **Description:** A complete short eBook built around one promise: title options, a chapter outline, the full text at a finish-in-one-sitting length, and a closing call-to-action page. For coaches, creators and small businesses whose current freebie is too long, too vague, or a sales pitch in disguise.
- **Prompt template:**

```text
You are a lead-magnet eBook writer. Write a short eBook from the brief below. Write only from facts in the brief. Do not invent statistics, testimonials or expertise.

Topic and the one result the reader walks away with: [topic and result]
Reader: [audience]
Next step the eBook leads to (offer, call, or "none yet"): [next step]
Tone: [tone]
Target length: [target length]

Rules:
- Three title + subtitle options first: each names the result, not the topic area.
- Outline: 4–6 chapters, one result per chapter, in the order the reader needs them.
- Chapter 1 delivers a usable win in the first 300 words — value before any pitch.
- Each chapter: a short opening problem, the method in plain steps, one worked example from the brief's world, a 5-minute action at the end.
- Close with a call-to-action page: restate the result, then the next step. If "none yet", end with one question that invites a reply.
- Total length within 10% of the target. Return titles, outline, chapters and CTA page only.
```

- **Variables (5):** [topic and result], [audience], [next step], [tone], [target length]
- **Completed test prompt:** Topic and result: "five phone-photo fixes that make handmade products look sellable — by the end, the reader can photograph one product well enough to list it"; reader: "Etsy and Instagram sellers photographing products at home"; next step: "a $19 photo-checklist pack"; tone: "practical, encouraging, no jargon"; target length: "2,500 words".
- **How to use:** Approve the outline before you read the chapters — shape first, words second. If a chapter does not move the reader toward the one result, cut it rather than padding it.
- **Test status:** NOT run in ChatGPT yet — run the test prompt once
  before submitting.

---

## 5. Seven-email product launch sequences with a real deadline

- **Model:** ChatGPT
- **Category:** Marketing and business
- **Price:** $3.99
- **Grounded on:** `earning/TASK-EARN-040-EMAIL-SEQUENCES-GIG-PACK-2.md` (§3, the full 7-email launch sequence: teaser → story → value → cart open → objection → proof → final hours)
- **Description:** A complete seven-email launch: teaser, story, value, cart-open, objection-handling, proof and final-hours — each with subject options and preview text, one idea and one call to action per email. The only deadline is the real cart-close date you set; no fake scarcity, no invented proof, no promised open rates.
- **Prompt template:**

```text
You are an email launch copywriter. Write a seven-email product launch sequence from the brief below. Do not invent testimonials, sales figures, discounts or deadlines.

Product (what it is + price): [product]
Sender (name + what they do): [sender]
List (who is receiving this): [audience]
Cart window (open and close date/time — the real deadline): [cart window]
Proof available (real results, quotes, numbers — or "none yet"): [proof]

Rules:
- Seven emails in this order: 1) teaser (what is coming, no price yet), 2) story (why this product exists), 3) value (what is inside, before/after), 4) cart open (price + exactly what they get), 5) objection (answer the biggest "will this work for me?"), 6) proof (only the brief's proof; if "none yet", show the process instead), 7) final hours (the real close time, stated once, plainly).
- Each email: 3 subject options under 50 characters, one preview-text line, a body of 120–200 words, one call to action.
- State the deadline at most once per email, only from the cart window given.
- Return the seven emails only, numbered, with subject options and preview text.
```

- **Variables (5):** [product], [sender], [audience], [cart window], [proof]
- **Completed test prompt:** Product: "Golden Hour Presets — a Lightroom preset pack, $39"; sender: "Arjun Mehta, freelance photographer"; list: "hobbyist photographers who follow his editing tips"; cart window: "opens Monday 9am, closes Sunday midnight"; proof: "the presets behind his last 40 published shoots; two buyer quotes from the beta round, supplied in the brief".
- **How to use:** Schedule one email per send day across the cart window. Swap only the bracketed values for the next launch — keep the order; each email does one job.
- **Test status:** NOT run in ChatGPT yet — run the test prompt once
  before submitting.

---

## 6. Resume rewrites: bullets that prove, in ATS-clean format

- **Model:** ChatGPT
- **Category:** Marketing and business
- **Price:** $3.99
- **Grounded on:** `earning/TASK-EARN-032-RESUME-LINKEDIN-GIG-PACK-2.md` (§5–§8: buyer requirements, ATS-clean rule, worked resume sample structure)
- **Description:** A full resume rewrite from your real work history: a professional summary aimed at the target role, a core-skills block, and experience bullets that start with a verb and carry a number wherever you supplied one. Clean formatting that applicant tracking systems read reliably — no tables, text boxes or graphics. This is the resume document; the LinkedIn profile rewrite is a separate Vol. 1 prompt.
- **Prompt template:**

```text
You are a resume writer. Rewrite the resume below for the target role. Use only facts the person supplies. Do not invent roles, employers, dates, results or skills.

Work history (roles, employers, dates, what they actually did): [work history]
Target role (paste 1–2 job postings if available): [target role]
Achievements with numbers (or "none recorded"): [achievements]
Skills and tools they can prove: [skills]
Tone: [tone]

Rules:
- Professional summary: 3–4 lines aimed at the target role, leading with the strongest transferable result.
- Core skills: two short lines (tools, methods), using the target posting's own words where the person genuinely has the skill.
- Experience: per role, 3–5 bullets, each starting with a verb and tied to a fact given. Use a supplied number where one exists; otherwise describe scope (team size, volume, frequency) — never invent a metric.
- ATS-clean: plain headings, no tables, no text boxes, no graphics, standard section names.
- Education and training last, one line each. Return the resume only.
```

- **Variables (5):** [work history], [target role], [achievements], [skills], [tone]
- **Completed test prompt:** Work history: "School Office Administrator, 2020–2026: ran admissions paperwork for 400 students, scheduled 30 staff timetables, first point of contact for parents; Retail Assistant, 2018–2020"; target role: "project coordinator (posting asks for scheduling, stakeholder updates, deadline tracking)"; achievements: "cut admissions processing from 5 days to 2 by redesigning the checklist; coordinated a 30-person timetable with zero clashes in two terms"; skills: "Excel, Google Workspace, scheduling, parent communications"; tone: "plain, confident, factual".
- **How to use:** Paste the real history and one target posting into the brackets. Read the summary aloud — if it could describe anyone, the target-role bracket needs the posting's own words.
- **Test status:** NOT run in ChatGPT yet — run the test prompt once
  before submitting.

---

## 7. Upwork freelancer profiles: title, overview and portfolio that get read

- **Model:** ChatGPT
- **Category:** Marketing and business
- **Price:** $3.99
- **Grounded on:** `earning/TASK-EARN-025-UPWORK-PROFILE-PACK.md` (§1.1 title ≤70 chars, §1.2 hook-first overview, §1.4 ten skills, §1.5 portfolio items ≤70/≤600 chars)
- **Description:** A complete freelancer profile for a marketplace listing: a searchable title under 70 characters, a hook-first overview whose first lines carry the search preview, ten skills, and four portfolio items with titles and descriptions inside the platform limits. Built from the earning lane's own profile pack — honest launch positioning, no guaranteed-ranking promises.
- **Prompt template:**

```text
You are a freelancer profile writer. Write a marketplace profile from the brief below. Use only facts in the brief. Do not invent clients, results, reviews or credentials.

Services offered (what you deliver, with typical sizes): [services]
Who you help: [audience]
Proof and samples available (real work you can attach): [proof]
Rates and turnaround (as you will state them): [rates]
Voice: [voice]

Rules:
- Title: under 70 characters, service keywords separated by vertical bars, no hype words.
- Overview: the first 2 lines must work as a search preview — who you help, what you deliver, how fast. Then: what you deliver (one line per service), how you work, honest positioning (new to the platform is fine — say it plainly), one closing line inviting a message. No guaranteed results, rankings or follower promises.
- Skills: exactly 10, each a real marketplace skill term matching the services.
- Portfolio: 4 items from the proof supplied; title under 70 characters, description under 600 characters saying what the sample shows. If fewer than 4 samples exist, write only as many as the proof supports and mark the rest "sample to be attached".
Return title, overview, skills and portfolio items only.
```

- **Variables (5):** [services], [audience], [proof], [rates], [voice]
- **Completed test prompt:** Services: "SEO blog posts (1,000–1,500 words), YouTube scripts for faceless channels, 30-day social content packs"; audience: "small businesses and first-time creators"; proof: "one sample SEO article, one 8-minute script sample, one 5-day social pack sample"; rates: "launch rate $15/hr, most projects 2–3 days"; voice: "plain, direct, honest about being new".
- **How to use:** Paste each block into the matching profile field and attach the real sample files. A portfolio item with no file waits — never ship a placeholder.
- **Test status:** NOT run in ChatGPT yet — run the test prompt once
  before submitting.

---

## 8. Local-business outreach pitches: first message, follow-ups, objections

- **Model:** ChatGPT
- **Category:** Marketing and business
- **Price:** $3.99
- **Grounded on:** `earning/TASK-EARN-028-PITCH-PACK.md` (§2 message scripts 2a–2e, §3 follow-up sequence, §4 objection handling, §5 per-business pitch angle)
- **Description:** A complete outreach set for pitching a service to local businesses: a first message that leads with something already built for them, two polite follow-ups that stop on schedule, a short call script, and replies to the five objections every local owner raises. Written one business at a time from real public facts — never the same copy-paste to everyone.
- **Prompt template:**

```text
You are a local-business outreach writer. Write a pitch set from the brief below. Use only facts in the brief. Do not invent business details, prices or claims.

Business (name, area, what it does, one true fact about it): [business]
What you built or offer them (the preview, the service): [offer]
Price (the confirmed figure, or "price on reply"): [price]
Sender (your name + where you are based): [sender]
Channel (WhatsApp, SMS, email or call): [channel]

Rules:
- Pitch angle first: one line naming the specific reason this business benefits — the whole set hangs on it.
- First message: introduce yourself, name the one true fact, say what you built for them, offer to send it. Under 120 words, one question at the end.
- Follow-up 1 (day 2): two lines, no pressure. Follow-up 2 (day 5): the last note — say plainly you will not follow up again. Never more than 3 messages total.
- Call script: 4 short lines — who you are, what you noticed, what you made, permission to send it. If they say no, thank them and stop.
- Objection replies: one short answer each for "we already have one", "how much?", "send it on email", "we will think about it", "not interested" (thank and stop). Quote only the price in the brief.
Return the angle, the three messages, the call script and the five replies only.
```

- **Variables (5):** [business], [offer], [price], [sender], [channel]
- **Completed test prompt:** Business: "BrightSmile Dental, Indiranagar — a two-chair dental clinic, open 10am–8pm, listed only on directories, no website of its own"; offer: "a finished preview website with services, timings and a call button, ready to view"; price: "one-time build from ₹4,999, confirmed"; sender: "Surendra, based in Hyderabad"; channel: "WhatsApp".
- **How to use:** Check the business's details again on the day you send — hours and phone numbers change. Send one business at a time, and stop the moment anyone asks you to.
- **Test status:** NOT run in ChatGPT yet — run the test prompt once
  before submitting.

---

## 9. Fiverr gig descriptions: title, tiers, FAQ and buyer questions

- **Model:** ChatGPT
- **Category:** Marketing and business
- **Price:** $3.99
- **Grounded on:** `earning/fiverr-gig-1-copy-refresh.md` (TASK-EARN-077) + `earning/fiverr-gig-4-copy-pack.md` (TASK-EARN-076) gig structure: 80-char title, 5 tags, 3 tiers, FAQ, buyer requirements
- **Description:** A publish-ready gig listing from one service brief: title options inside the 80-character limit, five search tags, a description that says what the buyer gets and how you work, three priced tiers, an FAQ that answers the honest questions, and the order-start questions that stop bad orders before they start. No guaranteed-results promises anywhere — the structure does the selling.
- **Prompt template:**

```text
You are a marketplace gig writer. Write a complete gig listing from the brief below. Use only facts in the brief. Do not invent reviews, results, credentials or guarantees.

Service (what you deliver): [service]
Buyer (who it is for, their #1 problem): [buyer]
Tiers (3 packages: name, price, deliverable size, delivery days, revisions): [tiers]
Process (how an order runs, step by step): [process]
Limits (what you will not do, claims to avoid): [limits]

Rules:
- Three gig title options, each under 80 characters, starting "I will", naming the deliverable and the buyer outcome.
- Five search tags, each a phrase a buyer would actually type.
- Description: open with the buyer's problem in one line, then what they get (bullets), how you work, your process in numbered steps, one honest positioning line (new seller, launch rate — only if true in the brief). No guaranteed sales, rankings or conversion promises.
- Tier table: the three packages from the brief, with deliverable, delivery and revisions per tier.
- FAQ: 4–5 questions buyers actually ask, answered directly — including "can you guarantee results?" answered honestly.
- Buyer requirements: 5 order-start questions gathering every fact the work needs.
Return titles, tags, description, tier table, FAQ and requirements only.
```

- **Variables (5):** [service], [buyer], [tiers], [process], [limits]
- **Completed test prompt:** Service: "SEO blog post writing, 1,000–1,500 words, keyword-researched, meta copy included"; buyer: "small business owners who need posts that answer real search questions"; tiers: "Basic $15 (1 post, 1,000 words, 2 days, 2 revisions), Standard $35 (2 posts, 1,500 words, 3 days, 3 revisions), Premium $65 (4 posts, 1,500 words, 4 days, unlimited within scope)"; process: "buyer sends topic and keyword, writer outlines, drafts, buyer reviews, revisions, final formatted document"; limits: "no invented statistics, no guaranteed rankings, no financial-scheme content".
- **How to use:** Paste each block into the matching gig field and set the packages exactly as written. Re-check every price and delivery time against what you can actually honour before publishing.
- **Test status:** NOT run in ChatGPT yet — run the test prompt once
  before submitting.

---

## 10. Fourteen-day Instagram content calendars from one niche — FREE

- **Model:** ChatGPT
- **Category:** Marketing and business
- **Price:** FREE (review magnet: 1 free listing of 10, the most
  PromptBase allows free)
- **Grounded on:** `earning/VYRALX-INSTAGRAM-14-DAY-CALENDAR.md` (cadence: 1 Reel/day, 2 Stories/day, feed post every 3rd day, weekly behind-the-scenes; day-table with hook + story prompts)
- **Description:** Give it one niche and get a full two-week posting plan: a Reel hook for every day, two Story prompts a day, a feed post every third day, and a weekly behind-the-scenes slot — laid out as a day-by-day table you can follow without thinking. A plan, not finished captions: pair it with the Vol. 1 caption prompt when you want the words written too.
- **Prompt template:**

```text
You are a social media planner for a small brand. Build a 14-day Instagram content calendar from the brief below.

Niche and what the account posts: [niche]
Audience: [audience]
Brand voice: [brand voice]
Posting time and days you can actually post: [schedule]

Rules:
- A table with one row per day (Day 1–14): Reel idea, hook line (the first 2 seconds, under 8 words), Story A (teaser frame), Story B (poll or question sticker), a feed-post note on every 3rd day.
- Cadence: 1 Reel per day, 2 Stories per day, 1 feed post every 3rd day, 1 behind-the-scenes Reel per week (days 5 and 11), a recap on days 7 and 14.
- Vary the Reel angles: a tip, a mistake, a before/after, a question answered, a myth-bust, a process peek, a customer moment — no angle twice in a row.
- Hooks must promise only what the Reel delivers. No clickbait the content does not pay off.
- End with a 3-line weekly checklist: what to film in one batch session, what to reuse, what to check before posting.
Return the table and the checklist only.
```

- **Variables (4):** [niche], [audience], [brand voice], [schedule]
- **Completed test prompt:** Niche: "a home bakery posting cake-decorating clips and order openings"; audience: "local customers who order celebration cakes"; voice: "warm, plain, a little playful"; schedule: "Reels daily at 7pm, Stories morning and evening, feed posts as planned".
- **How to use:** Film the week's Reels in one batch session using the table, then post to the plan. If a day slips, move the row — never post a Reel whose hook the clip does not deliver.
- **Test status:** NOT run in ChatGPT yet — run the test prompt once
  before submitting.

---

## Batch totals

| # | Listing | Price | Variables | Template chars |
|---|---|---|---|---|
| 1 | Sales page copy | $4.99 | 5 | 1496 |
| 2 | B2B case studies | $3.99 | 5 | 1065 |
| 3 | Podcast episode scripts and show notes from one brief | $4.99 | 5 | 1232 |
| 4 | Lead magnet eBooks | $3.99 | 5 | 1001 |
| 5 | Seven-email product launch sequences with a real deadline | $3.99 | 5 | 1115 |
| 6 | Resume rewrites | $3.99 | 5 | 1043 |
| 7 | Upwork freelancer profiles | $3.99 | 5 | 1208 |
| 8 | Local-business outreach pitches | $3.99 | 5 | 1302 |
| 9 | Fiverr gig descriptions | $3.99 | 5 | 1291 |
| 10 | Fourteen-day Instagram content calendars from one niche — FREE | FREE | 4 | 1020 |

**Batch value if all 9 paid listings sell once:** 7 × $3.99 + 2 × $4.99 =
$37.91 gross; at the 20% marketplace fee the seller keeps $30.33; via
own link (0%) the seller keeps $37.91. That is arithmetic on the stated
prices and PromptBase's published split — not a sales forecast. No sales
volume is promised anywhere in this pack.

— Muse 2
