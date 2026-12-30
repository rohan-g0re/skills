# Skills

<p align="center">
  <img src="docs/img/cover.jpg" alt="Skills cover" width="560">
</p>

Agent skills I use with Claude Code. Each folder is one skill: a `SKILL.md` the agent reads when the task matches its description, plus whatever references and scripts the skill needs.

| skill | what it does |
|---|---|
| [`easy-explain/`](easy-explain/SKILL.md) | Explains things from first principles: what somebody needed, what went wrong, what any answer had to do, then the design, why it beat the alternatives and what it costs. Works for full documents and for one confusing sentence in chat. |
| [`simple-excalidraw/`](simple-excalidraw/SKILL.md) | Draws simple architectural Excalidraw diagrams: a handful of boxes, one flow direction, plain labels, colour that means something, a hand-drawn look. Ships a builder, a linter and a PNG renderer. |

## Install

Copy a skill folder into your skills directory and the agent picks it up on the next session:

```
# all projects
cp -r simple-excalidraw ~/.claude/skills/
# one project
cp -r simple-excalidraw <repo>/.claude/skills/
```

Or with the skills CLI:

```
npx skills@latest add rohan-g0re/skills --skill simple-excalidraw
npx skills@latest add rohan-g0re/skills --skill easy-explain
```

`simple-excalidraw` renders PNGs through Playwright. One-time setup:

```
pip install -r simple-excalidraw/scripts/requirements.txt
python -m playwright install chromium
```

## Layout

```
<skill>/
  SKILL.md          what the agent reads: contract, method, rules, worked example
  references/       loaded on demand: the measured style spec, JSON mechanics, origin story
  scripts/          executables the skill tells the agent to run
  examples/         a worked example and its output
```
