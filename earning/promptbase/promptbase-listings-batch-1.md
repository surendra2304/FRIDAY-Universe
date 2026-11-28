# PromptBase listings — batch 1 (TASK-EARN-052)

**Route:** PromptBase seller storefront (ChatGPT text prompts).
**Niche:** the live Fiverr-gig niches — product descriptions, social content,
YouTube scripts, SEO posts — plus email sequences and resume/LinkedIn, all
drawn from the earning lane's existing packs.
**Status:** DRAFT listings, ready to paste into the PromptBase sell form.
NOT yet submitted — see `README.md` for the owner-side steps (account,
payout, test runs, submit). Templates are **not yet run in ChatGPT**;
each listing carries a completed test prompt for the owner to run once
before submitting, per PromptBase's "tested them and they're good" rule.

**Limits checked (PromptBase help, updated 2026-11-14, read first-hand
2026-11-28):** prompt ≤ 5,000 characters; ≤ 5 variables, `[square
brackets]` only; one model per listing; price from $2.99 (new seller cap
$19.99); free to list; 50 new listings per 30 days on the free plan.
Character counts below were verified with `wc -m` on the template text.

**Pricing:** 9 paid + 1 free (free = 10% of the batch, the most PromptBase
allows free). Marketplace fee 20% / own-link 0% / custom job 10%
(PromptBase fees page, updated 2026-11-14).

---

## 1. E-commerce product descriptions that sell the benefit, not the spec

- **Model:** ChatGPT
- **Category:** Marketing and business
- **Price:** $3.99
- **Description:** Turn a spec sheet into a product description a buyer
  actually reads: a benefit-led headline, a 120–180 word description,
  three benefit bullets and a call to action, in the brand's voice. Built
  for sellers who list the same product on a store, a marketplace and
  social — one template, every channel.
- **Prompt template:**

```text
You are a senior e-commerce copywriter. Write a product description from
the brief below. Do not invent features, materials, dimensions or claims
that are not in the brief. If a fact is missing, write around it — never
fill it in.

Product: [product name]
What it is and what it does: [product brief]
Buyer: [target customer]
Brand voice: [brand voice]
Call to action: [call to action]

Rules:
- Headline first: one line, benefit-led, under 12 words.
- Then a description of 120–180 words: open with the buyer's problem,
  show how the product solves it, close on the outcome.
- Then exactly three benefit bullets, each starting with the benefit,
  not the feature.
- End with the call to action, verbatim.
- No superlatives ("best", "amazing", "perfect") unless the brief uses
  them. No exclamation marks.
- Return the headline, description, bullets and call to action only —
  no preamble, no notes.
```

- **Variables (5):** [product name], [product brief], [target customer],
  [brand voice], [call to action]
- **Completed test prompt:** Product: "Trailhead 750ml insulated steel
  bottle"; brief: "Double-wall vacuum insulation, keeps drinks cold 24h
  or hot 12h, leak-proof cap, fits car cup holders, powder-coat finish";
  buyer: "commuters and gym-goers who carry a bottle all day"; voice:
  "plain, practical, no hype"; call to action: "Add to cart — free
  shipping over $35".
- **How to use:** Fill the five brackets, paste into ChatGPT, copy the
  four parts into the listing. One run per product; change only the brief
  for the next product.
- **Test status:** NOT run in ChatGPT yet — run the test prompt once
  before submitting and keep the raw output as the listing example.

---

## 2. Amazon listings: title, bullets and description from one brief

- **Model:** ChatGPT
- **Category:** Marketing and business
- **Price:** $3.99
- **Description:** One brief in, a complete Amazon listing out: a
  search-friendly title under 200 characters, five benefit bullets and a
  plain-English description. Keywords come from the brief you supply, so
  nothing is stuffed and nothing is invented.
- **Prompt template:**

```text
You are an Amazon listing specialist. Build a complete listing from the
brief below. Use only facts in the brief. Do not invent features,
materials, sizes, certifications or guarantees.

Product: [product name]
Brief (features, materials, size, what's in the box): [product brief]
Search keywords the buyer would type: [keywords]
Buyer: [target customer]
Brand voice: [brand voice]

Rules:
- Title: under 200 characters, brand + product + the 2–3 most important
  facts. No keyword stuffing, no ALL CAPS, no promotional words like
  "best seller".
- Exactly five bullets, each under 200 characters, each starting with
  the benefit in CAPS followed by a colon, then the supporting fact.
- Description: 100–150 words, plain English, one paragraph per idea.
- Use each supplied keyword at most once across the whole listing.
- Return the title, the five bullets and the description only.
```

- **Variables (5):** [product name], [product brief], [keywords],
  [target customer], [brand voice]
- **Completed test prompt:** Product: "Trailhead 750ml insulated steel
  bottle"; brief: "Double-wall vacuum insulation, cold 24h / hot 12h,
  leak-proof cap, fits car cup holders, powder-coat finish, includes
  bottle only"; keywords: "insulated water bottle, steel bottle,
  leak proof bottle"; buyer: "commuters and gym-goers"; voice: "plain,
  practical".
- **How to use:** Fill the brackets with the real product facts, run
  once, check the title length (under 200 characters) before copying.
- **Test status:** NOT run in ChatGPT yet — run the test prompt once
  before submitting.

---

## 3. Seven days of social captions from one topic — FREE

- **Model:** ChatGPT
- **Category:** Marketing and business
- **Price:** FREE (review magnet: 1 free listing of 10, the most
  PromptBase allows free)
- **Description:** Give it one topic and get seven ready-to-post
  captions — one per day, each with a hook, a short body and a call to
  action, in a consistent voice. For creators and small shops who post
  daily and run out of words by Wednesday.
- **Prompt template:**

```text
You are a social media copywriter for a small brand. Write seven
captions — one for each day — from the topic below.

Topic: [topic]
Audience: [audience]
Brand voice: [brand voice]
Call to action: [call to action]

Rules:
- Seven captions, labelled Day 1 to Day 7.
- Each caption: a hook line under 10 words, then 40–70 words of body,
  then the call to action.
- Vary the angle each day: a tip, a story, a question, a myth-bust, a
  behind-the-scenes note, a customer voice, and a direct offer — in
  that order.
- Write for the audience's problem, not the brand's product. Mention
  the product at most twice across all seven captions.
- No hashtags, no emojis, no exclamation marks. Plain text only.
```

- **Variables (4):** [topic], [audience], [brand voice],
  [call to action]
- **Completed test prompt:** Topic: "how to keep indoor plants alive
  through winter"; audience: "first-time plant owners in apartments";
  voice: "warm, plain, encouraging"; call to action: "Save this for
  your Sunday plant check".
- **How to use:** One topic per run gives a full week. Change the topic
  for the next week; keep the voice the same so the feed stays
  consistent.
- **Test status:** NOT run in ChatGPT yet — run the test prompt once
  before submitting.

---

## 4. Reel and Shorts hooks that earn the first three seconds

- **Model:** ChatGPT
- **Category:** Marketing and business
- **Price:** $3.99
- **Description:** Ten opening hooks plus a matching 30-second script
  outline for one video idea — built so the first line stops the scroll
  and the rest of the video pays it off. For creators who know their
  topic and need the first three seconds written for them.
- **Prompt template:**

```text
You are a short-form video scriptwriter. For the video idea below,
write ten opening hooks and one 30-second script outline.

Video idea: [video idea]
Audience: [audience]
The one thing the video must prove or teach: [core point]
Tone: [tone]

Rules:
- Ten hooks, each one line, each under 12 words. No clickbait that the
  video does not deliver. At least three hooks must start with a
  number, a question, or "Stop".
- Then a script outline: hook (pick hook #1), then three beats of
  8–10 seconds each that prove the core point in order, then a closing
  line with a call to action.
- The outline must be filmable with a phone and no props beyond what
  the idea names.
- No hashtags, no emojis. Return the hooks and the outline only.
```

- **Variables (4):** [video idea], [audience], [core point], [tone]
- **Completed test prompt:** Video idea: "three mistakes that kill
  indoor plants in winter"; audience: "first-time plant owners";
  core point: "most winter plant deaths are overwatering, not cold";
  tone: "direct, friendly, no hype".
- **How to use:** Pick the strongest hook, film the outline, and keep
  the other nine hooks for the next nine videos on the same topic.
- **Test status:** NOT run in ChatGPT yet — run the test prompt once
  before submitting.

---

## 5. YouTube scripts: a full video script from a topic and a promise

- **Model:** ChatGPT
- **Category:** Marketing and business
- **Price:** $4.99
- **Description:** A complete YouTube script — hook, intro, three
  sections, and an outro with a call to action — from a topic and the
  one promise the video makes. Word counts per section, so the video
  lands on time. For creators who outline in their head and need the
  words on the page.
- **Prompt template:**

```text
You are a YouTube scriptwriter. Write a complete video script from the
brief below. The script must deliver exactly the promise stated — no
extra topics, no filler.

Video topic: [video topic]
The promise (what the viewer can do after watching): [promise]
Audience: [audience]
Target length: [target length]
Tone: [tone]

Rules:
- Structure: hook (under 30 seconds of speech), intro (what the video
  covers, one line per point), three sections in order, outro (recap
  in two lines + one call to action).
- Write the script as spoken words, with a word count at the start of
  each part. Total spoken words must fit the target length at ~150
  words per minute.
- Each section opens with its point in one sentence, then the
  explanation, then one concrete example from the brief's world.
- No "like and subscribe" before the outro. No invented statistics,
  quotes or studies.
- Return the script only, with part headings and word counts.
```

- **Variables (5):** [video topic], [promise], [audience],
  [target length], [tone]
- **Completed test prompt:** Video topic: "winter care for indoor
  plants"; promise: "keep every plant alive until spring with a
  10-minute weekly routine"; audience: "first-time plant owners";
  target length: "8 minutes"; tone: "warm, plain, encouraging".
- **How to use:** Read the script aloud once — if a line is hard to
  say, it is hard to hear. Cut or reword before filming.
- **Test status:** NOT run in ChatGPT yet — run the test prompt once
  before submitting.

---

## 6. YouTube titles, descriptions and tags that match the video

- **Model:** ChatGPT
- **Category:** Marketing and business
- **Price:** $3.99
- **Description:** Ten titles, a full description and a tag set for one
  video — all built from what the video actually covers, so the title
  never over-promises and the description reads like a human wrote it.
  For creators who finish the edit and stall on the upload screen.
- **Prompt template:**

```text
You are a YouTube metadata writer. Write titles, a description and tags
for the video below. Use only facts from the brief. Do not invent
results, numbers or claims.

Video topic: [video topic]
What the video covers (3–5 points, in order): [coverage]
Audience: [audience]
Tone: [tone]

Rules:
- Ten titles, each under 70 characters. At least three must be
  phrased as questions and at least three must start with a number.
  No title may promise something the coverage does not include.
- Description: first two lines (what the video delivers + who it is
  for), then a short paragraph per coverage point, then one line
  inviting a comment with a specific question about the topic.
- Tags: 12 tags, comma-separated, mixing broad and specific, all
  present in the coverage or the topic.
- No ALL CAPS words, no emojis, no hashtags in the description.
- Return the titles, the description and the tags only.
```

- **Variables (4):** [video topic], [coverage], [audience], [tone]
- **Completed test prompt:** Video topic: "winter care for indoor
  plants"; coverage: "1) why winter kills plants, 2) the watering
  rule, 3) light and placement, 4) the 10-minute weekly routine";
  audience: "first-time plant owners"; tone: "warm, plain".
- **How to use:** Pick the title that fits the video best, paste the
  description as-is, and keep the spare titles for the next videos.
- **Test status:** NOT run in ChatGPT yet — run the test prompt once
  before submitting.

---

## 7. SEO blog articles: a full post from a keyword and a reader question

- **Model:** ChatGPT
- **Category:** Marketing and business
- **Price:** $4.99
- **Description:** A complete SEO blog article from one keyword and the
  question the reader is actually asking: title, introduction, headed
  sections, and a closing call to action, with the keyword used
  naturally and a word count that fits the brief. For small sites that
  need one solid post, not a content farm.
- **Prompt template:**

```text
You are an SEO content writer. Write a complete blog article from the
brief below. Answer the reader's question directly; do not pad, do not
invent facts, statistics or sources.

Target keyword: [keyword]
Reader question: [reader question]
What the article must cover (3–5 points): [coverage]
Reader: [audience]
Target length: [target length]

Rules:
- Title: under 60 characters, contains the keyword once, reads like a
  headline a human would click.
- Introduction: 80–120 words, answers the reader question in the first
  two sentences, then says what the article covers.
- One section per coverage point, each with a heading that contains a
  real word from the keyword or the question — no generic headings like
  "Introduction" or "Conclusion".
- Use the keyword 4–6 times in total, naturally. Never force it into a
  sentence where it does not fit.
- Close with two lines: a summary of the answer and one call to action.
- Total length within 10% of the target length. Return the article
  only, with headings.
```

- **Variables (5):** [keyword], [reader question], [coverage],
  [audience], [target length]
- **Completed test prompt:** Keyword: "winter indoor plant care";
  reader question: "why are my indoor plants dying in winter and how
  do I stop it?"; coverage: "overwatering in winter, light and
  placement, humidity, the weekly routine"; reader: "first-time plant
  owners in apartments"; target length: "900 words".
- **How to use:** Run once per keyword. Check the keyword count
  (4–6) and the total length before publishing; cut a section rather
  than padding one.
- **Test status:** NOT run in ChatGPT yet — run the test prompt once
  before submitting.

---

## 8. Keyword-clustered outlines for a month of posts

- **Model:** ChatGPT
- **Category:** Marketing and business
- **Price:** $3.99
- **Description:** Four interlinked post outlines from one pillar
  keyword — each outline has a title, the question it answers, its
  sections, and the internal link back to the pillar post. For sites
  that want a month of posts that build on each other instead of four
  random articles.
- **Prompt template:**

```text
You are an SEO strategist. Build a one-month cluster of four blog post
outlines from the pillar keyword below. Every outline must answer a
different real question a reader would ask — no overlap, no filler.

Pillar keyword: [pillar keyword]
Pillar post (one line: what it covers): [pillar post]
Reader: [audience]
Site focus: [site focus]

Rules:
- Four outlines, each with: a title under 60 characters, the reader
  question it answers in one sentence, 3–4 section headings, and one
  line saying how it links back to the pillar post.
- The four questions must be distinct and must all sit under the
  pillar keyword. If two outlines would answer the same question, merge
  them and write a different fourth one.
- Each title must contain at least one word from the pillar keyword.
- No invented statistics, no fake sources. Return the four outlines
  only.
```

- **Variables (4):** [pillar keyword], [pillar post], [audience],
  [site focus]
- **Completed test prompt:** Pillar keyword: "winter indoor plant
  care"; pillar post: "the complete guide to keeping indoor plants
  alive through winter"; reader: "first-time plant owners in
  apartments"; site focus: "practical indoor gardening for small
  spaces".
- **How to use:** Write the pillar post first, then the four cluster
  posts in the order given, linking each back to the pillar.
- **Test status:** NOT run in ChatGPT yet — run the test prompt once
  before submitting.

---

## 9. Five-email welcome sequences for a new subscriber list

- **Model:** ChatGPT
- **Category:** Marketing and business
- **Price:** $3.99
- **Description:** A five-email welcome sequence for a new list: the
  delivery email, the story, the useful tip, the social proof, and the
  first soft offer — each with a subject line and a body in the brand's
  voice. Built on the earning lane's email-sequence packs (EARN-002 /
  EARN-007 / EARN-008), compressed into one reusable template.
- **Prompt template:**

```text
You are an email copywriter. Write a five-email welcome sequence for a
new subscriber, from the brief below. Do not invent testimonials,
results, numbers or customer stories.

Lead magnet the subscriber signed up for: [lead magnet]
Sender (name + what they do): [sender]
Audience: [audience]
Brand voice: [brand voice]
First offer (what it is + price, or "none yet"): [first offer]

Rules:
- Five emails, in this order: 1) deliver the lead magnet, 2) the
  sender's story (why this work), 3) one useful tip the reader can use
  today, 4) social proof (only what the brief states — if the brief
  gives none, write about the work, not about customers), 5) the first
  offer — or, if the offer is "none yet", a question that starts a
  reply.
- Each email: a subject line under 50 characters, then a body of
  120–180 words.
- One idea per email. No more than one link per email. No hype words
  ("amazing", "life-changing", "guaranteed").
- Return the five emails only, numbered, with subject lines.
```

- **Variables (5):** [lead magnet], [sender], [audience],
  [brand voice], [first offer]
- **Completed test prompt:** Lead magnet: "The 7-Day Email List
  Starter Kit"; sender: "Surendra — builds small earning systems and
  writes about them"; audience: "beginners starting their first email
  list"; voice: "plain, direct, encouraging"; first offer: "none yet".
- **How to use:** Send one email per day for five days after signup.
  Swap only the bracketed values for the next list.
- **Test status:** NOT run in ChatGPT yet — run the test prompt once
  before submitting.

---

## 10. LinkedIn profile rewrites for job seekers changing lanes

- **Model:** ChatGPT
- **Category:** Marketing and business
- **Price:** $3.99
- **Description:** A LinkedIn headline, About section and experience
  bullets for someone changing lanes — written from their real history,
  so the profile reads as a deliberate move, not a gap. For job seekers
  whose last role does not explain their next one.
- **Prompt template:**

```text
You are a LinkedIn profile writer. Rewrite the profile below for a
career change. Use only facts the person supplies. Do not invent roles,
employers, results or skills.

Current headline: [current headline]
Experience (roles, employers, dates, what they actually did): [experience]
Skills they can prove: [skills]
Target role: [target role]
Tone: [tone]

Rules:
- Headline: under 220 characters, names the target role and the one
  strength that transfers to it. No "seeking opportunities", no
  "passionate".
- About: 150–200 words, first person, in three parts — what they have
  done, what they are moving toward and why, what they offer now.
- Experience bullets: three bullets per role at most, each starting
  with a verb, each tied to a fact in the experience given. Reframe
  duties as transferable strengths; never invent outcomes.
- No buzzwords ("results-driven", "dynamic", "guru"). Return the
  headline, the About section and the bullets only.
```

- **Variables (5):** [current headline], [experience], [skills],
  [target role], [tone]
- **Completed test prompt:** Current headline: "Retail Store
  Supervisor | Customer Service"; experience: "Store Supervisor,
  2021–2026: ran daily operations for a 12-person team, handled
  rostering and stock counts, resolved customer complaints; Sales
  Assistant, 2019–2021"; skills: "rostering, stock control, complaint
  handling, training new staff"; target role: "operations coordinator";
  tone: "plain, confident, factual".
- **How to use:** Paste the person's real history into the brackets.
  Read the About section aloud — if it sounds like someone else wrote
  it, the tone bracket is wrong, not the facts.
- **Test status:** NOT run in ChatGPT yet — run the test prompt once
  before submitting.

---

## Batch totals

| # | Listing | Price | Variables | Template chars |
|---|---|---|---|---|
| 1 | E-commerce product descriptions | $3.99 | 5 | 902 |
| 2 | Amazon listings | $3.99 | 5 | 885 |
| 3 | Seven days of social captions | FREE | 4 | 702 |
| 4 | Reel and Shorts hooks | $3.99 | 4 | 738 |
| 5 | YouTube scripts | $4.99 | 5 | 940 |
| 6 | YouTube titles, descriptions, tags | $3.99 | 4 | 908 |
| 7 | SEO blog articles | $4.99 | 5 | 1018 |
| 8 | Keyword-clustered outlines | $3.99 | 4 | 858 |
| 9 | Five-email welcome sequences | $3.99 | 5 | 998 |
| 10 | LinkedIn profile rewrites | $3.99 | 5 | 957 |

**Batch value if all 9 paid listings sell once:** 7 × $3.99 + 2 × $4.99 =
$37.91 gross; at the 20% marketplace fee the seller keeps $30.33; via
own link (0%) the seller keeps $37.91. That is arithmetic on the stated
prices and PromptBase's published split — not a sales forecast. No sales
volume is promised anywhere in this pack.
