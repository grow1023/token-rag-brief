"""Glossary tooltips: wrap every occurrence of each term, and check that none is missed.

build.py calls use(<terms.json>) then wrap(). The gate calls:
    python3 -I glossary.py check <index.html> <terms.json>
    python3 -I glossary.py selftest <index.html> <terms.json>
Scope: from <main> to the glossary section. Text inside code, links, buttons, SVG and
{{...}} placeholders is not wrapped (global rule: do not wrap code, URLs or controls).
"""
import html
import json
import re
import sys

TERMS = []  # set with use(); each item is (term, plain-Korean tip)

SKIP_TAGS = {'code', 'pre', 'kbd', 'samp', 'a', 'button', 'script', 'style', 'svg', 'title', 'head'}
TOKEN = re.compile(r'(<[^>]+>|\{\{[^}]*\}\})')


def _pattern(term):
    p = re.escape(term)
    if re.match(r'[A-Za-z0-9]', term):
        p = r'(?<![A-Za-z0-9\-])' + p
    if re.search(r'[A-Za-z0-9]$', term):
        p = p + r'(?![A-Za-z0-9\-])'
    return p


ORDERED, INDEX, RX = [], {}, None


def use(path_or_list):
    """Load terms from a JSON file ([{"term": ..., "tip": ...}]) or a list of (term, tip)."""
    global TERMS, ORDERED, INDEX, RX
    items = path_or_list
    if not isinstance(items, list):
        items = [(x['term'], x['tip']) for x in json.loads(open(items, encoding='utf-8').read())]
    TERMS = list(items)
    ORDERED = sorted(TERMS, key=lambda t: -len(t[0]))
    INDEX = {t: i + 1 for i, (t, _) in enumerate(TERMS)}
    RX = re.compile('|'.join(_pattern(t) for t, _ in ORDERED))


def _segments(text):
    """Yield (chunk, wrappable) for the scope text. Tracks skip regions with a tag stack."""
    stack = []  # one entry per open skip tag or span: True = skip inside
    for part in TOKEN.split(text):
        if not part:
            continue
        if part.startswith('{{') or part.startswith('<'):
            m = re.match(r'<(/?)([a-zA-Z0-9]+)', part)
            if m and not part.endswith('/>'):
                close, name = m.group(1) == '/', m.group(2).lower()
                if name == 'span':
                    if close:
                        stack and stack.pop()
                    else:
                        stack.append('class="term"' in part)
                elif name in SKIP_TAGS:
                    stack.pop() if close and stack else (None if close else stack.append(True))
            yield part, False
        else:
            yield part, not any(stack)


def _span(m):
    t = m.group(0)
    return f'<span class="term" tabindex="0" aria-describedby="g-{INDEX[t]}">{t}</span>'


def _scope(doc):
    a = doc.index('<main')
    b = doc.index('{{glossary}}') if '{{glossary}}' in doc else doc.index('<section aria-labelledby="terms"')
    return a, b


def wrap(doc):
    """Wrap terms inside the scope. Return (doc, set of used terms)."""
    a, b = _scope(doc)
    used = set()
    out = []
    for chunk, ok in _segments(doc[a:b]):
        if ok:
            chunk = RX.sub(lambda m: (used.add(m.group(0)), _span(m))[1], chunk)
        out.append(chunk)
    return doc[:a] + ''.join(out) + doc[b:], used


def glossary_html(used):
    rows = ''.join(f'<div><dt>{html.escape(t)}</dt><dd id="g-{INDEX[t]}">{html.escape(d)}</dd></div>'
                   for t, d in sorted(TERMS, key=lambda x: x[0].lower()) if t in used)
    return ('<section aria-labelledby="terms">\n  <h2 id="terms"><span class="num">GLOSSARY</span>용어집</h2>\n'
            '  <p>본문에서 점선 밑줄이 있는 말에 마우스를 올리거나, 손가락으로 누르거나, Tab으로 이동하면 그 자리에 설명이 뜹니다. 같은 설명을 아래에 모아 두었습니다.</p>\n'
            f'  <dl class="glossary">{rows}</dl>\n</section>\n\n')


def check(doc):
    """Return a list of problems. Empty list = every term occurrence is wrapped."""
    a, b = _scope(doc)
    problems = []
    for chunk, ok in _segments(doc[a:b]):
        if ok:
            problems += [f'unwrapped: {m.group(0)}' for m in RX.finditer(chunk)]
    ids = set(re.findall(r'<dd id="(g-\d+)"', doc))
    for ref in set(re.findall(r'aria-describedby="(g-\d+)"', doc)):
        if ref not in ids:
            problems.append(f'missing definition: {ref}')
    for ref in ids:
        if f'aria-describedby="{ref}"' not in doc:
            problems.append(f'glossary entry never used: {ref}')
    return problems


def selftest(doc):
    """Unwrap the 2nd occurrence of a repeated term. check() must then fail."""
    spans = list(re.finditer(r'<span class="term" tabindex="0" aria-describedby="(g-\d+)">([^<]+)</span>', doc))
    seen = {}
    for m in spans:
        seen.setdefault(m.group(1), []).append(m)
    second = next((v[1] for v in seen.values() if len(v) >= 2), None)
    assert second is not None, 'no term occurs twice'
    trap = doc[:second.start()] + second.group(2) + doc[second.end():]
    return bool(check(trap)) and not check(doc)


if __name__ == '__main__':
    mode, path = sys.argv[1], sys.argv[2]
    use(sys.argv[3])
    doc = open(path, encoding='utf-8').read()
    if mode == 'check':
        p = check(doc)
        print('\n'.join(p[:20]) or f'glossary ok: {doc.count(chr(34) + "term" + chr(34))} wrapped')
        sys.exit(1 if p else 0)
    if mode == 'selftest':
        ok = selftest(doc)
        print('selftest ok: a missed 2nd occurrence is caught' if ok else 'selftest FAILED')
        sys.exit(0 if ok else 1)
    sys.exit(f'unknown mode {mode}')
