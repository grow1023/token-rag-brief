# token-rag-brief

A one-page Korean explainer of the NAVER D2 talk on RAG without wasted tokens, with redrawn charts and term tooltips. Independent commentary.

**English** | [한국어](README.ko.md) | [日本語](README.ja.md) | [简体中文](README.zh.md)

![token-rag-brief: real screenshot of the page (the page is in Korean)](assets/hero.png)

0.1.0 · All rights reserved

## Why use it

| | |
| --- | --- |
| Figures come before prose | Each of the 15 sections starts with one lead sentence and a figure. A build script draws 41 charts from one data table. The build stops if a section has no figure. |
| Every term carries its own explanation | The page explains 35 terms. Each occurrence opens a tooltip on hover, keyboard focus, or tap, and the same text is in the glossary section. The gate fails if one occurrence has no tooltip. |
| Each number shows where it came from | Each claim carries one of four labels: slide, talk audio, official documentation, or interpretation of the commentator. The gate fails if the page states a measured number that is not in evidence/facts.md. |

## Quick start

You need a web browser. To rebuild or check the page you also need git, Python 3, and bash. Enter the lines in a terminal. The second line is for macOS; on other systems, open index.html in a browser. Lines 3 and 4 are optional.

```text
git clone https://github.com/grow1023/token-rag-brief.git
open token-rag-brief/index.html
python3 token-rag-brief/tools/build.py
TRB_SKIP_CANON=1 bash token-rag-brief/gates/verify_token_rag_brief.sh
```

The page opens without a network connection. Line 3 prints one line that starts with "wrote index.html" and gives the counts of terms, figures, and charts. Line 4 prints a PASS line for each check, a SKIP line for each of the two skipped checks, and then GATE PASS. The two skipped checks need scripts that are not in this repository.

## How it works

The page is built from two source files and checked by one gate. The build uses only the Python standard library and makes no network call.

![How it works: Explanatory diagram, not an application screenshot](assets/architecture.png)

### 1. Write the sources

The text and the figure layouts are in src/index.template.html. Placeholders mark where a chart or an evidence label goes. The term definitions are in src/glossary.json.

### 2. Build one file

tools/build.py draws each chart as inline SVG and wraps every glossary term with a tooltip. It writes index.html with the styles and scripts inside, so the page loads no external resource.

### 3. Check the result

The gate rebuilds the page and compares the SHA-256 hash. Then it checks the tooltips, the numbers, and the HTML structure. Two of its checks need local scripts, and TRB_SKIP_CANON=1 skips them.

## Use cases

### Read the talk without the video

Open index.html and read the 15 sections in order: the problem, the cost formula, the three policies, the structure, the results, and a review by the commentator. The sun and moon buttons change between the light and dark themes.

### Fix a sentence or a term and rebuild

Edit the template or the glossary file, run tools/build.py, and then run the gate. The build stops if the glossary has a term that the text never uses, or if a placeholder stays unresolved.

### Share one file

index.html uses no external resource, so one file is enough to pass on. Keep the notice that the page is independent commentary.

![Figures come before prose: real screenshot of the page (the page is in Korean)](assets/gallery-1.png)

![Every term carries its own explanation: real screenshot of the page (the page is in Korean)](assets/gallery-2.png)

![Each number shows where it came from: real screenshot of the page (the page is in Korean)](assets/gallery-3.png)

## Limits and privacy

- This is independent commentary on one public talk (NAVER D2, https://d2.naver.com/helloworld/5087915). NAVER did not make or review it. The talk and its results belong to the speaker and to NAVER.

- The page itself is in Korean only. The README files are translated, the page is not.

- Some values were heard only in the talk audio and were taken from a machine transcript, so they can contain errors. The page labels these values. The repository has no slide capture and no transcript.

- The numbers come from one talk. Most samples are small and come from the environment of one person, and the long-task result is a pilot. The page states the scope next to each figure.

- The page was checked in headless Chrome on macOS only. Other browsers, other systems, the print view, and the full keyboard tab order were not checked.

- Two of the eleven gate checks call local scripts that are not in this repository. Without them the gate fails unless you set TRB_SKIP_CANON=1, and a skipped check is not a pass. The gate ran on macOS. Linux and Windows were not tested.

- No reuse licence is granted. The LICENSE file reserves all rights and names the owners of the talk content.

## Verification

- **Execution verified**: The master gate ran with exit code 0 and all eleven checks passed. This run was on macOS.
- **Execution verified**: The gate rebuilt index.html and the SHA-256 hash stayed the same. The committed page matches its sources.
- **Execution verified**: The page was opened in headless Chrome. A tooltip opened on keyboard focus. The moon button changed the page to the dark theme, and the choice stayed after a reload. The screenshots in this README are from that run. The layout was also checked at widths of 320, 375, 768, and 1280 pixels.
- **Execution verified**: A fresh clone built the page and passed the gate with TRB_SKIP_CANON=1: nine checks passed and two were skipped.
- **Documented**: The commentator copied the numbers from the talk. Values read from slides and values heard in the audio are labelled separately. NAVER did not check them.

## Next steps

Read the page at https://grow1023.github.io/token-rag-brief/ or open index.html. The original talk is at https://d2.naver.com/helloworld/5087915. If you find a value that was copied wrongly, open an issue.

<details>
<summary>Source map</summary>

[JSON](docs/showcase/sources.json)

- `ev-build-doc`: `tools/build.py`, L2–L16 (Execution verified)
- `ev-build-charts`: `tools/build.py`, L33–L82 (Execution verified)
- `ev-build-grades`: `tools/build.py`, L86–L91 (Source inspected)
- `ev-build-structure`: `tools/build.py`, L296–L309 (Execution verified)
- `ev-build-main`: `tools/build.py`, L334–L364 (Execution verified)
- `ev-glossary-tool`: `tools/glossary.py`, L1–L8 (Execution verified)
- `ev-glossary-data`: `src/glossary.json`, L1–L142 (Documented)
- `ev-numbers-tool`: `tools/check_numbers.py`, L2–L10 (Execution verified)
- `ev-gate`: `gates/verify_token_rag_brief.sh`, L1–L271 (Execution verified)
- `ev-gate-skip`: `gates/verify_token_rag_brief.sh`, L7–L9 (Execution verified)
- `ev-gate-offline`: `gates/verify_token_rag_brief.sh`, L120–L142 (Execution verified)
- `ev-gate-private`: `gates/verify_token_rag_brief.sh`, L188–L204 (Execution verified)
- `ev-facts-note`: `evidence/facts.md`, L5–L5 (Documented)
- `ev-facts-grades`: `evidence/facts.md`, L7–L12 (Documented)
- `ev-facts-source`: `evidence/facts.md`, L14–L21 (Documented)
- `ev-facts-review`: `evidence/facts.md`, L136–L143 (Documented)
- `ev-tpl-toggle`: `src/index.template.html`, L10–L21 (Execution verified)
- `ev-tpl-sections`: `src/index.template.html`, L409–L934 (Documented)
- `ev-tpl-tooltip`: `src/index.template.html`, L968–L1050 (Execution verified)
- `ev-license`: `LICENSE`, L1–L3 (Documented)

- `figures-first` → `ev-build-charts`, `ev-build-structure`, `ev-tpl-sections`
- `terms-explained` → `ev-glossary-tool`, `ev-glossary-data`, `ev-tpl-tooltip`, `ev-gate`
- `numbers-traceable` → `ev-build-grades`, `ev-numbers-tool`, `ev-facts-grades`, `ev-gate`
- `write-sources` → `ev-build-doc`, `ev-tpl-sections`, `ev-glossary-data`
- `build-page` → `ev-build-main`, `ev-build-charts`, `ev-glossary-tool`, `ev-gate-offline`
- `check-page` → `ev-gate`, `ev-gate-skip`, `ev-gate-private`
- `read-offline` → `ev-tpl-sections`, `ev-tpl-toggle`
- `edit-rebuild` → `ev-build-main`, `ev-glossary-data`
- `share-one-file` → `ev-gate-offline`, `ev-facts-note`
- `not-affiliated` → `ev-facts-note`, `ev-facts-source`
- `korean-only` → `ev-tpl-sections`
- `speech-values` → `ev-facts-grades`, `ev-facts-note`
- `talk-scope` → `ev-facts-review`
- `browser-scope` → `ev-tpl-tooltip`
- `gate-local-scripts` → `ev-gate-skip`, `ev-gate`
- `licence-status` → `ev-license`
- `v-gate` → `ev-gate`
- `v-build` → `ev-build-main`, `ev-gate`
- `v-browser` → `ev-tpl-tooltip`, `ev-tpl-toggle`
- `v-clone` → `ev-gate-skip`, `ev-build-main`
- `v-talk-numbers` → `ev-facts-grades`, `ev-facts-source`
- `quickstart` → `ev-build-main`, `ev-gate`, `ev-gate-skip`

</details>
