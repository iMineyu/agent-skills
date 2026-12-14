# agent-skills

通用、无平台锁定的 AI Agent Skills 集合。遵循开放的 `SKILL.md` 目录规范，可在 **Codex CLI**、**Claude Code**、**Antigravity** 及其他支持 Agent Skills 的工具中直接使用。

---

## Skills 清单

| Skill | 适用场景 | 核心特点 | 文档 |
| :--- | :--- | :--- | :--- |
| `stem-resume` | 理工科与工程类简历撰写、诊断、JD 定制、排版与 PDF 导出（软件、AI、EE/IC、嵌入式、机器人、机械/热管理/制造、材料/化工/能源/生医、土木/环境/IE、科研） | 5 模式任务分流、事实来源与防虚标护栏、陌生细分领域主动校准、隔离冷读评审（含降级路径）、瑞士极简单栏中英文模板、原子化 PDF 导出与页数/纸型校验 | [README](./skills/stem-resume/README.md) · [SKILL.md](./skills/stem-resume/SKILL.md) |

---

## 安装方式

### 方式一：通过 Skills CLI 安装

```bash
npx skills add Ayoro/agent-skills
```

仅安装单个 Skill：

```bash
npx skills add Ayoro/agent-skills --skill stem-resume
```

### 方式二：Git 克隆 + 复制或软链接（跨工具通用）

```bash
git clone https://github.com/Ayoro/agent-skills.git
```

将 `skills/<skill-name>` 复制或软链接到你所用工具的 Skills 目录：

- **Codex CLI / 跨工具通用目录**（推荐）：
  ```bash
  mkdir -p ~/.agents/skills
  ln -s "$(pwd)/agent-skills/skills/stem-resume" ~/.agents/skills/stem-resume
  ```
  *(如 Codex 仅扫描 `~/.codex/skills/`，同步软链接到该目录即可。)*
- **Claude Code**：
  ```bash
  mkdir -p ~/.claude/skills
  ln -s "$(pwd)/agent-skills/skills/stem-resume" ~/.claude/skills/stem-resume
  ```
- **Antigravity**：
  `~/.agents/skills/` 会自动发现，也可放入 `~/.gemini/config/skills/`。
- **项目级共享**：将目标 Skill 目录复制到任意仓库的 `.agents/skills/`（或 `.claude/skills/`）中即可随仓库生效。

---

## `stem-resume` 快速上手与环境说明

- **触发示例**：直接提供旧简历、项目笔记或目标 JD，向 Agent 说明需求，例如：
  - 「用 `stem-resume` 帮我诊断这份简历的风险和漏洞」（只审不改）
  - 「用 `stem-resume` 帮我重写一份面向嵌入式控制岗位的简历」（全流程）
  - 「用 `stem-resume` 帮我把定稿 Markdown 排成 A4 HTML 并导出 PDF」（仅排版导出）
- **环境依赖**：
  - 诊断、改写、生成 Markdown / HTML：**零依赖**（可直接用浏览器打开 `resume.html`，选目标纸型、缩放 `100%`、默认边距、关闭页眉页脚另存 PDF）。
  - 命令行自动化导出与页数/纸型校验（`scripts/export_pdf.py`）：仅需 `Python 3.9+`（零第三方 pip 包）及本机 `Chrome / Chromium / Edge / Brave`。
    - macOS 默认通过系统原生 `CoreGraphics` 校验页数与每页纸型，无需额外安装依赖；
    - Linux / Windows 如需最高精度 PDF 校验与纯文本抽检，建议安装 `poppler`（含 `pdfinfo` / `pdftotext`）或 `pip install pypdf`。

---

## License

[MIT](./LICENSE)
