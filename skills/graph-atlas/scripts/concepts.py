"""Find literal overlap worth reviewing in unlinked Markdown documents."""

import re
from collections import Counter, defaultdict
from itertools import combinations
from math import isqrt
from typing import NamedTuple, Optional

from collect import DEFINITION, INLINE, LABEL_TEXT, visible_lines
from topic_examples import CODE, MAX_CASES, Examples, example_row


MAX_SPELLINGS = 256
MAX_TERM = 80
MAX_LINE = 4096
MAX_EXCERPT = 240
MAX_TERMS = 50_000
MAX_EXPANSIONS = 25_000
MAX_PAIRS = 200
MAX_MATCHES = 4
# One explicit term may fill the review queue, never an arbitrary prefix of its pairs.
MAX_ALIAS_FILES = (1 + isqrt(1 + 8 * MAX_PAIRS)) // 2
MAX_POSTINGS = 8
# Separate space for inline technical spellings preserves the ordinary term budget.
MAX_NOTATIONS = 512
ORDER = {"alias": 0, "citation": 1, "notation": 2, "example": 3, "identifier": 4, "term": 5}
LONG_BODY = 800
CONTEXT_STEP = 4096

HEADING = re.compile(r" {0,3}#{1,6}(?:\s|$)")
NUMBERED = re.compile(r"(?<![\w/.-])(?:ADR|RFC|PEP)[ -]\d{1,8}(?!\w|[.-]\w)")
TITLE = re.compile(r"[*_`]{0,3}((?:ADR|RFC|PEP)[ -]\d{1,8})[*_`]{0,3}(?=\s|:|$)")
UNDERLINE = re.compile(r" {0,3}(?:=+|-+)\s*$")
TEMPLATE_LINE = re.compile(r"\s*(?:\{\{[^{}]*\}\}|\{#.*#\}|\{%[^{}]*%\})\s*")
OPTION = re.compile(r"[a-z]+(?:-[a-z0-9]+)+")
MARKUP = re.compile(rf"!\[{LABEL_TEXT}*\](?:\([^)]*\)|\[[^\]]*\])?|(?:https?|ftp)://\S+|<[^<>]+>", re.I)
CONTROL = re.compile(r"[\x00-\x1f\ud800-\udfff\ufffe\uffff]")
WORD = re.compile(r"\w+(?:(?:[.-]|::)\w+)*")
STRUCTURED = re.compile(r"[._:-]|[a-z][A-Z]|[A-Z]{2}[a-z]|[a-zA-Z]\d")
INLINE_NAME = re.compile(r"(?<![`\\])(`[.\w-]{2,48}`)(?!`)")
NOTATION = re.compile(INLINE_NAME.pattern + r"\s+([a-zA-Z]{5,28})(?!\w|[.-]\w)")
QUALIFIER = re.compile(
    r"\b(?:not|never|no|without|unless|except|only|if|cannot|warning|deprecated|forbidden)\b"
    r"|n['’]t\b|않|아니|경우|금지|제외|주의|예외|불가|없", re.I)
DEFINES = re.compile(r"\b(?:means?|define[ds]?|refers? to|is (?:a|an|the))\b|[:=]|정의|의미|이다|입니다", re.I)
GENERIC = set("""
    against all among and any are because but can did does down else end even every few first for get had has how its
    just last let may new not now off one our out own see set some still the them too two use was
    way well were who why yet additional available background conclusion development installation
    instructions introduction preparation recommendation requirements repository
    about above after also always another application before below between both build change changes
    check code common configuration could data default description detail details document documentation
    documents during each example examples false file files following from have here implementation
    information input into item json link links list main more name must none note notes
    null only other output page path per please read readme reference references related return same sample
    section should show source status such system test text than that their then these they this through
    title true type under update used user uses using value values what when where which will with
    without would your api html http https todo
    경우 공통 그리고 기타 다음 대한 문서 방법 사용 설명 아래 관련 예시 예제 위의 위한 이름 정보 참고 파일 합니다
""".split())


def _spelling(value):
    if (not isinstance(value, str) or not 1 <= len(value) <= MAX_TERM
            or not value.isprintable() or not re.search(r"\w", value)):
        raise ValueError(f"Alias spellings need 1–{MAX_TERM} printable characters including a word character")
    return " ".join(value.casefold().split())


def _aliases(aliases):
    if aliases is None:
        return None, {}
    if not isinstance(aliases, dict):
        raise ValueError("Expected an object mapping canonical terms to lists of aliases")
    names = {}
    remaining = MAX_SPELLINGS
    for canonical, variants in aliases.items():
        if not isinstance(variants, list):
            raise ValueError("Expected a list of synonyms for each canonical term")
        remaining -= len(variants) + 1
        if remaining < 0:
            raise ValueError(f"Supply at most {MAX_SPELLINGS} canonical and alternate spellings combined")
        for value in [canonical, *variants]:
            spelling = _spelling(value)
            if names.setdefault(spelling, canonical) != canonical:
                raise ValueError("Ambiguous alias spelling belongs to multiple canonical terms")
    if not names:
        return None, {}
    # Longer literals win at the same position. Never interpret alias text as a pattern.
    forms = [re.escape(name).replace(r"\ ", r"\s+") for name in sorted(names, key=lambda s: (-len(s), s))]
    particles = r"은|는|이|가|에|의|을|를|과|와|도|만|로|으로|에서|에는|에서는|이다|입니다"
    pattern = r"(?<![\w.-])(?:" + "|".join(forms) + r")(?=(?:" + particles + r")?(?!\w|[.-]\w))"
    return re.compile(pattern, re.I), names


def _body(text, skipped, titles):
    lines = text.splitlines()
    front = 0
    if lines and lines[0] in ("---", "+++"):
        front = next((i + 1 for i in range(1, len(lines)) if lines[i] == lines[0]), 0)
    # Title markup and removed comments must never join fragments into an address.
    for number, line in visible_lines(text.replace("<!--", "…<!--"), headings=True, literal_headings=True):
        if number <= front or not line.strip():
            continue
        heading = HEADING.match(line)
        underline = lines[number] if number < len(lines) else ""
        if heading or UNDERLINE.fullmatch(underline):
            # An address identifies a document only in a level-one title.
            # Do not index the rest of that title as shared prose.
            atx = re.match(r" {0,3}#\s+", line)
            if atx or (not heading and underline.strip().startswith("=")):
                title = TITLE.match(line[atx.end():] if atx else line.strip())
                if title:
                    titles.append((title[1], number, CONTROL.sub(" ", line.strip())[:MAX_EXCERPT]))
            continue
        if len(line) > MAX_LINE:
            skipped["lines"] += 1
            continue
        if DEFINITION.fullmatch(line) or TEMPLATE_LINE.fullmatch(line):
            continue
        yield number, CONTROL.sub(" ", line.strip())


def _mask(match):
    # Keep offsets into the visible source and prevent a phrase spanning a removed link.
    return "\0" * len(match[0])


def _signals(text, visible, pattern, names):
    # An address remains available even when the user also names an alias.
    for match in NUMBERED.finditer(text):
        yield ("citation", match[0]), match.start()
    if pattern:
        for match in pattern.finditer(text):
            spelling = " ".join(match[0].casefold().split())
            if spelling in names and len(match[0]) <= MAX_TERM:
                yield ("alias", names[spelling]), match.start()
    text = NUMBERED.sub(_mask, visible)
    if "`" in text and unambiguous_ticks(text):
        for item in NOTATION.finditer(text):
            token = item[1][1:-1]
            tail = item[2].casefold()
            if (tail not in GENERIC and any(c.isalpha() for c in token)
                    and (STRUCTURED.search(token) or token.startswith("-") or token.isupper())):
                yield ("inline", item[1] + " " + tail), item.start()
    previous = None
    for match in WORD.finditer(text):
        word = match[0]
        key = word.casefold()
        start, end = match.span()
        if (len(word) > MAX_TERM or key in GENERIC or not any(c.isalpha() for c in word)):
            previous = None
            continue
        quoted = start and text[start - 1] == "`" and text.startswith(("`", "()`"), end)
        # Dotted initials in prose (e.g. or U.S.A.) look like qualified
        # names to WORD. Keep explicit code and calls such as `x.y` or x.y().
        if not quoted and text.startswith(".", end) and re.fullmatch(r"[A-Za-z](?:\.[A-Za-z])+", word):
            previous = None
            continue
        if (len(word) >= 3 and (quoted or STRUCTURED.search(word))) or re.fullmatch(r"[A-Z][0-9]", word):
            yield ("identifier", word), start
            previous = None
            continue
        if len(word) >= 3 and word.isupper():
            yield ("identifier", word), start
        korean = "가" <= word[0] <= "힣"
        if len(word) < (2 if korean else 3):
            previous = None
            continue
        if previous and text[previous.end():start].isspace():
            phrase = previous[0].casefold() + " " + key
            if end - previous.start() <= MAX_TERM:
                yield ("term", phrase), previous.start()
        if not word.isupper() and (len(word) >= (4 if korean else 10) or text[max(0, start - 2):start] == "**"):
            yield ("term", key), start
        previous = match


def _excerpt(line, start):
    if len(line) <= MAX_EXCERPT:
        return line
    width = MAX_EXCERPT - 2
    offset = min(max(0, start - width // 3), len(line) - width)
    return ("…" if offset else "") + line[offset:offset + width] + ("…" if offset + width < len(line) else "")


class _Hit(NamedTuple):
    priority: int
    line: int
    text: str
    again: Optional[int] = None
    visible: str = ""


def unambiguous_ticks(text):
    # Let uncertain Markdown stay available to the ordinary lexical pass,
    # but never infer a spelling from the body of a longer code span.
    return "``" not in text and "\\`" not in text and text.count("`") % 2 == 0


def _distinct(hits):
    """Masked links, hidden comments and clipped ends cannot establish novelty."""
    return hits and len({" ".join(re.sub("[\0…]", " ", (hit.visible or hit.text).casefold()).split())
                         for hit in hits.values()}) > 1


def _notation_matches(index, inline):
    """Require reciprocal evidence in distinct sources. Never chain substitutions."""
    # A saturated competitor is still a potential ambiguity. Its loss of
    # excerpts must never revive a suggestion or an earlier approval.
    uncertain = {form.split()[1] for form, hits in inline.items() if hits is None}
    uncertain.update(term.split()[1] for (kind, term), hits in index.items()
                     if kind == "term" and " " in term and hits is None)
    proposals = {}
    for form, coded in inline.items():
        if not _distinct(coded):
            continue
        token, tail = form.split()
        if tail in uncertain:
            continue
        for path, hit in coded.items():
            # Work only inside the same excerpt, after masking links and aliases.
            words = WORD.findall(CODE.sub(_mask, hit.visible).casefold())
            nouns = {w for w in words if w.isalpha() and w not in GENERIC}
            nouns |= {w[:-1] for w in nouns if w.endswith("s") and len(w) >= 5}
            for noun in sorted(nouns):
                phrase = noun + " " + tail
                plain = index.get(("term", phrase))
                if not _distinct(plain) or len(plain.keys() | coded.keys()) > MAX_POSTINGS:
                    continue
                if not (plain.keys() - coded.keys() and coded.keys() - plain.keys()):
                    continue
                for other, mention in plain.items():
                    if (other == path or not unambiguous_ticks(mention.visible)
                            or token not in INLINE_NAME.findall(mention.visible)):
                        continue
                    proposals.setdefault((phrase, form), (other, path))
                    break

    # A second meaning for either form makes the inference unsafe even if
    # one of the possible pairings has stronger local evidence.
    counts = Counter(spelling for pair in proposals for spelling in pair)
    for (phrase, form), (plain_path, code_path) in sorted(proposals.items()):
        if counts[phrase] != 1 or counts[form] != 1:
            continue
        plain, coded = index["term", phrase], inline[form]
        hits = dict(sorted({**plain, **coded}.items()))
        support = [dict(path=path, line=hit.line, text=hit.text, form=name)
                   for path, hit, name in ((plain_path, plain[plain_path], phrase), (code_path, coded[code_path], form))]
        yield (ORDER["notation"], len(hits), phrase, "notation", hits,
               dict(support=support, sources=list(hits),
                    reason=f"Compare {phrase!r} with {form!r}. Check both supporting passages before deciding."))


def _index(files, aliases, skipped, lengths):
    pattern, names = _aliases(aliases)
    limit = min(MAX_POSTINGS, max(3, (len(files) + 3) // 4))
    # Reserve slots for the requested vocabulary even when incidental words
    # fill the index first. A citation can only match its unique target.
    index = {("alias", name): {} for name in aliases or ()}
    explicit_limits = {"alias": MAX_ALIAS_FILES, "citation": MAX_POSTINGS}
    addresses, inline, worked = {}, {}, {}
    for path in sorted(files):
        titles = []
        examples = Examples(skipped)
        for line_no, line in _body(files[path], skipped, titles):
            lengths[path] += len(line)
            # Keep the most cautionary occurrence, then definitions, then the earliest mention.
            priority = 0 if QUALIFIER.search(line) else 1 if DEFINES.search(line) else 2
            text = MARKUP.sub(_mask, INLINE.sub(_mask, line))
            visible = pattern.sub(_mask, text) if pattern else text
            if "()" in visible and "`" in visible and unambiguous_ticks(visible):
                examples.observe(visible, lambda i: _Hit(priority, line_no, _excerpt(line, i),
                                                         visible=_excerpt(visible, i)))
            for key, offset in _signals(text, visible, pattern, names):
                technical = key[0] == "inline"
                bucket, slot = (inline, key[1]) if technical else (index, key)
                if slot not in bucket:
                    if len(bucket) >= (MAX_NOTATIONS if technical else MAX_TERMS):
                        skipped["notation" if technical else "index"] += 1
                        continue
                    bucket[slot] = {}
                postings = bucket[slot]
                if postings is None:
                    continue
                if path not in postings and len(postings) >= explicit_limits.get(key[0], limit):
                    # Remember saturated terms so they cannot re-enter with a misleading low count.
                    bucket[slot] = None
                    skipped["broad_alias" if key[0] == "alias" else "frequent"] += 1
                    continue
                old = postings.get(path)
                if not old or priority < old.priority:
                    # Keep the same window for corroboration and the displayed passage.
                    window = ""
                    if technical or key[0] == "term" and " " in key[1] and ("`" in visible or "\0" in visible):
                        window = _excerpt(visible, offset)
                    postings[path] = _Hit(priority, line_no, _excerpt(line, offset), old.line if old else None, window)
                elif old.again is None and old.line != line_no:
                    postings[path] = old._replace(again=line_no)
        examples.contribute(path, worked, MAX_POSTINGS)
        if len(titles) == 1:
            label, number, excerpt = titles[0]
            addresses[label] = (path, number, excerpt) if label not in addresses else None
        else:
            for label, _, _ in titles:
                addresses[label] = None

    shared = [] if skipped["index"] or skipped["notation"] else list(_notation_matches(index, inline))
    for key, rows in worked.items():
        if rows and len(rows) >= 2:
            hits = {path: passage for path, (passage, _) in rows.items()}
            if _distinct(hits):
                shared.append((ORDER["example"], len(hits), key, "example", hits, rows))
    for (via, term), hits in index.items():
        if not hits:
            continue
        if via != "citation":
            if len(hits) > 1:
                shared.append((ORDER[via], len(hits), term, via, hits, None))
        elif addresses.get(term):
            target, number, excerpt = addresses[term]
            for source, cue in hits.items():
                if source != target:
                    pair = {source: cue, target: _Hit(2, number, excerpt)}
                    shared.append((ORDER[via], 2, term, via, dict(sorted(pair.items())), None))
    return sorted(shared, key=lambda row: row[:4])


def contextual_matches(files, suggestions):
    """Ground agent-supplied paraphrases in both originals, without assuming equivalence."""
    if not isinstance(suggestions, list) or len(suggestions) > MAX_PAIRS:
        raise ValueError(f"Supply at most {MAX_PAIRS} contextual topic suggestions")
    lines = {}
    for item in suggestions:
        if not isinstance(item, dict) or set(item) != {"left", "right", "term", "reason"}:
            raise ValueError("A suggestion needs left, right, term and reason")
        for field in ("term", "reason"):
            text = item[field]
            if not isinstance(text, str) or not text.strip() or not text.isprintable() or len(text) > MAX_EXCERPT:
                raise ValueError(f"Use 1–{MAX_EXCERPT} printable characters for {field}")
        endpoints = []
        for side in ("left", "right"):
            point = item[side]
            if not isinstance(point, dict) or set(point) != {"path", "line"} or point["path"] not in files:
                raise ValueError("Use a selected document path and a one-based line number on each side")
            path, line = point["path"], point["line"]
            if path not in lines:
                lines[path] = files[path].splitlines()
            if type(line) is not int or not 1 <= line <= len(lines[path]) or not lines[path][line-1].strip():
                raise ValueError(f"Invalid evidence line in {path}")
            endpoints.append((path, line, _excerpt(CONTROL.sub(" ", lines[path][line - 1]), 0)))
        (a, i, text_a), (b, j, text_b) = sorted(endpoints)
        if a == b:
            raise ValueError("Use two distinct documents for a topic")
        yield (a, b), dict(term=item["term"], via="context", reason=item["reason"],
                           left=i, right=j, left_text=text_a, right_text=text_b)


def _code_spans(excerpt):
    visible = MARKUP.sub(_mask, INLINE.sub(_mask, excerpt))
    return set(CODE.findall(visible)) if unambiguous_ticks(visible) else set()


def _quoted_option(match):
    """A hyphen in prose is not enough to identify a technical option."""
    name = match["term"]
    return (match["via"] == "identifier" and OPTION.fullmatch(name)
            and all(f"`{name}`" in _code_spans(match[side]) for side in ("left_text", "right_text")))


def _symbol(match):
    term = match["term"]
    call = all(term + "(" in match[side] for side in ("left_text", "right_text"))
    return match["via"] == "identifier" and (
        call or re.search(r"\w(?:::|_)\w|[a-z][A-Z]", term)
        or re.fullmatch(r"[a-zA-Z]\w*(?:\.[a-zA-Z]\w*)+", term)
        and not re.search(r"\.(?:md|rst|txt|py|js|mjs|ts|html|css|json|ya?ml|png|svg|csv|pdf)$", term, re.I))


def _documented_call(match):
    """One side shows a call and the other names that same callable in code."""
    name = match["term"]
    if match["via"] != "identifier" or not re.search(r"[a-z]_[a-z]|[a-z][A-Z]", name):
        return False
    called = False
    for side in ("left_text", "right_text"):
        if re.search(r"(?<![\w.])" + re.escape(name) + r"\(", match[side]):
            called = True
        elif f"`{name}`" not in match[side]:
            return False
    return called


def _independent_passages(items, code_only=False):
    """Find separated lines in both long documents, with support on each side.

    A named code symbol can stand on its own. A shared prose term must
    recur in the document where it supplies support. Two single mentions
    are often a template or a list of files.
    """
    left, right = [], []
    for i, (_, match) in enumerate(items):
        if code_only and not (_documented_call(match) or _quoted_option(match)):
            continue
        symbol = code_only or _symbol(match)
        cue = (i, match["left"], match["right"])
        if symbol or "left_again" in match:
            left.append(cue)
        if symbol or "right_again" in match:
            right.append(cue)
    return _separate(left, right)


def _separate(left, right):
    if not left or not right:
        return []
    # Count distinct options without a quadratic search. Discount all
    # matches sharing either line, adding the intersection back once.
    rows = Counter(x for _, x, _ in right)
    cols = Counter(y for _, _, y in right)
    cells = Counter((x, y) for _, x, y in right)
    for i, x, y in left:
        if len(right) > rows[x] + cols[y] - cells[x, y]:
            other = next(j for j, a, b in right if a != x and b != y)
            return sorted([i, other])
    return []


def _expression(items):
    """One shared phrase, distinctive name or pair of co-located terms."""
    passages = {}
    for index, (_, match) in enumerate(items):
        term, via = match["term"], match["via"]
        if " " in term or (via == "identifier" and (
                re.search(r"\w(?:\.|::|_)\w", term)
                or (term[0].isupper() and re.search(r"[a-z][A-Z]", term))
                or all(term + "(" in match[side] for side in ("left_text", "right_text")))):
            return [index]
        location = (match["left"], match["right"])
        prior, previous = passages.setdefault(location, (index, term.casefold()))
        if previous != term.casefold():
            return [prior, index]
    return []


def _context_words(excerpt):
    text = MARKUP.sub(_mask, INLINE.sub(_mask, excerpt))
    # Common verification outcomes do not identify what two reports tested.
    return {word for word in WORD.findall(text.casefold()) if word not in GENERIC
            and word not in {"checks", "tests", "passed", "failed", "passing", "failing"}
            and len(word) >= (2 if "가" <= word[0] <= "힣" else 3)
            and any(c.isalpha() for c in word)}


def _phrases(text, words):
    """Three successive content words. Never span a removed link or clipped excerpt."""
    visible = MARKUP.sub(_mask, INLINE.sub(_mask, text)).casefold()
    for part in re.split("[\0…]+", visible):
        seq = [w for w in WORD.findall(part) if w in words]
        for triple in zip(seq, seq[1:], seq[2:]):
            if len(set(triple)) == 3 and not any("." in w for w in triple):
                yield triple


def _parallel_prose(items, contexts):
    """Two differently explained phrases can corroborate sparse prose in long guides."""
    locations = {}
    for (a, b), (_, _, i) in contexts.items():
        match = items[i][1]
        left, right = match["left_text"], match["right_text"]
        x, y = _context_words(left), _context_words(right)
        if not (x - y and y - x):
            continue  # A copied passage alone provides no second explanation.
        common = set(_phrases(left, x)).intersection(_phrases(right, y))
        for phrase in sorted(common):
            locations.setdefault(phrase, (i, a, b))
    return _separate(locations.values(), locations.values())


def _setting(match):
    """Match a property and its value together, even in a feature check."""
    value = match["term"]
    if match["via"] != "identifier" or not OPTION.fullmatch(value):
        return False
    pattern = re.compile(r"(?<![\w.:-])([a-z][\w-]{1,38}):\s*" + re.escape(value) + r"(?![\w.-])")
    names = []
    for side in ("left_text", "right_text"):
        names.append({m[1] for code in _code_spans(match[side]) for m in pattern.finditer(code)})
    return len(names[0] & names[1]) == 1


def review_evidence(items, sizes):
    """Prefer inspectable passages. No rule here confirms a topic."""
    if items[0][1]["via"] in ("context", "alias", "citation", "notation", "example"):
        return [0]
    # Repeated test matrices are often identical even for unrelated languages.
    # Keep bare outcome rows in overlaps, but corroborate with prose first.
    indices = [i for i, (_, m) in enumerate(items)
               if not (example_row(m["left_text"]) and example_row(m["right_text"]))]
    ordinary = [items[i] for i in indices]
    return [indices[i] for i in _prose_evidence(ordinary, sizes)]


def _prose_evidence(items, sizes):
    initial = _expression(items)
    if not initial:
        return _independent_passages(items, code_only=True)
    if len(items) == 1 and items[0][1]["via"] == "term":
        only = items[0][1]
        # A single phrase such as "feature detection" may describe two
        # unrelated code samples. Keep them available for manual review.
        snippets = [_code_spans(only[side]) for side in ("left_text", "right_text")]
        if all(snippets) and snippets[0].isdisjoint(snippets[1]):
            return []
    if max(sizes) < LONG_BODY:
        return initial
    if min(sizes) < LONG_BODY:
        # A short note cannot always supply a second passage. A lone
        # phrase in a longer guide may just be incidental vocabulary.
        if len(items) == 1 and items[0][1]["via"] == "term":
            side = "left" if sizes[0] >= LONG_BODY else "right"
            if side + "_again" not in items[0][1]:
                return []
        return initial
    support = _independent_passages(items)
    needed = min(MAX_MATCHES, isqrt(sizes[0] * sizes[1]) // CONTEXT_STEP)
    if not support and not needed:
        # A shared configuration must have corroboration outside both
        # settings lines. One pasted declaration cannot supply both cues.
        settings = [(i, m["left"], m["right"]) for i, (_, m) in enumerate(items) if _setting(m)]
        phrases = [(i, m["left"], m["right"]) for i, (_, m) in enumerate(items) if " " in m["term"]]
        support = _separate(settings, phrases)
    if not support:
        return _independent_passages(items, code_only=True)
    # Large technical documents share many names by chance. Ask for richer
    # local passages as the documents grow. Repeating words from the same
    # two lines does not multiply the evidence. Keep this a triage heuristic.
    if not needed:
        return list(dict.fromkeys(initial + support))
    contexts = {}
    for i, (_, match) in enumerate(items):
        shared = _context_words(match["left_text"]) & _context_words(match["right_text"])
        if len(shared) >= 3:
            location = (match["left"], match["right"])
            # Prefer a recurring expression in a substantive excerpt over
            # several terms all drawn from one incidental file list.
            repeated = int("left_again" in match) + int("right_again" in match)
            rank = (-repeated, -len(shared), i)
            if location not in contexts or rank < contexts[location]:
                contexts[location] = rank
    if len(contexts) < needed:
        # An API table and a design note can document the same operations
        # in different prose. Require two named operations on independent lines.
        return _independent_passages(items, code_only=True)
    strongest = [i for _, _, i in sorted(contexts.values())[:needed]]
    # Unrelated sections of the same template can supply rich vocabulary
    # and repetition independently. Bind one cue to its passage, or require
    # two distinct phrases in separately worded passages on both sides.
    if not any(_symbol(m) for _, m in items) and not any(r for r, _, _ in contexts.values()):
        parallel = _parallel_prose(items, contexts)
        if not parallel:
            return _independent_passages(items, code_only=True)
        strongest = list(dict.fromkeys(parallel + strongest))[:max(2, needed)]
    evidence = list(dict.fromkeys(strongest + support + initial))
    if len(evidence) <= MAX_MATCHES:
        return evidence
    # Preserve the two independent witnesses and the qualifying expression
    # as excerpts. Any remaining context can still be opened by line number.
    return list(dict.fromkeys(support + initial + strongest))


def candidates(files, linked=(), aliases=None, suggestions=None):
    """Return bounded review candidates and coverage notes. No join asserts semantic identity."""
    excluded = {tuple(sorted((a, b))) for a, b in linked}
    skipped = Counter()
    evidence = defaultdict(list)
    if suggestions is not None:
        for pair, match in contextual_matches(files, suggestions):
            if pair in excluded:
                raise ValueError("This pair already has a written link. Use an explicit assertion for a new relation.")
            if evidence[pair]:
                raise ValueError("Use one contextual suggestion per document pair")
            evidence[pair].append(((-1, 2, 0, match["term"]), match))
    expanded = 0
    lengths = Counter()
    for rank, frequency, term, via, hits, proof in _index(files, aliases, skipped, lengths):
        for pair in combinations(hits, 2):
            if expanded == MAX_EXPANSIONS:
                skipped["expansion"] += 1
                break
            expanded += 1
            if pair in excluded:
                continue
            left, right = (hits[path] for path in pair)
            # A shared expression carries more context than one long prose word.
            score = (rank + int(via == "term" and " " not in term), frequency, min(left.priority, right.priority), term)
            match = dict(term=term, via=via, left=left.line, right=right.line, left_text=left.text, right_text=right.text)
            if via == "example":
                if not _distinct({path: hits[path] for path in pair}):
                    continue
                match["support"] = [dict(path=path, line=proof[path][1].line, text=proof[path][1].text)
                                    for path in pair]
                match["reason"] = ("Both sources expand a named example. Verify the behavior and outcome in each. "
                                   "The example does not establish that a call ran.")
            elif proof:
                match.update(proof)
            if via == "citation":
                match["reason"] = "A numbered reference matches a unique title. Check the purpose of the citation."
            if via == "term":
                if left.again and lengths[pair[0]] >= LONG_BODY:
                    match["left_again"] = left.again
                if right.again and lengths[pair[1]] >= LONG_BODY:
                    match["right_again"] = right.again
            evidence[pair].append((score, match))
        if skipped["expansion"]:
            break

    ranked = []
    for (left, right), items in evidence.items():
        items.sort()
        # Always retain the evidence that qualified the pair, even when a
        # longer list of incidental matches would fill all excerpt slots.
        witnesses = review_evidence(items, (lengths[left], lengths[right]))
        retained = [items[i] for i in witnesses]
        retained.extend(item for i, item in enumerate(items[:MAX_MATCHES]) if i not in witnesses)
        rank, frequency, priority, _ = retained[0][0]
        score = (not witnesses, rank, frequency, priority, -len(items), left, right)
        entry = dict(left=left, right=right, matches=[m for _, m in retained[:MAX_MATCHES]])
        if len(witnesses) > MAX_MATCHES:
            entry["context_lines"] = [dict(left=items[i][1]["left"], right=items[i][1]["right"])
                                      for i in witnesses[MAX_MATCHES:]]
        ranked.append((score, entry))
        skipped["matches"] += max(0, len(items) - MAX_MATCHES)
    pairs, overlaps = [], []
    for score, pair in sorted(ranked)[:MAX_PAIRS]:
        (overlaps if score[0] else pairs).append(pair)
    warnings = []
    if pairs:
        warnings.append(f"One excerpt per term and document (up to {MAX_EXCERPT} characters). "
                        "Check both sources for scope, conditions and negation. Identical names can differ.")
    if skipped["lines"]:
        warnings.append(f"Skipped {skipped['lines']} lines longer than {MAX_LINE} characters.")
    if skipped["broad_alias"]:
        warnings.append(f"Skipped {skipped['broad_alias']} glossary terms found in more than {MAX_ALIAS_FILES} documents. "
                        "Narrow the source or provide specific passages.")
    if skipped["frequent"]:
        warnings.append(f"Excluded {skipped['frequent']} high-frequency terms before pairing.")
    if skipped["examples"]:
        warnings.append(f"Worked example limit reached ({MAX_CASES} cases). Coverage is partial.")
    if skipped["index"] or skipped["notation"]:
        warnings.append(f"Skipped spelling inference because an index was incomplete "
                        f"({MAX_TERMS} ordinary terms, {MAX_NOTATIONS} inline forms).")
    if skipped["index"]:
        warnings.append(f"Index limited to {MAX_TERMS} distinct terms. Later new terms were omitted.")
    if skipped["expansion"]:
        warnings.append(f"Stopped after {MAX_EXPANSIONS} term-to-pair comparisons. Coverage is partial.")
    if skipped["matches"]:
        warnings.append(f"Retained up to {MAX_MATCHES} evidence matches per pair. Other matches were omitted.")
    if len(ranked) > MAX_PAIRS:
        warnings.append(f"Retained {MAX_PAIRS} of {len(ranked)} ranked pairs.")
    return dict(pairs=pairs, overlaps=overlaps, warnings=warnings)
