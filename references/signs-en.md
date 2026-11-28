# Signs of AI writing: English checklist

Condensed from [Wikipedia: Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing), version of 2026-11-15 ([oldid 1385842594](https://en.wikipedia.org/w/index.php?title=Wikipedia:Signs_of_AI_writing&oldid=1385842594)). Explanations are paraphrased; word lists are as on the page. The page describes Wikipedia articles, so the sections on citations and markup matter most for sourced or encyclopedic text.

The page itself warns that these are signs of a problem, not the problem. One flagged word is not a verdict; density and combination are. Fix the underlying vagueness, not just the word.

## Contents

1. Content
2. Language and grammar
3. Style and formatting
4. Chatbot residue
5. Citations and links
6. What is not a sign

---

## 1. Content

| Sign | Watch for | Fix |
|---|---|---|
| Inflated significance and legacy | stands/serves as; is a testament/reminder; a crucial/pivotal/vital/significant/key role/moment; underscores/highlights its importance; reflects broader; symbolizing its ongoing/enduring/lasting; setting the stage for; marking/shaping the; represents/marks a shift; key turning point; evolving landscape; focal point; indelible mark; deeply rooted; has shaped conversations/discussions/debate about | State what actually happened or changed, with figures. Otherwise cut |
| Name-dropping coverage and records | independent coverage; local/regional/national media outlets; trade publications; cited/featured/profiled in; records/databases/listings identify X as; is listed in; maintains an active social media presence | Cite the specific source for the specific claim, or drop it |
| Superficial "-ing" analysis | sentence-final highlighting/underscoring/emphasizing…; ensuring…; reflecting/symbolizing…; contributing to…; cultivating/fostering…; encompassing…; enhancing…; valuable insights; align/resonate with | Delete the tail, or make it a sentence with evidence |
| Vague connection | in connection with/to; connected with/to; in association with; (closely/widely) associated with | Name the relation: founded, funded, studied under, sued |
| Weasel attribution | industry reports; observers have cited; experts argue; some critics argue; several sources (when one is cited); "such as" before a complete list | Name who said it, or own the claim |
| Formulaic challenges and outlook | Despite its…, X faces several challenges…; Despite these challenges; Challenges and Legacy; Future Outlook | Describe real problems where they belong; no upbeat speculation |
| Reflex sections | "Awards and recognition", "Recognition", "X and Y" headings | Only sections the material needs |
| Promotional tone (common 2023–2025, still seen) | boasts a; vibrant; rich; profound; enhancing; showcasing; exemplifies; commitment to; natural beauty; nestled; in the heart of; groundbreaking; renowned; featuring; diverse array; seamless | Neutral description |

## 2. Language and grammar

**AI vocabulary.** One or two are coincidence; many of them, many times, is one of the strongest signs.

- Core list: Additionally (especially to open a sentence), align with, boasts (= has), bolstered, crucial, deep dive, delve, emphasizing, enduring, enhance, fostering, garner, highlight (verb), interplay, intricate/intricacies, key, landscape (abstract), meticulous/meticulously, pivotal, robust, showcase, tapestry (abstract), testament, underscore (verb), valuable, vibrant.
- 2025–2026 models: emphasizing, enhance, highlighting, showcasing; then challenge, clearer, dependable, echoed, foster, leverage, matters, multifaceted, practical, prioritize, quietly, steady, universally. Grok: causal, empirical, correlate.

**Avoiding "is" and "has".** serves as, stands as, marks, functions as, operates as, represents; boasts, features, maintains, offers; "ventured into politics as a candidate" for "was a candidate". Use is/has/was.

**Negative parallelism.**
- "not only… but also…"; "it's not just X, it's Y"
- "it's not X, it's Y"; "no X, no Y, just Z"
- "Y rather than X" (common in recent output)

Use contrast only when the reader really holds the opposite view.

**Rule of three.** "adjective, adjective, adjective", "phrase, phrase, and phrase" to look thorough. List what is really there: one, two or five items.

**Rhythm.** Since mid-2026: very regular sentences of 8–20 words, heavy use of periods and commas. Vary length.

**Stiff synonyms.** authored, relocated, utilized, attempted, passed away → wrote, moved, used, tried, died.

**Synonym cycling** (older models): avoiding repeating a word by rotating synonyms. Repeating the right term is fine.

## 3. Style and formatting

- Title Case In Headings → sentence case.
- Bold scattered through prose; bold made with stray asterisks.
- Inline-header lists ("**Topic:** text") used for everything.
- Emoji at the start of headings or list items.
- Wrong heading levels: several H1s, or an H1 that repeats the title.
- Markdown syntax (`#`, `**`, `---`, `[text](url)`, triple backticks) where it won't render: email, Word, plain text.
- Curly quotes “ ” ’ mixed with straight ones. Be consistent with the destination.
- Em dashes: older models (2022 to September 2026) used spaced em dashes in place of commas, colons and parentheses for a punchy effect. Since September 2026 some models avoid dashes entirely. Use the dash where it is the right mark; don't seed it and don't ban it.

## 4. Chatbot residue

- Collaborative chatter: "Certainly!", "Of course!", "You're absolutely right!", "I hope this helps", "let me know", "Would you like…", "is there anything else", "Here is a…".
- Email template lines: "I hope this message finds you well", "Please don't hesitate to reach out".
- Placeholders: [Your Name], [Your Email Address], (Add URL here), (If available), 2026-XX-XX, INSERT_SOURCE_URL_##, PASTE_…_URL_HERE, example.com/source1.
- Hedging about sources:
  - "While specific details are limited/scarce…"
  - "not widely available/documented/disclosed"
  - "in the provided/available sources"
  - "based on available information"
  - "maintains a low profile"
- Mid-2026 hedges: "should be treated as… rather than…", "does not by itself establish…", "should not be confused with…".
- Didactic disclaimers: "It's important to note that…".
- Knowledge cutoff and refusal: "as of my last knowledge update", "as an AI language model", "I'm sorry, but I can't…".
- Section summaries: "In summary", "In conclusion", "Overall," followed by a restatement.
- Abrupt cut-offs mid-sentence.

## 5. Citations and links

- Dead or non-existent URLs; invalid ISBN checksums; DOIs that don't resolve or lead to unrelated papers; book citations with no page numbers or with pages that don't support the claim.
- Tracking parameters: `utm_source=chatgpt.com`, `utm_source=openai`, `utm_source=copilot.com`, `referrer=grok.com`. Remove them.
- Artifacts: `contentReference[oaicite:1]`, `turn0search0`, "↩" return marks.
- Rule: never cite what you have not verified.

## 6. What is not a sign

Do not "fix" these:

- Perfect grammar
- Formal or academic prose
- Plain or "bland" prose
- A mix of casual and formal registers
- Transition words in moderation ("however", "because", "consequently")
- Unsourced statements in genres that don't cite

Features more typical of human writing, worth keeping where true:

- Simple "there is", "it has"
- Plain verbs
- Definite claims ("the first", "the only", "one of the best")
- Real qualifiers ("very", "perhaps", "tends to")
- The occasional wordy phrase ("in order to", "the fact that")
