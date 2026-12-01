#!/usr/bin/env python3
"""Quick scan of a text for typical signs of AI writing (English + Russian).

Usage:
    python3 check_text.py FILE [FILE ...]
    python3 check_text.py -              # read text from stdin

Word and other formats: on macOS .docx/.doc/.rtf/.odt/.html are converted with
`textutil`. Elsewhere (for example in claude.ai) .docx, .odt and .html are read
with the Python standard library; .doc and .rtf need converting first.
Hits are candidates, not verdicts: judge each one in context.
See ../references/signs-en.md and ../references/signs-ru.md for the reasoning.
"""
import html
import re
import shutil
import statistics
import subprocess
import sys
import zipfile
from pathlib import Path

MAX_HITS_PER_CATEGORY = 15

PATTERNS = {
    # ---------- English ----------
    "EN: inflated significance": [
        r"\b(stands?|serves?|served) as\b",
        r"\b(is|was|remains|stands as) a (testament|reminder)\b",
        r"\b(crucial|pivotal|vital|key|significant) (role|moment)\b",
        r"\b(underscores?|underscoring|highlights?|highlighting)\b[^.]{0,30}\b(importance|significance)\b",
        r"\breflects? (a )?broader\b",
        r"\b(enduring|lasting|ongoing) (legacy|impact|significance|importance)\b",
        r"\bsetting the stage\b",
        r"\b(marks?|represents?|marked|represented) a (shift|turning point)\b",
        r"\bevolving landscape\b",
        r"\bindelible mark\b",
        r"\bdeeply rooted\b",
        r"\bfocal point\b",
        r"\bshaped (the )?(conversations?|discussions?|debates?)\b",
    ],
    "EN: AI vocabulary": [
        r"(^\s*|[.!?]\s+)additionally\b",
        r"\balign(s|ed)? with\b",
        r"\bboasts?\b",
        r"\bbolster(ed|s|ing)?\b",
        r"\bcrucial\b",
        r"\bdeep dive\b",
        r"\bdelv(e|es|ed|ing)\b",
        r"\benhanc\w*",
        r"\bfoster\w*",
        r"\bgarner\w*",
        r"\bhighlight(s|ed|ing)\b",
        r"\binterplay\b",
        r"\bintricac\w*|\bintricate\b",
        r"\blandscape\b",
        r"\bmeticulous\w*",
        r"\bpivotal\b",
        r"\brobust\b",
        r"\bshowcas\w*",
        r"\btapestry\b",
        r"\btestament\b",
        r"\bunderscor\w*",
        r"\bvibrant\b",
        r"\bleverag\w*",
        r"\bmultifaceted\b",
        r"\bseamless\w*",
        r"\brealm\b",
        r"\bnestled\b",
        r"\bgroundbreaking\b",
        r"\brenowned\b",
        r"\bvaluable insights?\b",
        r"\bquietly\b",
    ],
    "EN: '-ing' commentary tail": [
        r",\s+(highlighting|underscoring|emphasizing|reflecting|symbolizing|showcasing|ensuring|"
        r"contributing to|fostering|cultivating|enhancing|solidifying|cementing)\b",
    ],
    "EN: negative parallelism": [
        r"\bnot only\b",
        r"\bnot just\b",
        r"\b(it'?s|it is|this is|that'?s) not\b[^.]{0,60}[,;—–]\s*(it'?s|it is|but)\b",
        r"\brather than\b",
    ],
    "EN: vague attribution / connection": [
        r"\b(experts|observers|critics|scholars|analysts|industry reports?)\s+"
        r"(say|argue|note|suggest|have cited|believe|agree)\b",
        r"\bsome (critics|experts|observers)\b",
        r"\bin connection (with|to)\b",
        r"\b(closely |widely |particularly )?associated with\b",
    ],
    "EN: chatbot residue": [
        r"\b(certainly|of course|great question|absolutely)!",
        r"\bI hope this (helps|message finds you well|email finds you well|finds you well)\b",
        r"\b(please )?(don'?t|do not) hesitate to\b",
        r"\blet me know if\b",
        r"\bwould you like (me )?to\b",
        r"\bas of my (last|latest) (knowledge |training )?update\b",
        r"\bas an AI\b",
        r"\bit'?s important to note\b",
        r"\bbased on (the )?available information\b",
        r"\bwhile specific details are\b",
        r"\bnot widely (available|documented|disclosed)\b",
        r"\bshould not be confused with\b",
        r"\bdoes not (by itself )?establish\b",
    ],
    "EN: formulaic endings / outlook": [
        r"^\s*(in summary|in conclusion|overall|ultimately)\b",
        r"\bfuture outlook\b",
        r"\bdespite (its|these|the)\b[^.]{0,80}\bchallenges\b",
    ],
    "EN: staging": [
        # one-line closers that restate the point
        r"\blet that sink in\b",
        r"\bread that again\b",
        r"\bthat('s| is) the (real |whole )?(win|point|case|lesson)\b",
        r"\bthat distinction matters\b",
        r"\bthe message (was|is) clear\b",
        r"\b(this|that|it) (shows|is) (the importance of|a lesson in)\b",
        # staged run-up before the point
        r"\blet'?s (dive|dig|jump) in\b",
        r"\blet'?s (break this down|explore|get into|be honest|be real)\b",
        r"\bhere'?s (the thing|the deal|the catch|what you need to know)\b",
        r"\bthe thing is\b",
        r"\bwithout further ado\b",
        r"\breal talk\b",
        r"(^|[.!?]\s+)(honestly|look)\?",
        r"\bthe (hard|tricky|interesting|important|new|best|real) part is\b",
        r"\bthe part (that matters|people miss|people (drop|forget|skip)|worth \w+)\b",
        # sayings that sound deep
        r"\bat its core\b",
        r"\bthe real question is\b",
        r"\bwhat really matters\b",
        r"\bthe heart of the matter\b",
        r"\bthe deeper (issue|question|problem|truth)\b",
        r"\bis the (language|currency|architecture) of\b",
        r"\bbecomes a trap\b",
        r"(^|[.!?]\s+)fundamentally,",
        # arguing with no one
        r"\bi'?m not (saying|arguing)\b",
        r"\bto be clear\b",
        r"\bdon'?t get me wrong\b",
        r"\bthis (is not|isn'?t) (mainly |just |only )?(about|to say)\b",
        r"\bsome (might|may|would|will) (say|argue|object)\b",
        r"\bone might be tempted\b",
        r"\ba tempting approach\b",
        r"\byou might think\b",
        r"\bit would be easy to\b",
    ],
    # ---------- Russian ----------
    "RU: пафос и значимость": [
        r"\bигра\w*\s+(ключев|важн|решающ|значим|огромн|центральн)\w*\s+рол\w*",
        r"\bнеотъемлем\w*\s+част\w*",
        r"\bзанима\w*\s+особ\w*\s+мест\w*",
        r"\bслуж\w*\s+(ярк\w*\s+)?(пример\w*|свидетельств\w*|напоминани\w*)",
        r"\bподч[её]рк\w*\s+(важност|значимост|рол)\w*",
        r"\bоткрыва\w*\s+нов\w*\s+(горизонт|возможност|перспектив)\w*",
        r"\bнеизгладим\w*",
        r"\bтрудно переоценить\b",
        r"\bв современном мире\b",
        r"\bв эпоху\b",
        r"\bстремительно меняющ\w*",
        r"\bна сегодняшний день\b",
        r"\bбогат\w*\s+(истори|наследи|традиц)\w*",
        r"\bмногогранн\w*",
        r"\bуникальн\w*",
        r"\bпоистине\b",
    ],
    "RU: слова-маркеры": [
        r"\b(стоит|важно|необходимо|следует)\s+(отметить|подчеркнуть|учитывать|помнить|понимать)\b",
        r"\b(кроме того|более того|помимо этого|в свою очередь)\b",
        r"\bключев\w*",
        r"\bкомплексн\w*",
        r"\bвсесторонн\w*",
        r"\bэффективн\w*",
        r"\bширок\w*\s+спектр\w*",
        r"\bгармоничн\w*",
        r"\bбесшовн\w*",
        r"\bсинерги\w*",
        r"\bтрансформаци\w*",
        r"\bраскры\w*\s+(свой\s+|ваш\s+|их\s+)?потенциал\w*",
        r"\b(погруз|окун)\w*\s+в\b",
        r"\bдавайте\s+(разбер|рассмотр|погруз)\w*",
        r"\bв данной\s+(статье|работе)\b",
        r"\bданн(ый|ая|ое|ого|ой|ом|ому)\b",
        r"\bосуществл\w*",
        r"\bв рамках\b",
        r"\bпредставля\w*\s+собой\b",
        r"\bспособству\w*",
        r"\bпозволя\w*\s+(эффективно|быстро|легко|значительно)",
    ],
    "RU: канцелярит": [
        r"\bв целях\b",
        r"\bвышеизложенн\w*",
        r"\bоптимизаци\w*\s+процесс\w*",
        r"\bвовлеч[её]нност\w*|\bвовлечени\w*",
    ],
    "RU: конструкции": [
        r"\bне просто\b[^.]{0,60}?,\s*а\b",
        r"\bэто не\b[^.]{0,60}?\s[—–-]\s*это\b",
        r"\bне только\b",
        r",\s*(подч[её]ркивая|демонстрируя|открывая|обеспечивая|отражая|символизируя)\b",
        r",\s*что\s+(свидетельствует|делает|подч[её]ркивает|позволяет)\b",
        r"\b(эксперты|специалисты|исследователи|уч[её]ные|многие)\s+"
        r"(считают|отмечают|утверждают|полагают|сходятся)\b",
        r"\bисследования показывают\b",
        r"\bсвязан\w*\s+с\b",
        r"\bассоциир\w*\s+с\b",
        r"\bнесмотря на\b[^.]{0,80}\bвызов\w*",
        r"\bи это не случайно\b",
    ],
    "RU: кальки с английского": [
        r"\bэто (не )?про\b",
        r"\bадресова\w*\s+(вопрос|проблем)\w*",
        r"\bсдела\w*\s+разниц\w*",
        r"\bв конце дня\b",
        r"\bзастанет вас\b",
        r"\bне стесняйтесь\b",
        r"\bбуду рад\w*\s+помочь\b",
    ],
    "RU: чат-бот в тексте": [
        r"\b(конечно|отличный вопрос|безусловно)!",
        r"\bнадеюсь,? это (поможет|было полезно)\b",
        r"\bесли (у вас )?остались вопросы\b",
        r"\bхотите,? (я|чтобы я)\b",
        r"\bниже представлен\w*",
        r"\bна момент (моего )?последнего обновления\b",
        r"\bкак языковая модель\b",
        r"\bпо имеющимся данным\b",
        r"\bподробн\w*\s+информаци\w*\s+(нет|отсутствует|ограничена)\b",
    ],
    "RU: концовки": [
        r"\b(в заключение|подводя итог\w*|таким образом|в конечном (сч[её]те|итоге)|в целом)\b",
        r"\bбудущее за\b",
        r"\bглавное\s+[—–-]\s+помнить\b",
    ],
    "RU: постановка": [
        # концовки-удары
        r"\bвдумайтесь\b",
        r"\bи это главное\b",
        r"\bвот и вс[её]\b",
        r"\bи точка\b",
        r"\bвот (в ч[её]м|где) (суть|дело|разница|фокус)\b",
        r"\bэто и есть\b",
        r"\bважно одно\b",
        # разгон перед мыслью
        r"\bдело в том, что\b",
        r"\bскажу (честно|прямо|сразу)\b",
        r"\bбудем честны\b",
        r"\bдавайте начистоту\b",
        r"\bзнакомая (сцена|ситуация|картина)\b",
        r"\bвот в ч[её]м (штука|фишка|загвоздка)\b",
        r"\bсамое (интересное|важное|главное) (в том|здесь|тут|дальше)\b",
        # псевдоглубина
        r"\bпо сути,? вопрос в том\b",
        r"\bпо большому сч[её]ту\b",
        r"\bесли копнуть глубже\b",
        r"\bэто (не инструмент|не техника|не метод), а\b",
        r"[—–-]\s*это язык\b",
        # спор с воображаемым оппонентом
        r"\bя не (говорю|утверждаю), что\b",
        r"\bкто-то (возразит|скажет|спросит)\b",
        r"\bможно (было бы )?возразить\b",
        r"\bне поймите (меня )?неправильно\b",
        r"\bречь не о том\b",
        r"\bэто не (значит|означает), что\b",
    ],
    # ---------- Both ----------
    "Placeholders and AI artifacts": [
        r"\[(your|ваш|ваше|ваша|название|имя|name|company|дата|date|insert|вставьте)[^\]]*\]",
        r"\b20\d\d-[Xx]{2}-[Xx]{2}\b",
        r"\bINSERT_\w+",
        r"\bPASTE_\w+",
        r"example\.com/\w+",
        r"utm_source=(chatgpt\.com|openai|copilot\.com)",
        r"referrer=grok\.com",
        r"contentReference\[oaicite",
        r"\boaicite\b",
        r"\bturn\d+search\d+\b",
        r"↩",
    ],
}

COMPILED = {cat: [re.compile(p, re.IGNORECASE | re.MULTILINE) for p in pats]
            for cat, pats in PATTERNS.items()}

EMOJI = re.compile(r"[\U0001F300-\U0001FAFF☀-➿⭐✅]")
HEADING = re.compile(r"^\s*#{1,6}\s+(.*)$")
SMALL_WORDS = {"a", "an", "the", "and", "or", "but", "of", "in", "on", "at", "to",
               "for", "by", "with", "from", "as", "vs", "is"}


CONVERTIBLE = {".docx", ".doc", ".rtf", ".odt", ".html", ".htm"}


def xml_text(path, member, paragraph_tags):
    """Text of a zipped XML document (.docx, .odt), one paragraph per line."""
    with zipfile.ZipFile(path) as z:
        xml = z.read(member).decode("utf-8", errors="replace")
    xml = re.sub(rf"</(?:{paragraph_tags})>", "\n", xml)
    xml = re.sub(r"<(?:w:tab|text:tab)\b[^>]*/>", "\t", xml)
    xml = re.sub(r"<(?:w:br|text:line-break)\b[^>]*/>", "\n", xml)
    xml = re.sub(r"<text:s\b[^>]*/>", " ", xml)
    return html.unescape(re.sub(r"<[^>]+>", "", xml)).strip()


def html_text(source):
    source = re.sub(r"(?is)<(script|style)\b.*?</\1>", "", source)
    source = re.sub(r"(?i)<br\s*/?>|</(?:p|div|li|h[1-6]|tr|blockquote)>", "\n", source)
    text = html.unescape(re.sub(r"<[^>]+>", "", source))
    return re.sub(r"\n[ \t]*(?:\n[ \t]*)+", "\n\n", text).strip()


def load(path):
    if path == "-":
        return sys.stdin.read()
    p = Path(path)
    suffix = p.suffix.lower()
    if suffix in CONVERTIBLE and shutil.which("textutil"):  # macOS
        return subprocess.run(["textutil", "-convert", "txt", "-stdout", str(p)],
                              capture_output=True, text=True, check=True).stdout
    if suffix == ".docx":
        return xml_text(p, "word/document.xml", "w:p")
    if suffix == ".odt":
        return xml_text(p, "content.xml", "text:p|text:h")
    if suffix in {".html", ".htm"}:
        return html_text(p.read_text(encoding="utf-8", errors="replace"))
    if suffix in {".doc", ".rtf"}:
        sys.exit(f"{p.name}: {suffix} can only be read on macOS. Save it as .docx or plain text.")
    return p.read_text(encoding="utf-8", errors="replace")


def excerpt(line, start, end, width=40):
    left = max(0, start - width)
    right = min(len(line), end + width)
    return ("…" if left else "") + line[left:right].strip() + ("…" if right < len(line) else "")


def scan_patterns(lines):
    results = {}
    for cat, regexes in COMPILED.items():
        hits = set()
        for i, line in enumerate(lines, 1):
            for rx in regexes:
                for m in rx.finditer(line):
                    hits.add((i, m.start(), m.group(0), excerpt(line, m.start(), m.end())))
        if hits:
            results[cat] = sorted(hits)
    return results


def is_title_case(words, russian):
    words = [w for w in words if re.match(r"\w", w)]
    if len(words) < 3:
        return False
    rest = words[1:]
    if russian:
        caps = [w for w in rest if w[0].isupper() and not w.isupper()]
        return len(caps) >= 2 and len(caps) >= len(rest) / 2
    content = [w for w in rest if w.lower() not in SMALL_WORDS]
    caps = [w for w in content if w[0].isupper()]
    return len(content) >= 2 and len(caps) == len(content)


def typography(text, lines):
    notes = []
    cyr = len(re.findall(r"[А-Яа-яЁё]", text))
    lat = len(re.findall(r"[A-Za-z]", text))
    russian = cyr > lat
    words = len(re.findall(r"\w+", text))
    per1k = lambda n: n * 1000 / max(words, 1)

    guillemets = len(re.findall(r"[«»]", text))
    curly = len(re.findall(r"[“”]", text))
    straight = text.count('"')
    if russian and (curly or straight):
        notes.append(f"Кавычки: «» ×{guillemets}, “ ” ×{curly}, \" ×{straight}. "
                     "В русском тексте нужны «ёлочки».")
    if not russian and curly and straight:
        notes.append(f"Quotes: mixed curly ×{curly} and straight ×{straight}. Pick one style.")

    dashes = text.count("—")
    if not russian and per1k(dashes) > 5:
        notes.append(f"Em dashes: {dashes} ({per1k(dashes):.1f} per 1000 words). "
                     "Check each one is the right mark, not a stand-in for a comma or colon.")
    if russian:
        hyphen_as_dash = len(re.findall(r"[А-Яа-яЁё]\s-\s[А-Яа-яЁё]", text))
        if hyphen_as_dash:
            notes.append(f"Дефис вместо тире («слово - слово»): ×{hyphen_as_dash}.")

    bold = len(re.findall(r"\*\*[^*]+\*\*", text))
    if per1k(bold) > 15:
        notes.append(f"Bold: {bold} fragments ({per1k(bold):.0f} per 1000 words). Too much emphasis?")

    for i, line in enumerate(lines, 1):
        m = HEADING.match(line)
        if m:
            heading = m.group(1)
            if is_title_case(heading.split(), russian):
                notes.append(f"L{i}: Title Case heading: {heading.strip()}")
        if re.match(r"^\s*(#{1,6}\s*|[-*•]\s+|\d+[.)]\s+)?\W{0,2}", line) and \
                EMOJI.search(line[:8]):
            notes.append(f"L{i}: emoji at the start of a heading or list item: {line.strip()[:60]}")
    return notes, russian, words


def repeated_openings(text):
    """Words that open three or more consecutive sentences (lists and headings skipped)."""
    body = "\n".join(l for l in text.splitlines()
                     if l.strip() and not re.match(r"^\s*(#|[-*•|]|\d+[.)])", l))
    sentences = [s for s in re.split(r"(?<=[.!?…])\s+", body) if s.strip()]
    openers = []
    for sent in sentences:
        m = re.match(r"\W*(\w+)", sent)
        openers.append(m.group(1) if m else "")
    found, run = [], 1
    for prev, cur in zip(openers, openers[1:]):
        run = run + 1 if cur and cur.lower() == prev.lower() else 1
        if run == 3 and cur not in found:
            found.append(cur)
    return found


def rhythm(text):
    body = "\n".join(l for l in text.splitlines()
                     if l.strip() and not re.match(r"^\s*(#|[-*•|]|\d+[.)])", l))
    sentences = [s for s in re.split(r"(?<=[.!?…])\s+", body) if s.strip()]
    lengths = [len(re.findall(r"\w+", s)) for s in sentences]
    lengths = [n for n in lengths if n > 0]
    if len(lengths) < 8:
        return None
    share = sum(8 <= n <= 20 for n in lengths) / len(lengths)
    note = (f"Sentences: {len(lengths)}, mean {statistics.mean(lengths):.1f} words, "
            f"stdev {statistics.pstdev(lengths):.1f}, {share:.0%} are 8–20 words long.")
    if share > 0.8 or statistics.pstdev(lengths) < 4:
        note += " Very even rhythm: vary sentence length."
    return note


def report(name, text):
    lines = text.splitlines()
    hits = scan_patterns(lines)
    notes, russian, words = typography(text, lines)
    print(f"=== {name} ({words} words, {'Russian' if russian else 'English'}) ===")
    total = 0
    for cat, items in hits.items():
        total += len(items)
        print(f"\n{cat}: {len(items)}")
        for line_no, _, match, ctx in items[:MAX_HITS_PER_CATEGORY]:
            print(f"  L{line_no}: [{match}] {ctx}")
        if len(items) > MAX_HITS_PER_CATEGORY:
            print(f"  … and {len(items) - MAX_HITS_PER_CATEGORY} more")
    if notes:
        print("\nTypography and formatting:")
        for n in notes:
            print(f"  {n}")
    r = rhythm(text)
    if r:
        print(f"\nRhythm: {r}")
    ro = repeated_openings(text)
    if ro:
        print(f"\nRepeated openings (3+ sentences in a row start the same way): {', '.join(ro)}")
    print(f"\nTotal pattern hits: {total} ({total * 1000 / max(words, 1):.1f} per 1000 words). "
          "Hits are candidates; judge each in context.\n")


def main():
    paths = sys.argv[1:]
    if not paths:
        print(__doc__)
        sys.exit(1)
    for path in paths:
        report(path if path != "-" else "stdin", load(path))


if __name__ == "__main__":
    main()
