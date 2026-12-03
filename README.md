# Human writing

Скилл для ИИ-агентов (Claude Code, claude.ai и других): письма, отчёты, посты и документы на русском и английском без признаков машинного текста. Внутри чек-листы признаков ИИ-текста для обоих языков, сканер и порядок работы от сбора фактов до проверки черновика. Дальше по-английски.

An agent skill for writing and editing documents in English and Russian without the usual signs of AI text: inflated significance, "not X but Y", stock vocabulary, commentary tails, bold on every line, "In conclusion" paragraphs, chatbot leftovers.

The skill applies to anything written for people to read: letters and emails, reports, proposals, posts, meeting notes, README files, Word and Google Docs, slide text. It does not apply to code or to ordinary chat replies.

Three things set it apart from similar skills:

- It covers Russian as well as English. The Russian checklist is written from Russian AI output, not translated from the English one, so it includes канцелярит, calques from English and the dash and quotation habits specific to Russian.
- It covers writing from scratch as well as editing. The workflow starts with collecting facts, names and numbers, because the common cause of AI-sounding text is a missing concrete point, not a wrong word.
- It ships a scanner, `scripts/check_text.py`, that reads a draft (or a Word, ODT or HTML file) and lists the phrases worth a second look.

## What is inside

| File | What it does |
|---|---|
| `SKILL.md` | The skill itself: when it applies, the five-step workflow, the writing principles, limits |
| `references/signs-en.md` | English checklist: content, vocabulary and grammar, formatting, chatbot residue, citations, and what is not a sign |
| `references/signs-ru.md` | Russian checklist: пафос, слова-маркеры, канцелярит, кальки, оформление, концовки, ритм, и что признаком не является |
| `scripts/check_text.py` | Scanner for both languages; Python 3 standard library only |
| `scripts/test_check_text.py` | Unit tests for the scanner |
| `.claude-plugin/` | Manifests that let Claude Code install the repository as a plugin |

## Installation

**Claude Code, as a plugin.** In a Claude Code session:

```text
/plugin marketplace add alinatopchy/human-writing
/plugin install human-writing@human-writing
```

**Claude Code, as a plain skill.** Clone the repository into your skills folder and start a new session:

```bash
git clone https://github.com/alinatopchy/human-writing.git ~/.claude/skills/human-writing
```

Either way the skill is picked up whenever a task involves writing a document; you can also call it with `/human-writing`.

**Claude.ai and Claude Desktop.** Download `human-writing.zip` from the [latest release](https://github.com/alinatopchy/human-writing/releases/latest) and upload it in Customize → Skills (the "+" button → Create skill → Upload a skill). The archive contains one folder, `human-writing`, with `SKILL.md` inside, which is the layout claude.ai expects. GitHub's "Download ZIP" button wraps the files in a folder with a different name and does not match that layout.

**Other agents.** Any agent that reads skills from a folder with a `SKILL.md` can use this one. Put the folder where that agent looks for skills.

## How it works

1. Gather the concrete material: who the reader is, what they need, and the facts, numbers, names and dates the text should contain. If something is unknown, the agent asks or leaves it out instead of filling the gap with general statements.
2. Write the draft following the principles in `SKILL.md`: plain verbs, named relationships, real attribution, structure that follows the content, no closing paragraph that repeats the text.
3. Check the draft against the checklist for its language and run the scanner.
4. Revise by rewriting each flagged sentence around its concrete point, or cutting it.
5. Deliver the document itself, with no report attached unless asked.

When the skill edits text a person wrote, it keeps their voice, terms and structure and changes only what the checklist flags. An explicit request from the user wins over the skill: if you ask for a bulleted list with bold labels, you get one.

## The scanner

```bash
python3 scripts/check_text.py draft.md
```

Several files can be given at once. Text that is not in a file yet can be piped in with `-` as the file name:

```bash
pbpaste | python3 scripts/check_text.py -
```

It reads `.md`, `.txt`, `.docx`, `.odt` and `.html` anywhere; `.doc` and `.rtf` only on macOS, where it uses the system `textutil`. It tells Russian from English by the share of Cyrillic letters and reports pattern hits by category with line numbers and context, typography notes (Title Case headings, mixed quotes, too many em dashes, a hyphen used as a dash in Russian, bold density, emoji in headings), a note on sentence rhythm when the lengths are suspiciously even, and runs of three or more sentences that open with the same word.

The scanner has unit tests:

```bash
python3 -I scripts/test_check_text.py
```

The scanner finds words, not problems. A single "however" or a dash that Russian grammar requires is fine. Every hit needs a human (or an agent reading in context) to decide.

## What it looks for

English, from `references/signs-en.md`:

- Staging instead of stating: one-line closers ("Let that sink in."), run-ups before the point ("Here's the thing", "Let's dive in"), sayings that sound deep ("At its core"), arguing with an objection nobody raised ("I'm not saying…", "To be clear").
- Inflated significance: "serves as a testament", "pivotal role", "underscores its importance", "evolving landscape".
- Vague connection and weasel attribution: "associated with", "experts argue", "industry reports".
- Commentary tails: a sentence that ends with ", highlighting the importance of…".
- Negative parallelism and reflexive triads: "it's not just X, it's Y"; three adjectives where one would do.
- Formatting by rule: Title Case headings, bold scattered through prose, inline-header lists, emoji in headings.
- Chatbot residue: "Certainly!", "I hope this helps", "[Your Name]", "as of my last update", "while specific details are limited".
- Citation problems: tracking parameters such as `utm_source=chatgpt.com`, unverifiable DOIs and URLs.

Russian, from `references/signs-ru.md`:

- Постановка вместо сути: концовки-удары («Вдумайтесь.», «И это главное.»), разгон перед мыслью («Дело в том, что…», «Скажу честно»), псевдоглубина («По сути, вопрос в том…»), спор с воображаемым оппонентом («Я не говорю, что…»).
- Пафос и значимость: «играет ключевую роль», «является неотъемлемой частью», «подчёркивает важность», «в современном мире», «трудно переоценить».
- Слова-маркеры: «стоит отметить», «важно отметить», «кроме того» opening every paragraph, «данный», «в рамках», «комплексный подход».
- Канцелярит: «осуществлять», «представлять собой», «в целях реализации», chains of verbal nouns («осуществление контроля за выполнением»).
- Конструкции: «не просто X, а Y», «не только…, но и…» in every paragraph, triads, tails such as «…, что свидетельствует о…», a «Перспективы» section with an upbeat ending.
- Кальки с английского: «адресовать проблему», «сделать разницу», «в конце дня», «вызовы» for every kind of difficulty.
- Оформление: Title Case in Russian headings, «ёлочки» mixed with straight quotes, dashes where a comma belongs, a hyphen in place of a dash.
- Концовки: «В заключение», «Подводя итог», «Таким образом, можно сделать вывод», a final paragraph that restates the text.

Each sign carries a strength mark: a staged run-up or a repeating closer justifies a change on one sighting; a lone qualifier or passive sentence only in company with other signs. Both checklists end with a section on what is not a sign: correct grammar, formal register, plain prose and transition words in moderation.

## Limits

The skill makes text clearer and more specific. It does not guarantee that a text will pass as human-written or get through AI detectors, and it should not be presented as doing so.

## Sources and related work

- [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing), the field guide maintained by Wikipedia editors. The English checklist is condensed from it.
- [blader/humanizer](https://github.com/blader/humanizer), MIT, a skill built on the same guide that rewrites existing English text and documents 26 patterns in depth. The first version of human-writing was written without it; version 2 added the staging patterns (closers, run-ups, sayings, arguing with no one) and a few others following humanizer's list, in our own words and with our own examples. The two differ in scope: Russian, a scanner, and a workflow that starts before the first draft.
- The Russian checklist also draws on articles from vc.ru and Т—Ж listed at the top of `references/signs-ru.md`.

## License

MIT. See `LICENSE`. The plugin icon uses the "writing" glyph from [Tabler Icons](https://github.com/tabler/tabler-icons), MIT License, Copyright (c) 2020-2026 Paweł Kuna.
