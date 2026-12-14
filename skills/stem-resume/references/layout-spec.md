# Swiss-Minimalist Resume Layout Specification

Reference guide for Stage 4 (HTML compilation & PDF QA). Defines an
ATS-oriented, single-column monochrome grid for fast human scanning and clean
plain-text extraction.

---

## 1. Visual Hierarchy (Strict 4-Tier Monochrome Scale)

Avoid decorative colors, sidebar columns, headshots (unless explicitly required
by a specific employer), icon fonts, and skill progress bars. Establish visual
hierarchy strictly through weight, size, spacing, and grayscale contrast.

All values below match `resources/template-zh.html` and
`resources/template-en.html` directly:

| Tier | Elements | Template Default (ZH / EN) | Weight | Color | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Tier 1** | Candidate Name (`h1`) | `18.5pt` / `18pt` | `700` | `#000000` | Asymmetric bar with right-aligned contact; `1.5px solid #111111` rule |
| **Tier 1B** | Section Headings (`h2`) | `9.8pt` / `9.4pt` | `700` | `#000000` | `0.75px solid #c8c8c8` rule; `break-after: avoid` |
| **Tier 2** | Organization (`.company`) | `10.6pt` / `10.2pt` | `700` | `#000000` | Inline muted `.role` (`9.1pt`, `#4a4a4a`); right-aligned `.date` (`8.6pt` / `8.5pt`, `#666666`, `tabular-nums`) |
| **Tier 2B** | School (`.edu-school`) | `9.8pt` / `9.6pt` | `700` | `#000000` | Paired with `.role` and `.date`; optional `.edu-meta` (`8.7pt` / `8.6pt`, `#555555`) |
| **Tier 3** | Sub-project Title (`.sub-title`) | `9.1pt` / `9.2pt` | `600` | `#1f1f1f` | Right-aligned `.sub-stack` tags (`8.1pt` / `8pt`, `#777777`, allowed to wrap cleanly on narrow/long lines) |
| **Tier 4** | Body Bullets (`li`) & Skills | `9.0pt` / `9.0pt` | `400` | `#2b2b2b` | Line height `1.48` (ZH) / `1.44` (EN); `#999999` markers; left-aligned (`text-align: left`, never `justify`) |

*(Note: The `8.2pt` hard floor below applies to body copy `--font-size`, not
secondary metadata tags such as `.sub-stack`.)*

---

## 2. Density Presets & Hard Floor (CSS Variables Only)

Tune spacing via `:root` CSS variables—never scatter inline `style="..."`
overrides across bullets. When changing `--page-margin-y` or `--page-margin-x`,
also update the literal `@page { margin: ...; }` fallback line in the same
stylesheet so print engines with inconsistent `@page` variable support stay in
sync.

| CSS Variable | Relaxed | **Standard (Default)** | Compact | **Hard Floor (Never Cross)** |
| :--- | :--- | :--- | :--- | :--- |
| `--page-margin-y` | `13mm` | `11mm` | `9.5mm` | `9mm` |
| `--page-margin-x` | `15mm` | `13.5mm` | `12mm` | `11mm` |
| `--font-size` | `9.3pt` | `9.0pt` | `8.5pt` | `8.2pt` |
| `--line-height` (ZH / EN) | `1.52` / `1.48` | `1.48` / `1.44` | `1.42` / `1.38` | `1.36` / `1.34` |
| `--section-gap` | `11.5pt` | `10pt` | `8pt` | `7pt` |
| `--entry-gap` | `11pt` | `9.5pt` | `7.5pt` | `6.5pt` |
| `--project-gap` | `6pt` | `5pt` | `4pt` | `3.5pt` |
| `--bullet-gap` | `2.6pt` | `2pt` | `1.5pt` | `1.2pt` |

### Overflow Decision Rule (When Targeting Fixed Page Cap)
1. Never cross the Hard Floor (`8.2pt` body font, `9mm` vertical / `11mm`
   horizontal margin).
2. If content still exceeds the user's page cap under Compact, return to
   `resume_draft.md` and trim low-signal words without removing factual
   qualifiers (`POC`, `仿真`, `协助`, test conditions).
3. **Visual QA Guideline (manual check, not script-measured)**: When targeting
   1 page, aim visually for ~85%–95% page height so cross-OS font differences
   (`PingFang SC` vs `Microsoft YaHei`) do not accidentally spill 1–2 lines.

---

## 3. Paper Size & Language Rules

- **Chinese (`template-zh.html`)**:
  - Default paper: **A4** (`210mm × 297mm`; printable area `183 × 275mm` at
    default margins).
  - Font stack: `"PingFang SC", -apple-system, BlinkMacSystemFont, "Hiragino Sans GB", "Microsoft YaHei", "Helvetica Neue", Arial, sans-serif`.
  - `--skill-cat-width`: `64pt`.
  - Typographic hygiene: ` – ` en-dash with spaces for date ranges, ASCII
    digits/units with natural spacing, `·` for compact inline separators.
- **English (`template-en.html`)**:
  - Default paper: **A4** (`210mm × 297mm`).
  - **US Letter** (`8.5in × 11in`, ~17.6mm shorter than A4—roughly 3–4 fewer
    body lines): update **all three** declarations in sync (`--page-width: 8.5in`,
    `--page-height: 11in`, and `@page { size: letter; }`), then run
    `export_pdf.py --paper letter` to verify the exported PDF matches.
  - Font stack: `"Inter", "Helvetica Neue", -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif`.
  - `--skill-cat-width`: `98pt`.
  - Tense hygiene: Past tense for completed work, present tense only for
    current ongoing work; omit photo, age, gender, and marital status.

---

## 4. Multi-Page Pagination, ATS & Manual Print Checks

- **Multi-Page Mode**: Adding `class="page multi-page"` provides a continuous
  screen preview (`height: auto; min-height: var(--page-height)`). Actual page
  breaks are determined during print/PDF export; `@media print` guards
  headings (`break-after: avoid`) and individual bullets/rows
  (`break-inside: avoid`, `orphans: 2; widows: 2`). Inspect the real exported
  PDF visually to confirm clean breaks and avoid a sparse 3-line trailing page.
- **ATS-Oriented Extraction Check**:
  - Maintain single-column top-to-bottom DOM reading order and include literal
    whitespace between `.skill-cat` and `.skill-val` spans.
  - When `pdftotext` is available, run `pdftotext -layout resume.pdf -` (or
    `export_pdf.py --check-text`) to verify intact contact details, dates,
    units, CJK glyphs (watch for missing Chinese fonts on minimal Linux hosts),
    and zero `{{...}}` leftovers.
- **Manual Browser Print Fallback** (when headless export is unavailable):
  1. Select target paper (`A4` or `US Letter`).
  2. Set scale to `100%`.
  3. Keep `Margins: Default` so `@page` margins are honored (avoid forcing
     `Margins: None`, which can strip page margins when `@media print` zeroes
     `.page` padding).
  4. Turn off browser headers/footers and inspect the preview before saving.
