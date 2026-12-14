# STEM Engineering Resume Writing Playbook

Reference for Stage 2 (Markdown drafting). Turn verified engineering facts into
dense, falsifiable, interview-proof bullets without ever inventing missing
details.

---

## 1. Core Bullet Structure

Avoid bloated 4-sentence textbook STAR narratives. Aim for a compact,
high-signal engineering statement:

> **[Ownership / Action Verb] + [Engineering Object & Constraint] + [Concrete Mechanism / Trade-off] + [Verifiable Outcome Under Conditions]**

- **Length heuristic**: ~45–95 Chinese characters (or 18–35 English words) is a
  good initial target, but **do not clip core technical trade-offs mechanically**.
  Let rendered line wrapping (typically 1–3 lines) and idea independence govern
  length; split a bullet when it combines two unrelated mechanisms or lifecycle
  stages.

### Ownership & Verb Calibration

Use neutral, verifiable verbs that declare the exact ownership boundary:

| Real Boundary | Chinese Verbs | English Verbs |
| :--- | :--- | :--- |
| Solo end-to-end | 独立负责、独立重构、独立搭建、从零实现 | Owned end-to-end, Architected and delivered, Rebuilt independently |
| Design / technical lead | 主导设计、主导重构、主导攻关、牵头落地 | Led design/architecture of, Spearheaded, Drove |
| Core contributor | 设计并实现、开发、优化、定位并解决、二次开发 | Engineered, Implemented, Profiled and resolved, Customized |
| Bounded / collaborative | 配合、参与、协同推进、完成 POC 验证、开展仿真评估 | Collaborated on, Contributed to, Prototyped (POC), Evaluated via simulation |

Avoid empty verbs ("深入参与"、"全面负责"、"赋能"、"深度优化") unless
immediately followed by the concrete engineering mechanism.

---

## 2. Four-Part Rewrite Calibration (Preventing Hallucinated Details)

Every rewrite below explicitly separates **raw input**, **facts confirmed during
interviewing**, **evidence-backed rewrite**, and **safe conservative rewrite
when extra facts are unavailable**. Never add facts that were not confirmed.

### A. Software / Systems Engineering
- **Raw statement**: 负责服务器压测引擎重构和性能优化，大幅提升并发能力，代码量超 10 万行。
- **Verified facts (from interview/docs)**: Led refactor and extracted shared
  framework library; adopted event-loop I/O (`gnet`), object pooling, partial
  field unpacking, and hot-path encryption optimization (`AES 热点裁剪`); under
  high-throughput state-sync packet workload, single-core capacity rose from
  ~100 to ~2,000 connections and memory dropped from 300MB–1GB to 80–100MB.
- **Evidence-backed rewrite**: 主导压测引擎重构，抽离通用框架库并引入事件循环网络模型、对象池、协议字段局部解包及加密处理热点优化；高吞吐同步包场景单核承载由 ~100 提至 ~2,000 并发，内存由 300MB–1GB 压降至 80–100MB。
- **Safe rewrite if extra facts are unavailable**: 参与服务器压测引擎重构与性能优化，聚焦高并发场景下的资源占用与链路瓶颈治理（剔除无意义代码行数与空泛“大幅提升”）。
- *Note*: Preserve exact technical phrasing (`热点优化`/`热点裁剪`) rather than
  introducing unproven judgments like "冗余加密".

### B. Hardware / Embedded / Robotics
- **Raw statement**: 负责工业机器人控制器硬件和底层驱动开发，稳定性显著提升，保障产品顺利量产。
- **Verified facts**: Led schematic & SI/PI review of 8-layer main control PCB
  for 6-axis controller; isolated common-mode noise causing EtherCAT 1kHz frame
  drops; passed `GB/T 17626.4` EFT/B immunity Level 3 (Criterion A) re-test;
  entered EVT→PVT trial run (200 units built, 195 first-pass = 97.5% FPY).
- **Evidence-backed rewrite**: 主导六轴控制器 8 层主控板原理图与 SI/PI 评审，定位并解决 EtherCAT 1kHz 周期下的共模干扰与丢帧问题；整板通过 GB/T 17626.4 电快速瞬变脉冲群抗扰度 3 级（判据 A）测试，支撑 EVT→PVT 首批 200 台试产（一次通过 195 台，直通率 97.5%）。
- **Safe rewrite if extra facts are unavailable**: 负责工业机器人控制器硬件评审与底层驱动联调，排查通信稳定性与抗扰度问题，配合样机复测与试产导入。

### C. Mechanical / Thermal / Manufacturing
- **Raw statement**: 运用 SolidWorks 和 ANSYS 进行电池包结构与散热优化，减轻重量并降低成本。
- **Verified facts**: Same object (`动力电池包下箱体`); topology optimization +
  die-casting DFM redesign for `35 g` shock and `IP67` sealing targets; ANSYS
  thermal simulation correlated against 6-point thermocouple bench tests at 45°C
  ambient full load (max temperature-rise error < 2.5°C); achieved 14.2% mass
  reduction on T1 trial castings; supplier trial-molding quote indicates ~18 RMB
  unit BOM reduction (not yet in mass production).
- **Evidence-backed rewrite**: 主导动力电池包下箱体拓扑优化与压铸 DFM 改型（面向 35 g 冲击与 IP67 密封设计目标），完成 ANSYS 热仿真并与 45°C 环温满载 6 点热电偶实测对标（最大温升误差 < 2.5°C）；T1 试模样件减重 14.2%，按试模供应商报价测算单件 BOM 降本约 18 元。
- **Safe rewrite if extra facts are unavailable**: 基于 SolidWorks 与 ANSYS 开展动力电池包结构与散热改型设计，兼顾轻量化、可制造性（DFM）与成本约束。
- *Note*: Keep the component subject identical, and separate design targets,
  correlated simulation, trial tooling status, and quoted vs mass-prod cost.

### D. Materials / Chemical / Energy
- **Raw statement**: 研发新型正极材料配方，大幅提高电池循环寿命和能量密度。
- **Verified facts**: 24-run orthogonal DOE optimizing high-Ni NCM surface
  coating & sintering temperature profile; SEM/XRD/EIS characterization
  confirmed reduced intergranular microcracking; on lab pouch cells at
  1C/45°C, 1,000-cycle capacity retention improved from 78.5% to 86.2%;
  subsequently completed 3 batches of 50 kg pilot-line feed validation (batch
  capacity CV < 1.2%).
- **Evidence-backed rewrite** (split cleanly by evidence stage):
  - 通过 24 组正交 DOE 优化高镍三元正极表面包覆工艺与烧结温区窗口，经 SEM/XRD/EIS 表征证实晶界微裂纹减少；实验软包电芯在 1C/45°C 下 1,000 周容量保持率由 78.5% 提至 86.2%。
  - 推进该工艺 50 kg 级单批投料中试放大（连续 3 批同型号中试设备验证，批间比容量变异系数 CV < 1.2%）。
- **Safe rewrite if extra facts are unavailable**: 开展高镍三元正极包覆与烧结工艺窗口优化，结合材料表征与电化学循环测试验证工艺改进效果。
- *Note*: Characterization tools (`SEM/XRD/EIS`) verify outcomes—they do not
  cause microcrack suppression.

---

## 3. Five Anti-Patterns to Eliminate Immediately

1. **Self-Evaluation Fluff ("自我评价")**: Delete "学习能力强、抗压、热爱技术".
2. **Vanity or Unverifiable Metrics**:
   - Never cite raw LOC ("编写 50W 行代码"), PPT counts, or unmeasured
     "提效 300%".
   - If an automation or AI workflow did not cut total wall-clock time, state
     verified gains instead (async handoff, lower skill threshold, wider
     coverage, deterministic quality gates).
3. **Stage Inflation**: Never upgrade FEA/CFD simulation, a 2-day POC, or
   coin-cell/beaker trials into production rollout or mastery. Keep exact
   stage qualifiers intact even when trimming for space.
4. **Disconnected Skill Soup**: Every item in the Skills section and every
   sub-project tag must be backed by concrete usage in the Experience/Projects
   bullets.
5. **Flat Space Allocation**: Weight space by target relevance and technical
   density rather than uniform chronology. Default guide for a 1-page resume
   (adjust freely for 2-page or academic CVs):
   - Core / most relevant experience or flagship projects: **~60%**
   - Earlier or supporting experience: **~25%**
   - Skills + Education (+ optional Patents/Publications): **~15%**

---

## 4. Valid Qualitative Evidence When Hard Numbers Are Unavailable

When real metrics do not exist or cannot be disclosed under NDA, rely on
verifiable structural facts instead of inventing numbers:

- **Scope & Adoption**: Number of product lines, SKUs, subsystems, labs, or
  teams actually adopting the design/tool.
- **Explicit Gates & Standards**: Specific test parts/criteria passed, design
  reviews cleared, or formal engineering sign-offs achieved.
- **Eliminated Failure Modes**: Concrete recurring defects, safety hazards, or
  manual bottlenecks permanently closed.
- **Principled Engineering Subtraction**: Deliberately simplifying or retiring
  an over-engineered design once constraints or premises changed (explain what
  premise shifted and what maintenance/complexity was removed).

---

## 5. Handling Sensitive Career Signals

- **Short Tenures / Multiple Moves**: Keep exact dates honest. Surface
  technical progression or continuity across roles; leave restructuring/layoff
  context for verbal interviews unless a concise note prevents misreading.
- **Domain Pivot**: Group and order bullets around transferable engineering
  fundamentals relevant to the target role; trim legacy unrelated chores.
- **AI-Assisted Engineering**: State scope honestly—highlight deterministic
  verification, governance gates, or POC acceleration rather than presenting an
  AI-generated prototype as multi-year deep mastery.
- **NDA & Trade-Secret Hygiene**: Replace confidential customer names, secret
  formulations, and proprietary pricing with candidate-approved abstractions
  (e.g., "某 800V 平台电驱", "某型号高镍正极体系"); never invent fictional
  numbers as "sanitization".
