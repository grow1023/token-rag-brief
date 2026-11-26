# token-rag-brief

토큰 낭비 없는 RAG를 다룬 NAVER D2 발표를 한 장으로 풀어 쓴 한국어 해설입니다. 수치를 도표로 다시 그렸고 용어마다 툴팁을 붙였습니다. 독립된 해설입니다.

[English](README.md) | **한국어** | [日本語](README.ja.md) | [简体中文](README.zh.md)

![token-rag-brief: 실제 페이지 화면입니다](assets/ko/hero.png)

0.1.0 · All rights reserved

## 왜 쓰나요

| | |
| --- | --- |
| 글보다 그림이 먼저 나옵니다 | 15개 절이 모두 요약 한 문장과 그림으로 시작합니다. 빌드 스크립트가 표 하나에 모은 값으로 도표 41개를 그리며, 그림이 빠진 절이 있으면 빌드가 멈춥니다. |
| 용어마다 풀이가 붙어 있습니다 | 페이지는 용어 35개를 풀이합니다. 용어가 나올 때마다 마우스를 올리거나, 키보드로 초점을 옮기거나, 손가락으로 누르면 툴팁이 열리고, 같은 풀이가 용어집 절에도 있습니다. 툴팁이 빠진 곳이 하나라도 있으면 게이트가 실패합니다. |
| 수치마다 출처를 밝힙니다 | 주장에는 네 가지 꼬리표 가운데 하나가 붙습니다. 슬라이드 확인, 발표 음성 기준, 공식 문서 확인, 해설자의 해석입니다. 페이지에 evidence/facts.md에 없는 측정 수치가 들어가면 게이트가 실패합니다. |

## 빠른 시작

웹 브라우저가 필요합니다. 페이지를 다시 만들거나 검사하려면 git, Python 3, bash도 필요합니다. 아래 줄을 터미널에 입력합니다. 둘째 줄은 macOS용이며, 다른 환경에서는 index.html을 브라우저로 엽니다. 셋째 줄과 넷째 줄은 필요할 때만 실행합니다.

```text
git clone https://github.com/grow1023/token-rag-brief.git
open token-rag-brief/index.html
python3 token-rag-brief/tools/build.py
TRB_SKIP_CANON=1 bash token-rag-brief/gates/verify_token_rag_brief.sh
```

페이지는 네트워크 연결 없이 열립니다. 셋째 줄은 "wrote index.html"로 시작하는 한 줄을 출력하고 용어, 그림, 도표의 개수를 알려 줍니다. 넷째 줄은 검사마다 PASS 한 줄을, 건너뛴 검사 두 개에는 SKIP 한 줄씩을 출력한 뒤 GATE PASS를 출력합니다. 건너뛴 두 검사에는 이 저장소에 없는 스크립트가 필요합니다.

## 어떻게 작동하나요

페이지는 원본 파일 두 개로 만들고 게이트 하나로 검사합니다. 빌드는 Python 표준 라이브러리만 쓰며 네트워크를 호출하지 않습니다.

![어떻게 작동하나요: 설명용 도식이며 실제 앱 화면이 아닙니다](assets/ko/architecture.png)

### 1. 원본 작성

글과 그림의 배치는 src/index.template.html에 있고, 도표와 근거 꼬리표가 들어갈 자리는 자리표시자로 표시합니다. 용어 풀이는 src/glossary.json에 있습니다.

### 2. 파일 하나로 빌드

tools/build.py가 도표를 인라인 SVG로 그리고, 용어집의 용어가 나오는 곳마다 툴팁을 붙입니다. 스타일과 스크립트를 모두 담은 index.html을 만들기 때문에 페이지는 외부 자원을 불러오지 않습니다.

### 3. 결과 검사

게이트는 페이지를 다시 만들어 SHA-256 해시를 비교한 뒤 툴팁, 수치, HTML 구조를 검사합니다. 검사 가운데 두 개에는 로컬 스크립트가 필요하며 TRB_SKIP_CANON=1로 건너뛸 수 있습니다.

## 사용 예시

### 영상 없이 발표 내용 읽기

index.html을 열고 15개 절을 순서대로 읽습니다. 문제 제기, 비용 공식, 세 가지 정책, 구조, 측정 결과, 해설자의 검토 순서입니다. 해·달 버튼으로 라이트 테마와 다크 테마를 바꿀 수 있습니다.

### 문장이나 용어를 고치고 다시 빌드하기

템플릿이나 용어집 파일을 고친 뒤 tools/build.py를 실행하고 게이트를 실행합니다. 본문에 쓰이지 않는 용어가 용어집에 있거나 자리표시자가 남아 있으면 빌드가 멈춥니다.

### 파일 하나로 전달하기

index.html은 외부 자원을 쓰지 않으므로 이 파일 하나만 전달하면 됩니다. 독립된 해설이라는 안내 문구는 그대로 둡니다.

![글보다 그림이 먼저 나옵니다: 실제 페이지 화면입니다](assets/ko/gallery-1.png)

![용어마다 풀이가 붙어 있습니다: 실제 페이지 화면입니다](assets/ko/gallery-2.png)

![수치마다 출처를 밝힙니다: 실제 페이지 화면입니다](assets/ko/gallery-3.png)

## 한계와 개인정보

- 공개된 발표 한 편(NAVER D2, https://d2.naver.com/helloworld/5087915)을 독립적으로 해설한 문서입니다. NAVER가 만들거나 검토하지 않았습니다. 발표 내용과 결과에 대한 권리는 발표자와 NAVER에 있습니다.

- 페이지 본문은 한국어로만 제공됩니다. README는 번역했지만 페이지는 번역하지 않았습니다.

- 일부 값은 발표 음성으로만 확인했고 기계가 받아쓴 글에서 옮겼기 때문에 오류가 있을 수 있습니다. 페이지는 그런 값에 꼬리표를 붙였습니다. 이 저장소에는 슬라이드 캡처와 전사문이 없습니다.

- 수치는 발표 한 편에서 나왔습니다. 표본은 대부분 작고 한 사람의 환경에서 나온 값이며, 긴 과제 결과는 파일럿 단계입니다. 페이지는 그림마다 측정 범위를 함께 적었습니다.

- 화면은 macOS의 헤드리스 Chrome에서만 확인했습니다. 다른 브라우저, 다른 운영체제, 인쇄 화면, 키보드 탭 순서 전체는 확인하지 않았습니다.

- 게이트의 검사 열한 개 가운데 두 개는 이 저장소에 없는 로컬 스크립트를 호출합니다. 그 스크립트가 없으면 TRB_SKIP_CANON=1을 설정하지 않는 한 게이트가 실패하며, 건너뛴 검사는 통과한 것이 아닙니다. 게이트는 macOS에서 실행했고 Linux와 Windows에서는 시험하지 않았습니다.

- 재사용 허락은 부여하지 않았습니다. LICENSE 파일은 모든 권리를 유보하며 발표 내용의 권리자를 밝힙니다.

## 검증 상태

- **실행 확인**: 마스터 게이트가 종료 코드 0으로 끝났고 검사 열한 개가 모두 통과했습니다. macOS에서 실행한 결과입니다.
- **실행 확인**: 게이트가 index.html을 다시 만들었고 SHA-256 해시가 같았습니다. 저장소의 페이지가 원본 파일과 일치한다는 뜻입니다.
- **실행 확인**: 헤드리스 Chrome에서 페이지를 열었습니다. 키보드 초점으로 툴팁이 열렸습니다. 달 버튼을 누르자 다크 테마로 바뀌었고, 새로 고친 뒤에도 선택이 유지되었습니다. 이 README의 화면은 그 실행에서 찍었습니다. 320, 375, 768, 1280픽셀 너비에서도 배치를 확인했습니다.
- **실행 확인**: 새로 복제한 저장소에서 페이지를 빌드했고 TRB_SKIP_CANON=1로 게이트를 통과했습니다. 검사 아홉 개가 통과했고 두 개는 건너뛰었습니다.
- **문서 기준**: 수치는 해설자가 발표에서 옮겼습니다. 슬라이드에서 읽은 값과 음성으로 들은 값을 구분해 표시했습니다. NAVER가 확인한 값이 아닙니다.

## 다음 단계

페이지는 https://grow1023.github.io/token-rag-brief/ 에서 바로 볼 수 있고, index.html을 열어도 됩니다. 원문 발표는 https://d2.naver.com/helloworld/5087915 에 있습니다. 잘못 옮긴 값을 발견하시면 이슈로 알려 주십시오.

<details>
<summary>근거 목록</summary>

[JSON](docs/showcase/sources.json)

- `ev-build-doc`: `tools/build.py`, L2–L16 (실행 확인)
- `ev-build-charts`: `tools/build.py`, L33–L82 (실행 확인)
- `ev-build-grades`: `tools/build.py`, L86–L91 (코드 확인)
- `ev-build-structure`: `tools/build.py`, L296–L309 (실행 확인)
- `ev-build-main`: `tools/build.py`, L334–L364 (실행 확인)
- `ev-glossary-tool`: `tools/glossary.py`, L1–L8 (실행 확인)
- `ev-glossary-data`: `src/glossary.json`, L1–L142 (문서 기준)
- `ev-numbers-tool`: `tools/check_numbers.py`, L2–L10 (실행 확인)
- `ev-gate`: `gates/verify_token_rag_brief.sh`, L1–L271 (실행 확인)
- `ev-gate-skip`: `gates/verify_token_rag_brief.sh`, L7–L9 (실행 확인)
- `ev-gate-offline`: `gates/verify_token_rag_brief.sh`, L120–L142 (실행 확인)
- `ev-gate-private`: `gates/verify_token_rag_brief.sh`, L188–L204 (실행 확인)
- `ev-facts-note`: `evidence/facts.md`, L5–L5 (문서 기준)
- `ev-facts-grades`: `evidence/facts.md`, L7–L12 (문서 기준)
- `ev-facts-source`: `evidence/facts.md`, L14–L21 (문서 기준)
- `ev-facts-review`: `evidence/facts.md`, L136–L143 (문서 기준)
- `ev-tpl-toggle`: `src/index.template.html`, L10–L21 (실행 확인)
- `ev-tpl-sections`: `src/index.template.html`, L409–L934 (문서 기준)
- `ev-tpl-tooltip`: `src/index.template.html`, L968–L1050 (실행 확인)
- `ev-license`: `LICENSE`, L1–L3 (문서 기준)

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
