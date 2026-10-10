# Where this style came from

This skill was reverse-engineered from one project's diagram history: the diagrams the user drew by hand, the AI-made diagrams he approved, and the AI-made diagrams he rejected. The rules in `SKILL.md` are the difference between those sets. Read this when a rule seems arbitrary; each one has a rejection behind it.

## The rejected generation

The first AI diagrams were made with a third-party skill whose doctrine was "Diagrams should ARGUE, not DISPLAY", "For technical diagrams, you MUST include evidence artifacts", three zoom levels on one canvas, a monospace font, `roughness: 0`, a ten-pair Tailwind palette, and no element budget of any kind. Executed faithfully it produced six diagrams averaging 128 elements, 80 text blocks, 3,100 characters of text, 17 free-floating sentences, 14 stroke colours and 11 fills each, with 61% of the text under 16 px and 104 of 150 arrows bound to nothing. Rendered to a slide, the labels landed at 5-6 pt.

The user never praised one of them. The brief that replaced them said:

> "very high level --> not overcomplicating with subtitles and many arrows"
> "Diagrams should not have overly complicated arrows, subtitles, and details in general --> I am attaching my examples of drawing which I did for the system architecture -- you can use them to gain little inspiration for the design philosophy we are going for"
> "I do not want to look cool my spitting technical stuff - i want to make this complete document 'IDIOT-PROOF'"

A separate rejection, of a diagram that was rows of boxes narrating what had been built in each phase of work:

> "Just want to ask: is this what you call a system design diagram? These are just blocks, just blocks. It's barely a block diagram because you have just written what you have done in a wave of development. It's not a system design diagram."
> "In the same file, you already had this diagram. You need to copy it and build on top of it."

And of a data-model diagram that had paragraphs inside the boxes, a legend, lock icons, ghost boxes for things that did not exist and a terminal-style row-count block:

> "i need a ultra simple just as my other excalidraw diagrams --> look at my previous diagrams and understand my design philosophy. also adding the reference er diagram --> table name - column names - column types - how they are connected"

## The user's own drawings

Dark canvas, Excalifont handwriting, thin rounded rectangles, almost no text. Big unfilled rectangles act as regions for an owner or a side ("Healthcare Provider", "Manufacturer Side", "TPAs"), with the region name as free text at the top. Inside, small boxes named by a noun, sometimes with a parenthetical role: "TPA (which verifies if the claim qualifies for 340B)", "Beacon (decides again if it qualifies or not)". Arrows carry a short coloured label beside them naming what moves: "provide all data", "835", "277A, 835", "Pharmacy Benefit Claims (NCPDP - B1)", "pulled data", and a dotted one reading "we dont send data". Colour means one thing per drawing: red for the connectors being built, black for what already exists, a dashed green line for an organisational boundary, orange for the claim-format lanes. A margin note is allowed when it is a question ("trying to mock TPAs Verity and Craneware - cant really know their shape??????"). Roughly seven boxes in the simplest sketch, twenty-five in the busiest; box labels a median of two words.

Three habits from those sketches worth copying: a small coloured chip stuck on a box's corner (`DS_1.2`) instead of a legend; a hachure-filled box meaning "more of these exist that we don't model"; and redrawing a diagram beside its earlier version to fix crossing lines, rather than editing it in place. When he redrew the AI's end-to-end pipeline in his own hand he kept the component names and the chain, dropped every count, every annotation and the band numbering, and added the things the AI had no box for: the database as a circle, the transports ("SFTP", "REST"), and his open questions.

## The approved generation

Seven diagrams drawn to that brief, then a data-model sheet redrawn to the reference ERD format. Measured across all of them: one font (Excalifont, 215 of 215 texts), `strokeWidth` 2 with 4 on one emphasis box, `roughness` 1 on every shape, five stroke colours, fills transparent or one grey, box labels a median of four words, arrow labels two words on one arrow in eight, straight two-point arrows bound at both ends, every width and height on a 10 px grid, no frames, groups, images or rotation. About 50 elements per diagram.

What he said about them: "ABSOLUTELY LOVE THE DOCUMENT YOU CREATED", then, asking for more, "You know what type of diagrams we need now and how simple they should be" and "you have all these other examples of how minimalist and how clear I want it". He later edited two himself: added an "Assign Verdict Pair" box to the verdict flow, and invented the funnel (12M possible outcomes → 4,224 legal combinations → 372 verdict pairs) so the next diagram would not have to stop and define "verdict pair" out loud. His margin notes on the system overview were about words, not shapes: "any other word???" beside CONNECTOR LAYER, and "replace the names with product related stuff" beside DASHBOARD and AI AGENT LAYER.

## The one-sentence versions

- The picture carries the structure; the speaker carries the argument.
- A system diagram answers what talks to what, and in which direction.
- Visual density is the failure mode, not missing information.
- A diagram exists to buy back speaking time.
- One canvas that keeps being added to; never redrawn.
