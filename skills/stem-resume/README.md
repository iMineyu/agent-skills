# stem-resume

面向理工科与工程岗位的简历撰写、诊断、JD 定制、排版与 PDF 导出 Skill。遵循开放 `SKILL.md` 规范，不绑定特定 Agent 生态，支持 Codex CLI、Claude Code、Antigravity 及其他 AI Coding Agent。

> 本文件面向**人类使用者**说明用法与环境；Agent 执行规则见 [SKILL.md](./SKILL.md)。

---

## 适用学科

不局限于软件工程，内置分学科指标、生命周期阶段与技能轴参考，并在遇到未覆盖的冷门细分方向时主动向使用者反向校准行业口径：

- **软件 / 系统 / 基础设施 / AI / 数据工程**
- **电子电气（EE）/ 集成电路（数字 ASIC、模拟 IC、FPGA）/ 嵌入式与固件 / 硬件整机**
- **自动化 / 机器人 / 控制与机电一体化**
- **机械结构 / 航空航天 / 车辆 / 热管理与制造工程**
- **材料 / 化工过程 / 新能源（电池、光伏）/ 生物医学工程**
- **土木结构 / 环境工程 / 工业工程（IE）**
- **理工科科研 / 硕博求职 / 工业研发简历与学术 CV 区分**

---

## 核心机制

1. **5 模式任务分流**：按你的请求精确执行（仅诊断、局部修改/JD 定制、全流程重写、仅排版、仅导出 PDF），不擅自扩权重写。
2. **防虚标与术语保真**：区分事实来源等级、严格界定仿真/POC/样机/中试/量产边界，不编造缺失数字或标准号，不擅自改写你不熟悉的专业术语。
3. **自适应深挖与陌生领域校准**：素材单薄时按项目 1–2 题/轮深挖，素材完备时走快速核查；冷门领域先反问行业考核标尺再动笔。
4. **隔离冷读评审 + 主 Agent 仲裁**：主 Agent 负责对照原始材料核查事实，子 Agent 在隔离上下文中仅看脱敏 Markdown 模拟陌生面试官 15 秒冷读并输出 1–3 个高危追问（不支持隔离的宿主自动降级为显式标注的同上下文自审）。
5. **Markdown 先行 + 瑞士极简排版**：先定稿纯 Markdown，用户确认事实后再编译为单栏 ATS 友好的中/英文 HTML（支持 A4、US Letter 及弹性页数），并通过本地脚本原子导出与校验 PDF。

---

## 常用触发示例

安装后，直接把旧简历、项目笔记、论文/报告或目标 JD 发给 Agent，例如：

- **仅诊断（不改写、不生成文件）**
  > 用 `stem-resume` 审一下这份简历，按风险列出漏洞、疑似虚标点和最容易被深挖的问题。
- **针对 JD 定制**
  > 用 `stem-resume` 按这份 JD 调整我的简历，顺便告诉我真实匹配度和客观缺口，不要硬凑没做过的东西。
- **从零 / 全流程重写**
  > 用 `stem-resume` 帮我重写一份面向热管理结构工程师的中文 A4 简历，先拷打我把经历挖实再出稿。
- **已定稿，只做极简排版与 PDF 导出**
  > 用 `stem-resume` 把这份确认好的 Markdown 排成英文 US Letter 一页 HTML，并导出校验 PDF。

---

## 目录结构

```text
stem-resume/
├── SKILL.md                         # Agent 执行主规范（流程、护栏、隔离与确认门禁）
├── README.md                        # 本使用说明
├── references/
│   ├── domain-adapters.md           # 7 大理工科板块指标库、阶段词汇与板块排序
│   ├── writing-playbook.md          # Bullet 句式、四段式防幻觉改写示例与拆雷指南
│   └── layout-spec.md               # 瑞士极简四级层级、密度变量与打印/ATS 核查
├── resources/
│   ├── template-zh.html             # 中文 A4 单文件极简模板（变量化密度调节）
│   └── template-en.html             # 英文 A4 / US Letter 单文件极简模板
├── examples/
│   └── anonymized-sample-zh.md      # 完全脱敏的跨学科（机电/嵌入式控制）标杆草稿
└── scripts/
    └── export_pdf.py                # 原子化无头 PDF 导出 + 页数/纸型/文本校验
```

---

## 安装

- **Skills CLI**：
  ```bash
  npx skills add Ayoro/agent-skills --skill stem-resume
  ```
- **手动安装**：将本目录复制或软链接到对应工具目录：
  - Codex CLI / 通用目录：`~/.agents/skills/stem-resume`
  - Claude Code：`~/.claude/skills/stem-resume`
  - Antigravity：`~/.agents/skills/stem-resume` 或 `~/.gemini/config/skills/stem-resume`

---

## PDF 导出脚本速查

`scripts/export_pdf.py` 仅依赖 Python 3.9+ 标准库和本机 Chrome / Chromium / Edge / Brave（零第三方 pip 包）：

```bash
# 不限页数，仅导出并校验 A4 纸型
python3 scripts/export_pdf.py resume.html -o resume.pdf --paper a4

# 卡 1 页上限 + US Letter + 可选纯文本抽检（需 pdftotext）
python3 scripts/export_pdf.py resume.html -o resume.pdf --paper letter --max-pages 1 --check-text
```

- **解析器优先级**：`pdfinfo` → 已安装的 `pypdf` / `PyPDF2` / `pymupdf` → macOS 原生 `CoreGraphics`（内置，免装依赖） → 平衡字典纯 Python 回退。
- **退出码**：`0` 通过 · `1` 环境/路径/导出失败 · `2` 参数错误 · `3` 超出 `--max-pages` · `4` PDF 无法可靠验证（绝不误放行） · `5` 纸型与 `--paper` 不符。
- **无无头浏览器时**：直接用浏览器打开 `resume.html` 打印存 PDF，选择目标纸型（A4/Letter）、缩放 `100%`、保持**默认页边距**、关闭页眉页脚并在预览确认后保存。
