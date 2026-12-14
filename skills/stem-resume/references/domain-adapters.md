# STEM Domain Adapters & Section Ordering

Load the matching discipline section during **Stage 1 (before interviewing)**
so questions, metrics, lifecycle terms, and skill axes fit the candidate's
actual engineering field. If the candidate's field is not listed here, trigger
the **Unknown / Niche Discipline Calibration** in `SKILL.md` instead of forcing
an ill-fitting template.

---

## 1. Discipline Reference Matrix

### A. Software / Systems / Infrastructure / AI / Data Engineering
- **Core Constraints & Proof Points**: Throughput (QPS / pkt/s with packet
  definition), latency (P95/P99 and measurement boundary), CPU/memory footprint
  (RSS vs heap, core binding), compute/storage cost, availability/SLA,
  recovery time objective (**RTO**), recovery point objective (**RPO**), CI
  gate runtime, model routing latency & accuracy/cost trade-offs.
- **Lifecycle Stages**:
  `设计/原型 (POC)` → `内部试用 / 灰度发布` → `生产上线 / 长期运维`
  (State ownership separately from lifecycle stage, e.g., solo ownership vs
  team rollout.)
- **Recommended Skill Axes**:
  `编程语言` / `Languages` · `后端与系统架构` / `Systems & Infra` ·
  `AI 与数据工程` / `AI & Data` · `工程与可观测工具链` / `Tooling & DevOps`
- **Sub-project Tag Examples**: `Go · gRPC · PostgreSQL · OpenAI Agents SDK` / `C++ · Linux · eBPF`
- **High-Risk Traps**: Citing raw LOC; calling a prompt/API wrapper "自研大模型";
  listing 2-day POC languages as core proficiency; conflating client-side send
  latency with end-to-end P99; omitting failure/idempotency semantics.

### B. Electrical (EE) / IC (ASIC & FPGA) / Embedded & Firmware / Hardware
Do **not** collapse these into one linear lifecycle. Pick the sub-track(s) that
match the candidate's real engineering object:

- **Lifecycle Sub-Tracks** (allow iteration & overlap):
  - *Digital ASIC*: `微架构/RTL` → `功能验证` → `综合/后端 (P&R)` → `Sign-off` → `Tape-out` → `回片验证 (Silicon Bring-up)`
  - *Analog / Mixed-Signal IC*: `电路设计` → `PVT / Monte Carlo 仿真` → `版图与后仿` → `Tape-out` → `硅后测试`
  - *FPGA*: `RTL` → `功能仿真` → `综合与布局布线` → `静态时序分析 (Setup/Hold)` → `板级验证`
  - *PCB / Board-Level EE*: `原理图` → `PCB Layout / SI-PI` → `打样装配` → `Bring-up` → `性能与可靠性测试`
  - *Embedded / Firmware*: `单元/仿真验证` → `板级联调` → `HIL / 系统测试` → `现场验证与发布`
  - *Hardware Product Milestones*: `EVT` → `DVT` → `PVT` → `MP` (use only the company's real gates)
- **Disambiguation Rule**: Always clarify **`PVT`** context—in IC design it
  means *Process / Voltage / Temperature* corners, whereas in hardware product
  manufacturing it means *Production Verification Test*.
- **Evidence Constraints**:
  - **PPA**: specify process node, implementation stage (post-synth vs post-layout
    vs silicon), and corner/workload.
  - **Timing (`WNS`/`TNS`)**: state target clock constraint, analysis stage,
    and setup vs hold closure; one positive number alone does not prove full
    sign-off.
  - **Firmware Real-Time**: distinguish mean latency, worst-case/max latency,
    jitter statistic (max / p99 / peak-to-peak), and deadline miss count.
  - **EMC / Immunity**: cite exact standard part, test level, and performance
    criterion (e.g., `GB/T 17626.2` ESD, `GB/T 17626.4` EFT/B, `CISPR 32`
    radiated emission)—never write a vague "通过 GB/T 17626 EMC 3 级".
- **Recommended Skill Axes**:
  `硬件与 EDA` / `Hardware & EDA` · `嵌入式与 RTL` / `Embedded & RTL` ·
  `总线与接口` / `Interfaces` · `仪器与测试验证` / `Lab & Validation`

### C. Robotics / Automation / Control / Mechatronics
- **Core Constraints & Proof Points**: Control loop frequency, settling time,
  overshoot, steady-state error, **positioning accuracy vs repeatability**
  (separate per ISO 9283, with payload/speed/workspace condition), payload-to-
  weight ratio, cycle time (节拍), localization/SLAM drift, perception FPS &
  end-to-end latency (with input resolution/point count and edge hardware like
  `Jetson Orin` / `RK3588`), continuous burn-in hours vs statistical **MTBF**
  (a single zero-failure bench run is an observation, not an MTBF point
  estimate).
- **Lifecycle Stages**:
  `建模与仿真 (MATLAB/MuJoCo/Isaac)` → `台架/HIL 闭环测试` → `样机实机联调` → `产线/现场试运行` → `批量交付`
- **Recommended Skill Axes**:
  `控制与规划` / `Control & Planning` · `机器人软件栈` / `Robotics Stack` ·
  `硬件与传感` / `Hardware & Sensors` · `仿真与台架验证` / `Simulation & HIL`
- **High-Risk Traps**: Mixing human effort (`人日`) with machine execution time
  (`小时`); claiming simulation accuracy on real hardware; reporting FPY that
  is mathematically impossible for the batch size.

### D. Mechanical / Aerospace / Automotive / Thermal / Manufacturing
Separate evidence cleanly into three layers so stages never blur:
1. **Design Targets & Constraints**: Target load (`35 g` shock), sealing
   (`IP67`), stiffness/modal targets, safety factor, envelope, cost ceiling.
2. **Simulation & Experimental Correlation**: FEA/CFD boundary conditions,
   mesh/solver assumptions, sensor points, and correlation error (state max vs
   mean error and operating condition).
3. **Manufacturing, Qualification & Cost Status**: Distinguish prototype/hand
   sample, tooling trials (`T0`/`T1`), ramp-up, and mass production; separate
   **DFM/DFA activities** from tooling milestones; distinguish internal cost
   estimate, supplier tooling quote, and actual mass-production BOM savings.
- **Additional Proof Points**: Mass reduction, GD&T datum scheme & tolerance
  stack-up analysis (RSS / worst-case, not just `±mm`), thermal rise (`ΔT`
  under stated ambient/load/cooling), pressure drop, cycle time, FPY (with
  batch denominator).
- **Recommended Skill Axes**:
  `CAD 与结构设计` / `CAD & Mechanical` · `CAE 仿真与热流体` / `Simulation (CAE)` ·
  `工艺与可制造性 (DFM)` / `Process & DFM` · `试验验证与规范` / `Testing & Standards`

### E. Materials / Chemical / Energy (Battery & PV) / Biomedical Engineering
- **Core Constraints & Proof Points**:
  - *Materials / Battery*: Formulation & process window, electrochemical/
    mechanical specs (with C-rate, temperature, cell format—coin vs pouch vs
    prismatic—and cycle count), characterization tools (`SEM/TEM`, `XRD`,
    `DSC/TGA`, `EIS`, `HPLC/GC-MS`) as **verification evidence** (never as
    causes).
  - *Chemical Process*: **Conversion vs yield** (转化率 vs 收率), selectivity,
    purity + assay method, continuous vs batch regime, mass/heat balance,
    specific energy consumption, safety/HAZOP constraints.
  - *Statistics & Consistency*: Separate **batch-to-batch consistency** (batch
    count `n`, mean, SD, CV, or range) from **process capability (`Cpk`)**,
    which measures centering and spread relative to explicit specification
    limits under statistical control.
  - *Scale-Up Basis*: Never equate a raw mass/volume number (`50 kg`, `100 L`)
    with "pilot scale" automatically—clarify whether it is single-batch feed,
    finished output, or cumulative quantity, and whether target pilot equipment
    and multi-batch repeatability were verified.
- **Compliance Concept Distinction** (never lump all under "passed certification"):
  - `AEC-Q100`: IC reliability qualification
  - `IATF 16949` / `ISO 13485` / `GMP`: quality management / manufacturing systems
  - `IP67` / `IP68`: enclosure ingress protection rating (specify design target vs accredited test report)
  - `CE`: conformity assessment & declaration (specify directive/standard)
  - `FDA` / `NMPA`: regulatory agencies (specify concrete submission/clearance/registration stage)
  - `Tape-out sign-off`: semiconductor design release milestone
- **Recommended Skill Axes**:
  `工艺与放大工程` / `Process & Scale-Up` · `分析与表征` / `Characterization` ·
  `建模与实验设计 (DOE)` / `Modeling & DOE` · `质量体系与合规` / `Quality & Compliance`

### F. Civil / Structural / Environmental / Industrial Engineering (IE)
- **Civil / Structural**: Design codes & seismic/wind/load classes, structural
  calculation & drawing approval (`方案/计算书 → 施工图审查 → 现场验收`),
  concrete/steel optimization, BIM clash resolution. *Trap*: presenting code
  check pass as site construction completion.
- **Environmental**: Influent/effluent pollutant load, removal efficiency under
  operating flow/temperature, emission compliance standard, reagent/energy cost
  per ton treated. *Trap*: claiming lab jar-test removal rate as full-scale
  plant performance.
- **Industrial Engineering (IE)**: Line balance rate, bottleneck takt/cycle
  time, OEE, WIP & lead-time delta, labor/floor-space savings, pilot cell vs
  plant-wide rollout. *Trap*: conflating theoretical simulation (`FlexSim`/
  `Arena`) throughput with actual sustained shop-floor OEE.

### G. Research / Academic / Experimental Engineering (STEM R&D)
- **Scope**: Distinguish **industry R&D resume** (focused, tailored, typically
  1–2 pages) from **full academic CV** (comprehensive publications, grants,
  teaching—no artificial 1–2 page cap).
- **Core Evidence**: Research problem & hypothesis, personal technical
  contribution, experimental controls, sample size & replicates, uncertainty/
  error bars, boundary between method novelty and engineering validation, and
  known limitations or negative results where relevant.
- **Authorship & Publication Status** (state explicitly, never inflate):
  - Authorship: `第一作者` / `共同第一作者（排名与实际分工）` / `通讯作者` / `第二作者`
  - Status: `Published`（已发表）/ `Accepted`（已接收）/ `Preprint`（预印本）/ `Under Review`（在投）/ `In Preparation`（撰写中）
- **High-Risk Traps**: Presenting in-review/preprint papers as published;
  upgrading simulation or synthetic benchmarks into physical experimental
  validation; double-counting the exact same result across Project, Paper, and
  Patent sections without clarifying relationship.

---

## 2. Section Ordering & Page Budget by Career Stage

Keep sections focused (typically 3–5 sections). Never include "自我评价".

| Candidate Profile | Recommended Section Order | Typical Page Strategy |
| :--- | :--- | :--- |
| **Experienced Engineer** | `工作经历` → `专业技能 / 技术栈` → `教育背景` (optional `专利与成果`) | 1 page (concise 0–6 yr) or 2 pages (broad senior scope / rich patents) |
| **New Grad (BS / MS / PhD) or R&D** | `教育背景` → `科研 / 实习经历` → `核心工程项目` → `论文 / 专利 / 竞赛` → `专业技能` | 1–2 pages for industry roles; unlimited for full academic CV |
| **Domain Switcher / Pivot** | `相关工程经历` → `其他经历` (compressed) → `核心技术栈` → `教育背景` | 1 page preferred to focus reader attention on transferable proof |

- **GPA Rule**: Include GPA only when informative within the candidate's
  grading scale and target role expectations (avoid rigid universal cutoffs);
  omit generic undergraduate coursework lists unless directly filling an early
  new-grad evidence gap.
