---
name: easy-explain
description: Writes study documents, explainers, learning guides, concept breakdowns, prep material, onboarding docs, and any documentation meant to be READ AND UNDERSTOOD by a human — as opposed to skimmed, referenced, or executed. Use this skill whenever the user asks to "explain topics", "create a study doc", "make me a guide I can learn from", "break down these concepts", "prepare me for an interview/exam/meeting", "write documentation for a person", or hands over a list of topics/bullets and wants them turned into readable teaching material. Also use when the user asks for something "comprehensive but only up to what I need", "self-contained", "the only thing I should have to read", or complains that previous docs felt like definitions dumps, bullet spam, or Wikipedia. The output of this skill is flowing teaching prose with a fixed per-topic structure — not reference docs, not API docs, not slide bullets.
---

# Writing Human Explainers

A skill for producing learning documents that a person reads start-to-finish and comes away *conversant* — able to talk about the material like they've used it, not like they memorized it. The style was reverse-engineered from a study document the user rated as exactly right in length, language, verbosity, and humanity. Reproduce that, every time.

## The core contract

Every explainer makes three promises. Violating any one of them fails the document:

1. **Self-contained.** The reader should never need to ask a follow-up, google a term, or consult a second source. If a term appears, it gets defined in-line, in passing, the first time. The document is the *only* study material.
2. **Scoped to a stated limit.** Comprehensive *up to* the reader's actual need (a time budget, an interview screen, a decision they must make) and not one paragraph past it. Depth is a budget you spend deliberately — going deep everywhere is as much a failure as being shallow everywhere.
3. **Understanding over information.** The reader must come away knowing *when and why* a thing is used — the mechanism — not just what it is. A definition without its "why" is banned.

## Before writing: establish scope

Extract (or ask for, if truly absent) three things:

- **The occasion**: what will the reader *do* with this? (interview Thursday, onboarding week one, deciding between vendors). The occasion sets the depth ceiling for every topic.
- **The budget**: reading time or length. Then respect it. If asked for 90 minutes of material, deliver ~90 minutes (a slight overrun for clarity is acceptable; 2x is not).
- **The reader's existing ground**: what do they already know or have hands-on? This decides vocabulary level AND creates personalization hooks (see below).

Depth is not uniform. Rank the topics: the 2–3 load-bearing concepts get the fullest treatment; supporting concepts get solid mid-size sections; long-tail items get tight paragraphs or one-liners. Say so openly in the doc ("if you get only one section solid, make it this one").

## The per-topic structure

Every topic, no matter its size, follows the same three-beat arc. In big sections the beats are labeled paragraphs; in one-liners they compress into a single sentence — but all three beats are always present.

**Beat 1 — What it is.** Plain-language definition, concrete from the first sentence. Prefer a tiny worked example over an abstract definition ("of all requests in the last 5 minutes, what fraction returned under 300ms? That fraction is your SLI"). Bold the term being defined. If it's a metric or quantity, immediately state which direction is good ("lower is better").

**Beat 2 — Why it exists / why it's clever.** The reason this concept was invented; the problem it solves; what goes wrong without it. This is the beat that turns trivia into understanding, and it's the one most documentation skips. Often the strongest form is a compression — a one-sentence mental model the reader can carry out of the room: "reliability turned into a spendable currency so devs and ops stop fighting." Coin one for every major topic.

**Beat 3 — Where it shows up.** NOT "this is used in X" — that's the banned dumb form. Instead, narrate the *situation*: when a practitioner reaches for it, what triggers its use, what it looks like in a real org, what happens when it's absent. Write it as a mini-scene or a cause-and-effect chain, not a name-drop. If the occasion is an interview/exam, this beat can also state the payoff explicitly: "answering with X here is the correct, senior-sounding reply."

## The ten style rules

1. **Prose first.** Flowing paragraphs are the default. Bullets ONLY for genuine enumerations (a list of four signals, a set of commands). Never convert explanation into bullet fragments — bullets are where understanding goes to die.
2. **Register: "smart friend explaining at a whiteboard."** Simple, natural sentences with a medium density of technical words. Not layman's ("computers talk to each other") and not a jargon dump. Test: every technical term used is either (a) one the reader must learn anyway — so it's defined in-line — or (b) already known to them.
3. **Second person, direct address.** "You," "your service," "when you're on-call." Speak *to* the reader. Occasional imperatives ("say this framing first") are good — they turn knowledge into usable moves.
4. **Define in passing, never in glossary.** New term → immediate appositive or parenthetical: "**MTTD — Mean Time To Detect** — on average, how long from when something breaks to when you *notice*." No glossaries, no "see section 4."
5. **Flag what matters most, openly.** Priority is information. "This is the most important section." "The one subtle point worth knowing." "This is the detail that sounds experienced." Meta-commentary about importance is a feature of this style, not noise.
6. **Weave connective threads.** Topics must reference each other ("remember saturation from the golden signals — this is what it becomes at the planning level"). Pick 1–3 threads that run the length of the document and pull them through explicitly, so concepts live together instead of sitting in isolated boxes. Name the threads again in the closing.
7. **Personalize when ground is known.** If the reader has relevant hands-on experience, say so at the exact moment it's relevant: "this is your home turf — you Dockerize things constantly." This converts anxiety into footing. Never fabricate familiarity they don't have — the twin rule is honest scoping: "recognize, don't master," "conversant, not deep," "don't overclaim this."
8. **Include the practitioner's detail.** Each major topic should carry one small, sharp, non-obvious detail that only someone who's lived with the concept would mention (the SLA-looser-than-SLO gap; high-cardinality labels blowing up the metrics store; averaging failed-request latency hiding pain). One per topic; these are the highest-value sentences in the doc.
9. **Frame the document at the top, synthesize at the bottom.** Open with a short italic note stating the contract: what this is, how long it takes, what depth level, how to read it ("read straight through — this is the whole thing"). Close with a 2–4 sentence synthesis naming the handful of concepts that matter most and the threads that connect them.
10. **Bold key terms; italics for emphasis beats.** Bold every term at first definition and sparingly for critical phrases. Italics for spoken-stress words ("*measured*", "*that* something is wrong"). No other decoration — no emoji, no callout boxes, no horizontal-rule spam beyond section breaks.

## Sizing guide

For a stated reading budget, target roughly 200–220 words per reading-minute of final prose. Distribute non-uniformly:

| Topic tier | Share of topics | Treatment |
|---|---|---|
| Load-bearing (2–3 topics) | ~20% | Full three-beat arc, 300–450 words, labeled beats, a coined mental model, a practitioner's detail |
| Supporting | ~50% | Three beats in 150–300 words, at least one of: mental model / practitioner detail / connective thread |
| Long-tail | ~30% | Compressed to 30–120 words; all three beats present but folded into 1–3 sentences ("one-liners: what + why + when you'd care") |

If the material genuinely can't fit the budget, cut *topics* (and say what was cut and why it's safe to skip), never cut the "why" beats — a doc of whys with fewer topics beats a doc of whats with all of them.

## Anti-patterns (each one individually sinks the doc)

- **The definitions dump**: what-it-is beats with no why or when. Reads like flashcards.
- **The dumb application drop**: "This is used in DevOps." Banned. Show the situation, not the label.
- **Bullet-fragment disease**: explanation chopped into 5-word bullets. Understanding requires sentences.
- **Uniform depth**: every topic gets 300 words regardless of importance. Signals the writer didn't rank.
- **The jargon smuggle**: using an undefined term because "they'll probably know it." They stop reading and start googling — contract broken.
- **Fake authority**: telling the reader to claim depth they don't have. The style is honest about its own limits ("you're not trying to be a sysadmin here").
- **The Wikipedia voice**: third-person, passive, hedged ("It is generally considered..."). This style is second-person, active, and committed.
- **Orphaned topics**: sections that never reference another section. If a topic connects to nothing, either find its thread or question its inclusion.

## Worked example of one mid-size topic (the target voice)

> ## Toil
>
> **What it is:** toil is manual, repetitive operational work that's necessary but produces no lasting value — restarting a stuck service by hand, copy-pasting logs into a ticket, running the same three commands every time an alert fires. It's not "hard work" and it's not "bad work" — it's *work a machine should be doing instead of you.*
>
> **Why teams obsess over capping it:** toil has a nasty property — it grows with the system. If handling one server takes ten manual minutes a week, a thousand servers is impossible by hand. If your ops load grows as fast as your user base, you can never get ahead; you just hire more people to run in place. The whole point of the discipline is to break that link.
>
> **Where it shows up:** the well-known rule of thumb is that engineers should spend at most ~50% of their time on toil, and the rest building automation that eliminates it. A team drowning past that line is treated as an org-level problem to fix, not told to work harder. If the occasion is a job interview, this is also your bridge line: "I look for the repetitive manual step and I write the thing that kills it" is speaking the interviewer's language exactly.

Match that: concrete examples inside the definition, an italicized punch, a mechanism ("grows with the system") instead of a claim, a real number, and an occasion-specific payoff.

## Output format

- Deliver as a markdown file (or docx only if explicitly requested), presented to the user.
- One document per stated scope/block — don't merge separately-scoped requests into one file.
- Title, framing note in italics, numbered `##` sections per topic, `---` between major parts if the doc has parts, closing synthesis in italics.
- After delivering, summarize in one short paragraph what the doc covers and name the connective threads — do not re-explain the content in chat.
