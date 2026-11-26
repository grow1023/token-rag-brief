#!/usr/bin/env python3
"""Build index.html from src/index.template.html. Standard library only.

Run:  python3 -I tools/build.py

Placeholders in the template (words stay in the template, this script draws geometry only):
  {{S}} {{A}} {{D}} {{I}}   grade label chip (Korean label, never the letter)
  {{concept}}               the "개념도, 실제 값 아님" tag
  {{chart:NAME}}            one chart from the CHARTS table below
  {{glossary}}              scope marker: it stands directly before the glossary section
  {{glossarylist}}          the definition list of the glossary section
Every number in CHARTS comes from evidence/facts.md, except plot ranges (max, min, xmax,
ymin, ymax, cols), which never reach the page text.
Every text that this script inserts into HTML goes through html.escape.
Glossary tooltips: tools/glossary.py wraps every occurrence of each term in src/glossary.json.
"""
import html
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # keep the workspace free of __pycache__
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import glossary  # noqa: E402

TEMPLATE = ROOT / 'src' / 'index.template.html'
TERMS_JSON = ROOT / 'src' / 'glossary.json'
OUTPUT = ROOT / 'index.html'
SECTION_COUNT = 15

# One data table for every chart. Format: kind:key=value|key=value. Labels are SVG tick text.
CHARTS = {
    # 2. the problem
    'ans-share': 'bar:v=13.8|max=100|k=haema',
    'tenx': 'interval:lo=7.4|pt=10.3|hi=12.6|min=0|max=14|llo=7.4|lpt=10.3|lhi=12.6|zero=1',
    'opened': 'bar:v=6.9|max=100|k=haema',
    'rule-in': 'units:n=52|on=16|cols=13|k=haema',
    'rule-out': 'units:n=52|on=0|cols=13|k=haema',
    'limit-weeks': 'interval:lo=1.1|pt=1.57|hi=3.6|min=0|max=4|llo=1.1|lpt=1.57|lhi=3.6|zero=0',
    # 3. cost formula
    'coef-read': 'bar:v=0.1|max=2.0|k=neutral',
    'coef-w5': 'bar:v=1.25|max=2.0|k=neutral',
    'coef-w60': 'bar:v=2.0|max=2.0|k=neutral',
    'share-read': 'bar:v=77.1|max=100|k=neutral',
    'once': 'bar:v=0.7|max=100|k=haema',
    'every-turn': 'bar:v=9.4|max=100|k=base',
    # 4. policies
    'fact-pointer': 'interval:lo=-1.4|pt=0.8|hi=2.9|min=-2.5|max=4|llo=−1.4|lpt=+0.8%p|lhi=+2.9|zero=0',
    'viol-cut': 'bar:v=53.8|max=100|k=base',
    'viol-resident': 'bar:v=23.1|max=100|k=haema',
    # 6. six steps
    'budget-4k': 'units:n=123|on=102|cols=21|k=haema',
    'rerank-before': 'bar:v=52.7|max=100|k=base',
    'rerank-after': 'bar:v=62.3|max=100|k=haema',
    # 8. judgment
    'judge-first': 'units:n=200|on=200|cols=20|k=haema',
    'judge-prev': 'units:n=200|on=191|cols=20|k=base',
    # 9. results
    'sent-cut': 'bar:cut=34.49|k=haema',
    'dedupe-cut': 'bar:cut=38.7|k=haema',
    'ratio-haema': 'bar:v=0.355|max=1|k=haema',
    'ratio-whole': 'bar:v=1|max=1|k=base',
    'roll-t7': 'bar:cut=15.1|k=haema',
    'roll-t8': 'bar:cut=55.6|k=haema',
    'recall-ko': 'points:xmax=17000|ymin=94|ymax=100|p=3874;99.2;h;3,874;99.2|p=16256;95.9;w;16,256;95.9',
    'recall-en': 'points:xmax=17000|ymin=86|ymax=90|p=2994;88.0;h;2,994;88.0|p=8437;88.0;wi;8,437;88.0',
    't7-base': 'bar:v=1333077|max=2180213|k=base',
    't7-haema': 'bar:v=1132181|max=2180213|k=haema',
    't8-base': 'bar:v=2180213|max=2180213|k=base',
    't8-haema': 'bar:v=968957|max=2180213|k=haema',
    'index-cut': 'bar:cut=51.7|k=haema',
    'rewrite-before': 'bar:v=63.6|max=100|k=base',
    'rewrite-after': 'bar:v=70.4|max=100|k=haema',
    'stack-ours': 'bar:v=98.3|max=100|k=haema',
    'merge-a': 'bar:v=85.0|max=100|k=base',
    'merge-b': 'bar:v=86.7|max=100|k=base',
    # 12. three ratios
    'ratio-evidence': 'bar:v=13.8|max=100|k=haema',
    'ratio-repeat': 'bar:v=49.3|max=100|k=haema',
    'ratio-opened': 'bar:v=6.9|max=100|k=haema',
}

PLACEHOLDER = re.compile(r'\{\{([a-zA-Z]+)(?::([^{}]*))?\}\}')
DEFERRED = {'glossary', 'glossarylist'}
GRADES = {
    'S': ('g-s', '■', '슬라이드 확인'),
    'A': ('g-a', '●', '발표 음성 기준'),
    'D': ('g-d', '◆', '공식 문서 확인'),
    'I': ('g-i', '▲', '해설자의 해석'),
}
SVG_OPEN = 'aria-hidden="true" focusable="false"'
SCOPE_END = '<section aria-labelledby="terms"'
SECTION = re.compile(r'<section\b[^>]*\bclass="sec\b[^"]*"[^>]*>(.*?)</section>', re.S)
LEAD_FIRST = re.compile(r'^\s*<p class="sec-no">.*?</p>\s*<h2\b[^>]*>.*?</h2>\s*'
                        r'<p class="lead">.*?</p>\s*<figure class="viz\b', re.S)
FIGURE = re.compile(r'<figure class="viz\b.*?</figure>', re.S)


def die(message):
    sys.exit('build failed: ' + message)


def esc(text):
    return html.escape(str(text), quote=True)


def parse(body):
    """'k=v|k=v|p=a;b' -> {key: [values]}. A repeated key keeps every value."""
    out = {}
    for part in (body or '').split('|'):
        if not part.strip():
            continue
        if '=' not in part:
            die('chart parameter without "=": ' + part)
        key, value = part.split('=', 1)
        out.setdefault(key.strip(), []).append(value.strip())
    return out


def text_of(params, key, default=None):
    values = params.get(key)
    if values is None:
        if default is None:
            die('chart parameter missing: ' + key)
        return default
    return values[-1]


def number_of(params, key, default=None):
    raw = text_of(params, key, default)
    try:
        return float(raw)
    except (TypeError, ValueError):
        die('chart parameter is not a number: %s=%s' % (key, raw))


def kind_of(params, default='haema'):
    kind = text_of(params, 'k', default)
    if not re.fullmatch(r'[a-z][a-z0-9-]*', kind):
        die('chart kind is not a class name: ' + kind)
    return kind


def fmt(value):
    return ('%.3f' % value).rstrip('0').rstrip('.')


def share(value, whole):
    if whole <= 0 or value < 0 or value > whole:
        die('value %s is outside 0..%s' % (value, whole))
    return fmt(value / whole * 100) + '%'


def chip(letter):
    cls, mark, label = GRADES[letter]
    return '<span class="g %s"><i aria-hidden="true">%s</i>%s</span>' % (cls, esc(mark), esc(label))


def bar(params):
    """One horizontal bar. Width is a percentage, so the text beside it keeps its size."""
    height = 14
    parts = ['<rect class="bar-t" x="0" y="0" width="100%%" height="%d" rx="3"/>' % height]
    if 'cut' in params:  # a reduction: the kept part is solid, the removed part is hatched
        cut = number_of(params, 'cut')
        kept = share(100 - cut, 100)
        parts.append('<rect class="bar-f" x="0" y="0" width="%s" height="%d" rx="3"/>' % (kept, height))
        parts.append('<rect class="bar-cut" x="%s" y="0" width="%s" height="%d" rx="3"/>'
                     % (kept, share(cut, 100), height))
    else:
        whole = number_of(params, 'max')
        parts.append('<rect class="bar-f" x="0" y="0" width="%s" height="%d" rx="3"/>'
                     % (share(number_of(params, 'v'), whole), height))
    return ('<svg class="hbar k-%s" width="100%%" height="%d" %s>%s</svg>'
            % (kind_of(params), height, SVG_OPEN, ''.join(parts)))


def units(params):
    """Unit chart: n squares, the first "on" squares are filled, the rest are outlines."""
    total, marked, cols = (int(number_of(params, k)) for k in ('n', 'on', 'cols'))
    if not 0 <= marked <= total or cols < 1:
        die('unit chart values are out of range')
    cell, gap = 12, 3
    rows = -(-total // cols)
    width, height = cols * (cell + gap) - gap, rows * (cell + gap) - gap
    rects = []
    for i in range(total):
        x, y = (i % cols) * (cell + gap), (i // cols) * (cell + gap)
        rects.append('<rect class="%s" x="%s" y="%s" width="%d" height="%d" rx="2"/>'
                     % ('u-on' if i < marked else 'u-off', x + 0.5, y + 0.5, cell - 1, cell - 1))
    return ('<svg class="units k-%s" viewBox="0 0 %d %d" width="%d" height="%d" %s>%s</svg>'
            % (kind_of(params), width, height, width, height, SVG_OPEN, ''.join(rects)))


def interval(params):
    """A point with its interval on one axis. SVG text holds numbers only."""
    lo, pt, hi = (number_of(params, k) for k in ('lo', 'pt', 'hi'))
    low, high = number_of(params, 'min'), number_of(params, 'max')
    if not low <= lo <= pt <= hi <= high:
        die('interval values are not ordered')
    left, right, axis_y = 20, 300, 34

    def x(value):
        return fmt(left + (value - low) / (high - low) * (right - left))

    parts = ['<line class="ax" x1="%d" x2="%d" y1="%d" y2="%d"/>' % (left, right, axis_y, axis_y)]
    zero_at = number_of(params, 'zero', 'nan')
    if zero_at == zero_at:  # not NaN: draw the reference tick
        parts.append('<line class="ax-zero" x1="%s" x2="%s" y1="%d" y2="%d"/>'
                     % (x(zero_at), x(zero_at), axis_y - 14, axis_y + 8))
        parts.append('<text class="tick" x="%s" y="%d" text-anchor="middle">%s</text>'
                     % (x(zero_at), axis_y + 22, esc(fmt(zero_at))))
    parts.append('<line class="whisker" x1="%s" x2="%s" y1="%d" y2="%d"/>' % (x(lo), x(hi), axis_y, axis_y))
    for value in (lo, hi):
        parts.append('<line class="wcap" x1="%s" x2="%s" y1="%d" y2="%d"/>'
                     % (x(value), x(value), axis_y - 6, axis_y + 6))
    parts.append('<circle class="pt" cx="%s" cy="%d" r="6"/>' % (x(pt), axis_y))
    parts.append('<text class="val" x="%s" y="%d" text-anchor="middle">%s</text>'
                 % (x(pt), axis_y - 14, esc(text_of(params, 'lpt'))))
    for value, key in ((lo, 'llo'), (hi, 'lhi')):
        parts.append('<text class="tick" x="%s" y="%d" text-anchor="middle">%s</text>'
                     % (x(value), axis_y + 22, esc(text_of(params, key))))
    return ('<svg class="ivl k-%s" viewBox="0 0 320 64" width="320" height="64" %s>%s</svg>'
            % (kind_of(params), SVG_OPEN, ''.join(parts)))


POINT_SHAPES = {
    'h': '<circle class="m-h" cx="{x}" cy="{y}" r="6"/>',
    'w': '<rect class="m-w" x="{x0}" y="{y0}" width="11" height="11"/>',
    'wi': '<rect class="m-wi" x="{x0}" y="{y0}" width="11" height="11"/>',
}


def points(params):
    """Labeled points only. Ticks sit at the data values; no curve joins the points."""
    x_max, y_min, y_max = (number_of(params, k) for k in ('xmax', 'ymin', 'ymax'))
    left, right, top, bottom = 58, 300, 16, 176
    parts = ['<line class="ax" x1="%d" x2="%d" y1="%d" y2="%d"/>' % (left, right, bottom, bottom),
             '<line class="ax" x1="%d" x2="%d" y1="%d" y2="%d"/>' % (left, left, top, bottom - 18),
             '<path class="ax-break" d="M%d %d l-5 4 l10 4 l-5 4"/>' % (left, bottom - 16),
             '<text class="tick" x="%d" y="%d" text-anchor="middle">0</text>' % (left, bottom + 18)]
    seen_y = set()
    for raw in params.get('p', []):
        fields = raw.split(';')
        if len(fields) != 5 or fields[2] not in POINT_SHAPES:
            die('bad point: ' + raw)
        try:
            vx, vy = float(fields[0]), float(fields[1])
        except ValueError:
            die('bad point numbers: ' + raw)
        if not (0 <= vx <= x_max and y_min <= vy <= y_max):
            die('point outside the plot: ' + raw)
        px = left + vx / x_max * (right - left)
        py = bottom - 22 - (vy - y_min) / (y_max - y_min) * (bottom - 22 - top)
        parts.append('<line class="drop" x1="%s" x2="%s" y1="%s" y2="%d"/>' % (fmt(px), fmt(px), fmt(py), bottom))
        parts.append('<line class="drop" x1="%d" x2="%s" y1="%s" y2="%s"/>' % (left, fmt(px), fmt(py), fmt(py)))
        parts.append('<text class="tick" x="%s" y="%d" text-anchor="middle">%s</text>'
                     % (fmt(px), bottom + 18, esc(fields[3])))
        if fields[4] not in seen_y:
            seen_y.add(fields[4])
            parts.append('<text class="tick" x="%d" y="%s" text-anchor="end">%s</text>'
                         % (left - 6, fmt(py + 4), esc(fields[4])))
        parts.append(POINT_SHAPES[fields[2]].format(x=fmt(px), y=fmt(py), x0=fmt(px - 5.5), y0=fmt(py - 5.5)))
    return '<svg class="pts" viewBox="0 0 320 204" width="320" height="204" %s>%s</svg>' % (SVG_OPEN, ''.join(parts))


DRAW = {'bar': bar, 'units': units, 'interval': interval, 'points': points}


def chart(name, used_charts):
    spec = CHARTS.get(name)
    if spec is None:
        die('unknown chart: ' + name)
    kind, _, body = spec.partition(':')
    if kind not in DRAW:
        die('unknown chart kind in CHARTS[%s]: %s' % (name, kind))
    used_charts.add(name)
    return DRAW[kind](parse(body))


def expander(used_charts):
    def expand(match):
        name, body = match.group(1), match.group(2)
        if name in DEFERRED:
            return match.group(0)
        if name in GRADES and body is None:
            return chip(name)
        if name == 'concept' and body is None:
            return '<span class="tag tag-concept">%s</span>' % esc('개념도, 실제 값 아님')
        if name == 'chart' and body:
            return chart(body.strip(), used_charts)
        die('unknown placeholder: ' + match.group(0))
    return expand


def check_structure(source):
    """Each section: number, heading, one lead sentence, then a figure. Each figure is complete."""
    sections = SECTION.findall(source)
    if len(sections) != SECTION_COUNT:
        die('expected %d sections with class "sec", found %d' % (SECTION_COUNT, len(sections)))
    for i, body in enumerate(sections, 1):
        if not LEAD_FIRST.match(body):
            die('section %d does not start with number, h2, lead sentence, figure' % i)
    figures = FIGURE.findall(source)
    for i, fig in enumerate(figures, 1):
        for need in ('class="fig-t"', '<figcaption', '<details class="alt"'):
            if need not in fig:
                die('figure %d lacks %s' % (i, need))
    return len(figures)


def wrap_tail(doc):
    """Wrap terms in the part after the glossary section (the sources). Return (doc, used terms)."""
    start = doc.index('</section>', doc.index(SCOPE_END)) + len('</section>')
    end = doc.index('</main>')
    head, marker = '<main>', '{{glossary}}'
    wrapped, used = glossary.wrap(head + doc[start:end] + marker)
    return doc[:start] + wrapped[len(head):-len(marker)] + doc[end:], used


def glossary_list(used):
    items = sorted((item for item in glossary.TERMS if item[0] in used), key=lambda item: item[0].lower())
    rows = ''.join('<div><dt>%s</dt><dd id="g-%d">%s</dd></div>' % (esc(term), glossary.INDEX[term], esc(tip))
                   for term, tip in items)
    return '<dl class="glossary">%s</dl>' % rows


def leftover(doc):
    """A placeholder that stays in the output. CSS and JS may contain '}}', so look for '{{' only."""
    m = re.search(r'\{\{', doc)
    return doc[m.start():m.start() + 60] if m else None


def main():
    try:
        source = TEMPLATE.read_text(encoding='utf-8')
        glossary.use(str(TERMS_JSON))
    except (OSError, ValueError, KeyError) as error:
        die('cannot read the sources: %s' % error)
    if source.count('{{glossary}}') != 1 or SCOPE_END not in source:
        die('the template needs one {{glossary}} marker and the glossary section')
    figures = check_structure(source)
    used_charts = set()
    doc = PLACEHOLDER.sub(expander(used_charts), source)
    unused_charts = sorted(set(CHARTS) - used_charts)
    if unused_charts:
        die('charts in CHARTS that the template never uses: ' + ', '.join(unused_charts))
    doc, used = glossary.wrap(doc)          # <main> .. {{glossary}}
    doc = doc.replace('{{glossary}}', '')
    doc, used_tail = wrap_tail(doc)         # after the glossary section .. </main>
    used |= used_tail
    unused = [term for term, _ in glossary.TERMS if term not in used]
    if unused:
        die('glossary terms that the text never uses: ' + ', '.join(unused))
    doc = doc.replace('{{glossarylist}}', glossary_list(used))
    rest = leftover(doc)
    if rest:
        die('unresolved placeholder: ' + rest)
    try:
        OUTPUT.write_text(doc, encoding='utf-8')
    except OSError as error:
        die('cannot write index.html: %s' % error)
    print('wrote index.html: %d bytes, %d terms, %d term spans, %d figures, %d charts'
          % (len(doc.encode('utf-8')), len(used), doc.count('class="term"'), figures, len(used_charts)))


if __name__ == '__main__':
    main()
