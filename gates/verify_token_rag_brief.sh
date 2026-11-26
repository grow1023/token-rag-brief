#!/usr/bin/env bash
# verify_token_rag_brief.sh: master gate for the token-RAG explainer page.
# Usage: bash gates/verify_token_rag_brief.sh
# Every check is hard. A check that crashes counts as a failure (fail-closed).
# Prints one PASS[...] or FAIL[...] line per check; detail lines under a FAIL are indented.
# Exit 0 only when every check passes. Written for macOS bash 3.2 (no arrays, no mapfile).
# This gate never reads evidence/private: file lists are explicit and that folder is pruned.
# Checks 5 and 6 call two scripts in $HOME/.claude/qa-canon. They are not in this repository.
# Without them the two checks fail. TRB_SKIP_CANON=1 skips both, and the gate says so.
set -u

ROOT="$(cd "$(dirname "$0")/.." && pwd)" || { echo "FAIL[setup] cannot resolve the workspace"; exit 1; }
cd "$ROOT" || { echo "FAIL[setup] cannot cd to $ROOT"; exit 1; }
CANON="$HOME/.claude/qa-canon"
TMP="$(mktemp -d "${TMPDIR:-/tmp}/trb-gate.XXXXXX")" || { echo "FAIL[setup] mktemp failed"; exit 1; }
trap 'rm -rf "$TMP"' EXIT
FAILS=0
COUNT=0
SKIPS=0

report() { # name exit-code log-file
  COUNT=$((COUNT + 1))
  if [ "$2" -eq 0 ]; then
    echo "PASS[$1] $(tail -n 1 "$3" | cut -c1-120)"
  else
    echo "FAIL[$1] exit $2"
    tail -n 12 "$3" | sed 's/^/    /'
    FAILS=$((FAILS + 1))
  fi
}

run() { # name function
  "$2" >"$TMP/$1.log" 2>&1
  report "$1" "$?" "$TMP/$1.log"
}

# 1. Build: rebuild index.html and compare SHA-256 before and after.
check_build() {
  [ -f index.html ] || { echo "index.html is missing before the rebuild"; return 1; }
  before="$(shasum -a 256 index.html | awk '{print $1}')" || return 1
  python3 -I tools/build.py || return 1
  after="$(shasum -a 256 index.html | awk '{print $1}')" || return 1
  [ -n "$before" ] && [ "$before" = "$after" ] || { echo "hash changed: $before -> $after"; return 1; }
  echo "rebuild reproduces index.html (sha256 $after)"
}

# 2. Glossary: every occurrence wrapped, and the trap (2nd occurrence unwrapped) must be caught.
check_glossary() {
  python3 -I tools/glossary.py check index.html src/glossary.json || return 1
  python3 -I tools/glossary.py selftest index.html src/glossary.json || return 1
}

# 3. Numbers: every measured number on the page exists in evidence/facts.md. No allow file.
check_numbers() {
  python3 -I tools/check_numbers.py --selftest || return 1
  python3 -I tools/check_numbers.py evidence/facts.md index.html || return 1
}

# 4. SVG text: no glossary term, and no letters at all (numbers and axis ticks only; "%p" allowed).
check_svg_text() {
  python3 -I - <<'PY'
import json, re, sys
from html.parser import HTMLParser
terms = [x['term'] for x in json.load(open('src/glossary.json', encoding='utf-8'))]
class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth, self.svgs, self.texts = 0, 0, []
    def handle_starttag(self, tag, attrs):
        if tag == 'svg':
            self.depth += 1
            self.svgs += 1
    def handle_startendtag(self, tag, attrs):
        if tag == 'svg':
            self.svgs += 1
    def handle_endtag(self, tag):
        if tag == 'svg' and self.depth:
            self.depth -= 1
    def handle_data(self, data):
        if self.depth and data.strip():
            self.texts.append(data.strip())
p = P()
p.feed(open('index.html', encoding='utf-8').read())
p.close()
bad = []
for text in p.texts:
    hits = [t for t in terms if t in text]
    if hits:
        bad.append('glossary term in SVG text: %r %s' % (text, hits))
    if re.search(r'[A-Za-z가-힣ㄱ-ㆎ]', text.replace('%p', '')):
        bad.append('letters in SVG text: %r' % text)
if p.svgs == 0:
    bad.append('no svg element found (wrong file?)')
for line in bad[:20]:
    print(line)
print('svg elements: %d, svg text nodes: %d, problems: %d' % (p.svgs, len(p.texts), len(bad)))
sys.exit(1 if bad else 0)
PY
}

# 5. No colored vertical stripe. Explicit file list; evidence/private is pruned, never read.
check_stripe() {
  [ -f "$CANON/no_vertical_stripe_gate.sh" ] || { echo "missing $CANON/no_vertical_stripe_gate.sh"; return 1; }
  find . -path ./evidence/private -prune -o -path ./.git -prune -o -type f \( -name '*.html' -o -name '*.htm' -o -name '*.css' \) -print >"$TMP/stripe-files.txt" || return 1
  [ -s "$TMP/stripe-files.txt" ] || { echo "no html/css files to scan"; return 1; }
  if grep -q 'evidence/private' "$TMP/stripe-files.txt"; then echo "private path in the file list"; return 1; fi
  tr '\n' '\0' <"$TMP/stripe-files.txt" | xargs -0 bash "$CANON/no_vertical_stripe_gate.sh"
}

# 6. Theme toggle source comment. The canon gate needs one in each file with a theme toggle. It takes files or dirs.
check_theme() {
  [ -f "$CANON/theme_motion_gate.sh" ] || { echo "missing $CANON/theme_motion_gate.sh"; return 1; }
  out="$(bash "$CANON/theme_motion_gate.sh" index.html src/index.template.html)"
  rc=$?
  echo "$out"
  [ "$rc" -eq 0 ] || return 1
  echo "$out" | grep -q 'checked=2 violations=0' || { echo "expected both files to be checked"; return 1; }
}

# 7. No external resource: no http(s) or protocol-relative URL in src, link tags, @import or url().
check_offline() {
  python3 -I - <<'PY'
import re, sys
doc = open('index.html', encoding='utf-8').read()
bad = []
for m in re.finditer(r'\bsrc\s*=\s*["\']?\s*(?:https?:)?//[^"\'\s>]*', doc, re.I):
    bad.append('src: ' + m.group(0)[:80])
for m in re.finditer(r'<link\b[^>]*>', doc, re.I):
    if re.search(r'(?:https?:)?//', m.group(0)):
        bad.append('link: ' + m.group(0)[:80])
for m in re.finditer(r'@import\b[^;]*', doc, re.I):
    bad.append('@import: ' + m.group(0)[:80])
for m in re.finditer(r'url\(\s*["\']?\s*(?:https?:)?//[^)]*\)', doc, re.I):
    bad.append('url(): ' + m.group(0)[:80])
for m in re.finditer(r'<script\b[^>]*\bsrc\s*=', doc, re.I):
    bad.append('external script tag: ' + m.group(0)[:80])
for line in bad[:20]:
    print(line)
print('external resources: %d' % len(bad))
sys.exit(1 if bad else 0)
PY
}

# 8. HTML structure: html.parser reads the page and every opened non-void tag closes in order.
check_html() {
  python3 -I - <<'PY'
import sys
from html.parser import HTMLParser
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}
class B(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.errors, self.tags = [], [], 0
    def handle_starttag(self, tag, attrs):
        self.tags += 1
        if tag not in VOID:
            self.stack.append((tag, self.getpos()))
    def handle_startendtag(self, tag, attrs):
        self.tags += 1
    def handle_endtag(self, tag):
        if tag in VOID:
            self.errors.append('end tag for void element </%s> at %s' % (tag, self.getpos()))
            return
        if not self.stack:
            self.errors.append('stray </%s> at %s' % (tag, self.getpos()))
            return
        if self.stack[-1][0] != tag:
            self.errors.append('</%s> at %s closes <%s> opened at %s' % (tag, self.getpos(), self.stack[-1][0], self.stack[-1][1]))
            names = [t for t, _ in self.stack]
            if tag in names:
                while self.stack and self.stack[-1][0] != tag:
                    self.stack.pop()
                self.stack.pop()
            return
        self.stack.pop()
b = B()
b.feed(open('index.html', encoding='utf-8').read())
b.close()
for tag, pos in b.stack:
    b.errors.append('unclosed <%s> opened at %s' % (tag, pos))
for line in b.errors[:20]:
    print(line)
print('tags: %d, structure errors: %d' % (b.tags, len(b.errors)))
sys.exit(1 if b.errors or b.tags == 0 else 0)
PY
}

# 9. Privacy and provenance: no reference to evidence/private; no img, video or iframe (no slide or photo).
check_private() {
  python3 -I - <<'PY'
import re, sys
bad = []
for path in ('index.html', 'src/index.template.html'):
    doc = open(path, encoding='utf-8').read()
    if 'evidence/private' in doc or re.search(r'\bprivate/', doc):
        bad.append('%s refers to a private path' % path)
    for m in re.finditer(r'<(img|video|iframe|picture|object|embed)\b[^>]*>', doc, re.I):
        bad.append('%s has <%s>: %s' % (path, m.group(1), m.group(0)[:80]))
for line in bad:
    print(line)
print('private or image references: %d' % len(bad))
sys.exit(1 if bad else 0)
PY
}

# 10. Integrity: tool copies and the source of truth match the baseline hashes.
check_integrity() {
  ok=0
  while read -r want path; do
    [ -n "$want" ] || continue
    got="$(shasum -a 256 "$path" 2>/dev/null | awk '{print $1}')"
    if [ "$got" = "$want" ]; then echo "same: $path"; else echo "CHANGED: $path want ${want%"${want#????????}"} got ${got%"${got#????????}"}"; ok=1; fi
  done <<'LIST'
11f5e1a0bbdd69be493fb607e13ef4a965c9bcb232969128ec931d359c859dd7 evidence/facts.md
1a73b783e177dbe656e686ea8bb88d17559f137d81a16008f7929bfc05674930 tools/check_numbers.py
51557f6435364bf1b360ebcde73a5dedc0bab5f06f09d5b9560b80e2f8306e76 tools/glossary.py
LIST
  return $ok
}

# 11. Brief minimums: 15 sections, 16+ figures, 20+ terms, required labels present, no uncertain model name.
check_minimums() {
  python3 -I - <<'PY'
import json, re, sys
doc = open('index.html', encoding='utf-8').read()
terms = json.load(open('src/glossary.json', encoding='utf-8'))
sections = len(re.findall(r'<section\b[^>]*class="sec\b', doc))
figures = len(re.findall(r'<figure class="viz\b', doc))
bad = []
if sections != 15: bad.append('sections: %d (want 15)' % sections)
if figures < 16: bad.append('figures: %d (want 16 or more)' % figures)
if len(terms) < 20: bad.append('terms: %d (want 20 or more)' % len(terms))
for label in ('슬라이드 확인', '발표 음성 기준', '공식 문서 확인', '해설자의 해석', '개념도, 실제 값 아님', 'NAVER가 만들거나 검토한 문서가 아닙니다'):
    if label not in doc: bad.append('missing text: ' + label)
if re.search(r'sonnet', doc, re.I): bad.append('the uncertain model name appears on the page')
if 'data-theme' not in doc or 'class="theme-sw"' not in doc: bad.append('theme toggle missing')
for line in bad:
    print(line)
print('sections %d, figures %d, terms %d, problems %d' % (sections, figures, len(terms), len(bad)))
sys.exit(1 if bad else 0)
PY
}

run build check_build
run glossary check_glossary
run numbers check_numbers
run svg_text check_svg_text
if [ "${TRB_SKIP_CANON:-0}" = "1" ]; then
  echo "SKIP[no_vertical_stripe] TRB_SKIP_CANON=1 (this is not a pass)"
  echo "SKIP[theme_motion] TRB_SKIP_CANON=1 (this is not a pass)"
  SKIPS=2
else
  run no_vertical_stripe check_stripe
  run theme_motion check_theme
fi
run offline check_offline
run html_structure check_html
run private_refs check_private
run integrity check_integrity
run minimums check_minimums

if [ "$FAILS" -eq 0 ]; then
  if [ "$SKIPS" -eq 0 ]; then
    echo "GATE PASS: $COUNT/$COUNT checks passed"
  else
    echo "GATE PASS: $COUNT/$COUNT checks passed, $SKIPS skipped (not checked)"
  fi
  exit 0
fi
echo "GATE FAIL: $FAILS of $COUNT checks failed"
exit 1
