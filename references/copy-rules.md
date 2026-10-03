# Copy Rules

## Hard constraints

- No emojis anywhere. Not in slide copy, captions, filenames, or commits.
- No em dashes. Use a colon, a comma, or two sentences.
- No filler. If a sentence survives deletion with no loss, delete it.
- Sentence case for headlines. Uppercase only for tags, pills, and mono labels.
- No second person hype. Describe the result, let the reader apply it.

## The promise

One sentence. It must be able to stand alone on the cover.

Test it: could a reader who sees only this sentence decide whether to swipe? If
not, it is a topic, not a promise.

| Topic | Promise |
|---|---|
| Claude skills | "Build a skill once. Run it in every project." |
| MCP servers | "7 MCP Servers that give Claude real eyes and hands." |
| n8n automations | "The automation I run every morning in 4 steps." |

A list of nouns is a topic. A promise names an outcome.

## Hooks

The first line of the cover and the first line of the caption do the same job.
Write them together.

Patterns that work:

- **Numbered promise.** "21 things to install in Claude, ranked by what actually saves time."
- **Cost callout.** "You are spending 6 hours per carousel."
- **Negation.** "Most Claude hacks are fake. Here are the 4 that are not."
- **Comparison.** "Claude vs Codex vs OpenCode: pick by task, not by hype."
- **Build log.** "From prompt to posted in 20 minutes. Here is the pipeline."

Avoid: questions that the deck does not answer, "let that sink in", "stop
scrolling", and any claim the slides do not prove.

## Slide copy

| Element | Limit |
|---|---|
| Cover headline | 2 to 3 lines, under 26 characters each |
| Content title | 1 line, under 30 characters |
| Content body | 2 to 3 lines, under 42 characters each |
| Code | Real commands, one argument set per line |
| Index label | `TOOL 3 / 7` or `STEP 03 / 05`, consistent within a deck |

Body copy is support, not a second idea. If a slide needs a paragraph, it needs
two slides.

Wrap code by hand at a natural break, never mid-argument:

```python
code=["claude mcp add --transport http figma-dev-",
      "mode-mcp-server http://127.0.0.1:3845/mcp"]
```

## Caption structure

1. Hook. Same promise as the cover, one or two lines.
2. Context. Why this matters now.
3. Breakdown. The numbered list, condensed from the slides.
4. Takeaway. The one action.
5. Question. A real question with an obvious answer.
6. Hashtags. 5 to 8.

```
Seven MCP servers that turn Claude from a guesser into something that can
actually see your app.

Most Claude setups are blind. It writes code from docs and hopes it matches
your codebase. These fix that.

1. Chrome DevTools MCP. Reads the live DOM and console.
2. Figma MCP. Pulls real tokens from Dev Mode.
3. Context7. Current library versions, not 2023 syntax.
4. Playwright. Clicks through the flow and catches broken states.
5. GitHub. Branch, commit, and open the PR from the chat.

Install only the ones your current bottleneck needs. Running all seven is how
you end up with a slow agent and no idea which one is the problem.

Which of these would fix your biggest bottleneck?

. . .

#BuildInPublic #AIEngineering #AgenticAI #MCP #ClaudeCode #LocalAI
```

Note the `. . .` spacer between body and hashtags. It keeps the caption readable
when Instagram truncates at roughly 125 characters.

## Hashtags

Five to eight. One wide for reach, the rest narrow enough to be worth following.

Good: `#MCP`, `#ClaudeCode`, `#AgenticAI`, `#n8nAutomation`, `#AIEngineering`
Avoid: `#ai`, `#tech`, `#love`, `#explore`, `#reels`, `#viral`

Match hashtags to the account. Rotate the wide tag, keep the narrow ones stable
so the account accumulates topical authority.

## Voice

Consistent across every post:

- First person, results framed. "I run this every morning."
- Concrete over aspirational. Real numbers, real commands, real file names.
- Confident, not defensive. If a claim is arguable, state it and show the proof.
- Never claim a result you did not measure.

## Filenames

Kebab-case, no dates inside the slug, no emoji.

```
2026-10-20-7-tools-vibe-coding/
2026-10-24-most-claude-hacks-are-fake/
```
