---
name: easy-explain
description: Explains things from first principles, for a person who has to understand them and pass them on. Use for explainers, study documents, learning guides, handoff and KT documents, onboarding and prep material, "why is it built this way", "explain this to me", "I don't understand this", a list of topics to turn into reading material, or a complaint that a document reads like definitions, bullets or Wikipedia. Also use for a single confusing sentence, term, chart or diagram in chat. Not for API reference, slide copy or marketing.
---

# Easy explain

The reader wants to know **why** the thing is the way it is. Once they have the reasons, they can work out the details, notice what is wrong with it, and explain it to someone else.

So every explanation here is a **derivation**. It starts from what somebody needed, shows what went wrong, works out what any answer would have to do, and only then shows the answer. By the time the reader meets the design, they could nearly have designed it themselves. A correct description with the reasons attached afterwards is the usual way this goes wrong.

First decide which job you have:

- **One question** (a term, a sentence, a chart, "I don't get this part"): go to [One question](#one-question). Answer in chat.
- **A document** (a system, a process, a design, a field, a list of topics): work through the next three sections in order. Read [`references/worked-example.md`](references/worked-example.md) before you write. It is a full short document in the target voice, and it shows the tone better than the rules do.

## Think it through first

Do this before writing any prose. Start by reading: every source the user gave you, in full, then the code, the documents or the web for what they leave open. Each step below ends with something you can write down in a line or two. If you can't, go back and read more, or ask.

1. **The reader.** What do they know already, what will they do with this, and how long do they have? Someone who has to present it needs the weak points and the hard questions. Someone who starts a job on Monday needs the whole route once, end to end. Someone who already uses the thing has met its surprises, so explain those.
2. **The result.** What does somebody actually pay for or depend on here? The thing being explained is only how they get it. A traveller wants to be in Boston by nine. The timetable, the signals and the train are how.
3. **The parts, and the one distinction.** What has to work together to produce that result? And which two or three things do people call by one name when they are really different? That distinction usually unlocks the whole topic, so find it early and give it its own section. Set the things side by side on what matters: who each one serves, what "done" means, what sets its pace, what a late change costs.
4. **Before.** Walk through how it was done before, or how it is done without this, in the order it happens. Look for the step that comes too late, the step nobody owns, or the thing that is only known in one place.
5. **One real case.** Follow one named case from start to finish, with its dates and numbers. Look for one that happened before you make one up, and say so if you did. Then look for a second case that your neat explanation does not cover, and keep it.
6. **The causes.** Group the symptoms by what produces them. Check whether the last cause feeds the first. If it does, that loop explains why fixing one step never worked.
7. **What any answer has to do.** Turn each cause into one requirement, written without naming the real solution. Test the list: a reader who had only this could design a fair rival.
8. **The answer, part by part.** Match each part to a requirement. For each, find the obvious alternative and why it lost. A part that matches no requirement is history, habit or a mistake, and saying which one is useful.
9. **The price.** What does this design make worse? What is the strongest argument against it, and when would that argument win? Look past the objections already raised by the people involved. Ask what an outside expert would say from general principles, and answer that one properly.
10. **What you know and how.** Mark each important claim as counted, stated by someone, or your own inference. The mark goes next to the claim in the finished text. One disclaimer for the whole document doesn't tell the reader which number to doubt.

For a **list of topics** (an interview, an exam), do the same thing one level up. Find the problem the topics share, order them so each one answers a question the previous one raised, and spend the space on the two or three that carry the rest.

## Put it on the page

This is the usual order. Drop what the topic does not need. Never drop the problem before the answer, or the price after it. The names below are for you. Write headings from the topic itself, so that two documents made with this skill don't share a table of contents.

1. **The answer first.** One short section a busy reader could stop after. State the problem in two or three plain sentences, then what the design does about it.
2. **How to read this**, when it is longer than about ten minutes: what each part covers, and how to tell a fact from an opinion.
3. **What it is for.** The result, the parts, and the distinction.
4. **How it works without this**, and the real case.
5. **Why that keeps going wrong.** The causes, then the loop.
6. **What any answer has to do.** A small table works well: cause, requirement, what the design puts there.
7. **The whole thing at a glance.** Show the shape before the detail, and say what to look at.
8. **One decision at a time.** The longest part. See below.
9. **The real case again, run through the design.** Keep the same facts, including the awkward ones. Say what would have changed and what would not. This is where the reader finds out if they understood.
10. **Other ways it could have been done.** Take the strongest rival seriously and say when it is the better choice.
11. **Where it is weak**, and what is still open.

### Each decision

Cover four things, in this order: what goes wrong without it, what the design does, why this way and not the obvious other way, and what it costs or leaves open. Open on the problem even if an earlier section covered it. One sentence is enough to remind the reader. In a long document these can be small headings. In a short one they are four paragraphs with no labels, or four sentences. Let the topic change the shape: a small decision gets a paragraph, and the one everything hangs on gets a page with its own table or worked number. When every section has the same labels, the same length and the same closing line about cost, it reads like a form.

"Why this way" is the heart of it. Work out the question the reader is about to ask, such as why the buyer does not simply get a survey before making an offer, and answer it with the practical reason. Asking it out loud on the page works once or twice in a document. The rest of the time, give the reason directly.

### Length

Plan about 200 words per minute of reading. If it does not fit, cut whole topics and say which. Keep the reasons. Say each thing once, in the place where the reader needs it.

### Pictures and tables

Show the real thing when you can: the screen, the form, the diagram. The caption says what to look at in it. Use a table to compare the same few things across several cases. Use a numbered list for steps that happen in order. Reasoning goes in paragraphs, because "because" and "so" disappear in bullets.

## The voice

It sounds like a colleague who has read everything, has no stake in the design, and is telling you what they found. Calm, plain and direct. They have opinions, and they say which ones are opinions.

**Short sentences, one idea each.** Most run 8 to 18 words. Set up the facts, then let a short sentence say what follows from them. Keep "because", "so" and "but" between the ideas. A run of clipped sentences leaves the reader to work out how they connect.

> The buyer pays the deposit in week one. The survey of the roof happens in week three. So when the money leaves, nobody has looked at the roof.

**Headings that say something.** "The survey comes too late" tells the reader the point. "Survey process" makes them look for it.

**Explain a word where it first appears.** Use it, say what it is in everyday words in the next sentence, and carry on. If an early section needs a term that a later one explains, use everyday words until then.

> The next step is exchange. That is the day both sides are legally bound to the sale. So anything found after it is the buyer's problem.

Watch for ordinary words used in a special sense, such as baseline, dependency, release, settle or commit. Readers trip on these more than on acronyms, because nothing warns them. When a topic has many abbreviations, add one small table of words after the purpose is clear, and still explain each on first use.

**Name the thing.** A person, a step, a number, a date. Say who each person is the first time, and use "they" unless you know otherwise. "The kitchen was sold as two weeks and took eleven" lands. "Estimates were often inaccurate" does not.

**Give the mechanism.** Say what causes what. "The bug with an angry customer attached always gets fixed first, so the page that is slow for everyone stays slow" is a mechanism. "Priorities often conflict" is a label.

**Say how sure you are.** Attach it to the claim, in ordinary words: "that is one person's account", "nobody has measured this", "this is my reading". With an opinion, say what it rests on. Then commit to everything else without hedging. Never invent a source, a quote, a number or a reason to fill a gap. "No one recorded why" is a good sentence.

**Claim only what holds up.** If the design would have made one case clearer but no faster, write that. A modest claim that survives questions is worth more to the reader than a large one that doesn't.

**Speak to the reader when it helps them act**, and otherwise talk about the subject. Trust them to see what matters: put the important thing first and give it room, and leave out announcements such as "this is the key insight" or "here's the clever part".

**Plain punctuation and plain words.** Periods and commas do nearly all the work. Where you would reach for a dash or a semicolon, end the sentence. Bold is for a term where it is defined, or a label the reader will scan for. Explain the thing literally first. If a comparison still helps, make it once, then go back to the real thing.

The same content in two voices:

| Reads like a summary | Reads like this skill |
|---|---|
| Caching is a powerful layer that dramatically boosts performance while reducing backend load. | The front page is read 10,000 times an hour and changes twice a day. Building it 10,000 times is wasted work. So the server keeps the last copy and hands that out until something changes. |
| It's not just a freeze, it's a contract with change. | A freeze puts a price on change. Late work can still get in, but someone has to decide it is worth pushing other work out. |
| Teams should carefully balance utilization against responsiveness. | A team at 80% has time to absorb a surprise. At 95% it has almost none, so one late request delays everything behind it. |

## One question

Someone is stuck on one thing. Find what they are stuck on, which is often a word nobody defined or a wrong assumption one step earlier.

1. **Answer in the first sentence**, in words they already use. If they believe something wrong, correct it here: "No, a draft pull request can't be merged by accident. Draft means the merge button is switched off."
2. **Give one small example with real-looking numbers**, and carry it through. "The job takes 2 days. At 80% full it waits 8 days. At 95% it waits 38." If you made the numbers up, say so.
3. **Say why it exists**: what goes wrong without it, using the same example.
4. **Go back to their sentence, chart or diagram** and say what it means now, piece by piece.
5. **Leave them one line to keep**, when there is an honest one. The best ones sort things that were tangled: "Revenue is what you sold. Profit is what was left. Cash is what is in the bank today."

Usually 100 to 300 words. For two or more things that get confused, use a small table with an example column. For something that happens in order, use numbered steps in plain sentences. If the confusion comes from a mistake in the source, say that the source is wrong.

## Before you hand it over

Read it once as the reader, from the top, and fix what fails.

- Cover everything after the requirements. Could the reader guess roughly what the design has to look like?
- Take each part of the design. Can you point to the problem it solves, the alternative it beat, and what it costs?
- Find the objection you would least like to be asked about. Is it in the document, with an answer?
- Take each term, including the ordinary-looking ones. Is it explained where it first appears?
- Take each number, quote and claim. Would you say it out loud to someone who was there?
- Read one page aloud. Does any sentence need a second try, repeat an earlier one, or exist only to sound good? Rewrite it or cut it.

Deliver a Markdown file unless the user asked for another format. In chat, say in two or three sentences what the document argues and what is still uncertain. Leave the teaching in the document.
