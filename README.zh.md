# token-rag-brief

这是把一场关于“不浪费 token 的 RAG”的 NAVER D2 演讲整理成单页的韩语解说。数值被重新画成图表，每个术语都带有提示框。本文为独立解说。

[English](README.md) | [한국어](README.ko.md) | [日本語](README.ja.md) | **简体中文**

![token-rag-brief: 页面的真实截图（页面为韩语）](assets/zh/hero.png)

0.1.0 · All rights reserved

## 为什么使用

| | |
| --- | --- |
| 先看图，再读文字 | 15 个小节都以一句摘要和一幅图开头。构建脚本根据一张数据表画出 41 个图表；如果某个小节缺少图，构建就会停止。 |
| 每个术语都带有解释 | 页面解释了 35 个术语。术语每次出现时，鼠标悬停、键盘聚焦或点按都会打开提示框，术语表一节也有同样的解释。只要有一处缺少提示框，检查脚本（gate）就会失败。 |
| 每个数值都标明来源 | 每个论断都带有四种标签之一：幻灯片确认、依据演讲音频、官方文档确认、解说者的解读。页面中若出现 evidence/facts.md 里没有的测量数值，检查脚本（gate）会失败。 |

## 快速开始

需要一个网页浏览器。若要重新构建或检查页面，还需要 git、Python 3 和 bash。在终端中输入下面几行。第 2 行适用于 macOS，其他系统请用浏览器打开 index.html。第 3、4 行只在需要时执行。

```text
git clone https://github.com/grow1023/token-rag-brief.git
open token-rag-brief/index.html
python3 token-rag-brief/tools/build.py
TRB_SKIP_CANON=1 bash token-rag-brief/gates/verify_token_rag_brief.sh
```

页面无需网络连接即可打开。第 3 行会输出一行以“wrote index.html”开头的内容，并给出术语、图和图表的数量。第 4 行对每项检查输出一行 PASS，对跳过的两项检查各输出一行 SKIP，最后输出 GATE PASS。被跳过的两项检查需要本仓库中没有的脚本。

## 工作原理

页面由两个源文件构建，并由一个检查脚本（gate）检查。构建只使用 Python 标准库，不发起网络请求。

![工作原理: 说明示意图，并非实际应用截图](assets/zh/architecture.png)

### 1. 编写源文件

正文和图的布局在 src/index.template.html 中，图表和依据标签的位置用占位符标出。术语解释在 src/glossary.json 中。

### 2. 构建为单个文件

tools/build.py 把图表画成内联 SVG，并给术语表中的术语在每次出现处加上提示框。它生成的 index.html 内含样式和脚本，因此页面不加载任何外部资源。

### 3. 检查结果

检查脚本会重新构建页面并比较 SHA-256 哈希，然后检查提示框、数值和 HTML 结构。其中两项检查需要本地脚本，可以用 TRB_SKIP_CANON=1 跳过。

## 使用场景

### 不看视频也能读懂演讲

打开 index.html，按顺序阅读 15 个小节：问题、成本公式、三种策略、结构、测量结果以及解说者的评述。用太阳和月亮按钮可以切换浅色和深色主题。

### 修改句子或术语后重新构建

修改模板或术语表文件，运行 tools/build.py，然后运行检查脚本。如果术语表中有正文从未使用的术语，或有占位符未被替换，构建就会停止。

### 只分享一个文件

index.html 不使用外部资源，因此只需传递这一个文件。请保留“独立解说”的说明。

![先看图，再读文字: 页面的真实截图（页面为韩语）](assets/zh/gallery-1.png)

![每个术语都带有解释: 页面的真实截图（页面为韩语）](assets/zh/gallery-2.png)

![每个数值都标明来源: 页面的真实截图（页面为韩语）](assets/zh/gallery-3.png)

## 限制与隐私

- 本文是对一场公开演讲（NAVER D2，https://d2.naver.com/helloworld/5087915）的独立解说，并非由 NAVER 制作或审阅。演讲内容及其结果的权利归演讲者和 NAVER 所有。

- 页面正文只有韩语。README 有翻译，页面没有翻译。

- 部分数值只在演讲音频中出现，并取自机器转写的文本，因此可能有误。页面对这类数值加了标签。本仓库不包含幻灯片截图和转写文本。

- 数值来自一场演讲。样本大多较小，且来自一个人的环境，长任务的结果仍处于试点阶段。页面在每幅图旁注明了测量范围。

- 页面只在 macOS 的无头 Chrome 中检查过。其他浏览器、其他系统、打印视图以及完整的键盘 Tab 顺序均未检查。

- 检查脚本的 11 项检查中有 2 项会调用本仓库中没有的本地脚本。没有这些脚本时，除非设置 TRB_SKIP_CANON=1，否则检查会失败；被跳过的检查不算通过。检查脚本在 macOS 上运行过，未在 Linux 和 Windows 上测试。

- 未授予任何再利用许可。LICENSE 文件保留所有权利，并写明演讲内容的权利人。

## 验证状态

- **已验证运行**: 主检查脚本以退出码 0 结束，11 项检查全部通过。这是在 macOS 上运行的结果。
- **已验证运行**: 检查脚本重新构建了 index.html，SHA-256 哈希保持不变，说明仓库中的页面与源文件一致。
- **已验证运行**: 在无头 Chrome 中打开了页面。键盘聚焦时提示框打开。月亮按钮把页面切换到深色主题，重新加载后该选择仍然保留。本 README 中的截图来自这次运行。还在 320、375、768 和 1280 像素宽度下检查了布局。
- **已验证运行**: 在全新克隆的仓库中构建了页面，并以 TRB_SKIP_CANON=1 通过了检查脚本：9 项检查通过，2 项被跳过。
- **文档说明**: 数值由解说者从演讲中抄录。从幻灯片读到的数值和从音频听到的数值分别标注。这些数值未经 NAVER 核对。

## 下一步

可以在 https://grow1023.github.io/token-rag-brief/ 直接阅读页面，也可以打开 index.html。原始演讲见 https://d2.naver.com/helloworld/5087915 。如果发现抄录有误的数值，请提交 issue。

<details>
<summary>依据列表</summary>

[JSON](docs/showcase/sources.json)

- `ev-build-doc`: `tools/build.py`, L2–L16 (已验证运行)
- `ev-build-charts`: `tools/build.py`, L33–L82 (已验证运行)
- `ev-build-grades`: `tools/build.py`, L86–L91 (已检查代码)
- `ev-build-structure`: `tools/build.py`, L296–L309 (已验证运行)
- `ev-build-main`: `tools/build.py`, L334–L364 (已验证运行)
- `ev-glossary-tool`: `tools/glossary.py`, L1–L8 (已验证运行)
- `ev-glossary-data`: `src/glossary.json`, L1–L142 (文档说明)
- `ev-numbers-tool`: `tools/check_numbers.py`, L2–L10 (已验证运行)
- `ev-gate`: `gates/verify_token_rag_brief.sh`, L1–L271 (已验证运行)
- `ev-gate-skip`: `gates/verify_token_rag_brief.sh`, L7–L9 (已验证运行)
- `ev-gate-offline`: `gates/verify_token_rag_brief.sh`, L120–L142 (已验证运行)
- `ev-gate-private`: `gates/verify_token_rag_brief.sh`, L188–L204 (已验证运行)
- `ev-facts-note`: `evidence/facts.md`, L5–L5 (文档说明)
- `ev-facts-grades`: `evidence/facts.md`, L7–L12 (文档说明)
- `ev-facts-source`: `evidence/facts.md`, L14–L21 (文档说明)
- `ev-facts-review`: `evidence/facts.md`, L136–L143 (文档说明)
- `ev-tpl-toggle`: `src/index.template.html`, L10–L21 (已验证运行)
- `ev-tpl-sections`: `src/index.template.html`, L409–L934 (文档说明)
- `ev-tpl-tooltip`: `src/index.template.html`, L968–L1050 (已验证运行)
- `ev-license`: `LICENSE`, L1–L3 (文档说明)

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
