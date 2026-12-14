<!--
  Structural & Tone Benchmark (Completely Fictional / Anonymized STEM Example).
  Key properties demonstrated:
  1. Relevance weighting: Recent flagship role expanded into sub-project blocks;
     earlier role compressed to high-signal transferable bullets.
  2. Stage honesty: Explicitly separates bench burn-in, pre-research POC,
     EVT→PVT trial run, and delivered production units.
  3. Falsifiable metrics under conditions: Batch denominator matches FPY
     exactly (195 / 200 = 97.5%); human effort separated from machine runtime.
  4. 100% Skill & Tag parity: Every tool/method in tags and Skills has direct
     usage evidence in the Experience bullets.
-->

# 陈明远

138-0000-0000 · mingyuan.chen@example.com

---

## 工作经历

### 星辰智能装备 · 高级嵌入式与机电控制工程师 — 工业运动控制 | 2024.03 – 2026.11

#### 六轴协作机器人主控平台升级与实时总线优化 | `C/C++ · EtherCAT · Linux RT · HIL`
- 独立负责新一代六轴控制器底层通信与实时调度架构（C/C++），基于 Linux RT / Xenomai 构建 1kHz 闭环周期任务并隔离非实时日志线程；满载六轴插补工况下最大周期抖动（Max Jitter）由 180μs 压降至 < 25μs，台架连续 72h 烤机观测零丢帧。
- 定位 EtherCAT 菊花链偶发掉站故障：使用示波器排查眼图确认共模干扰来源，并读取从站 PHY/DC 寄存器独立定位分布式时钟漂移；协同硬件团队完成 8 层主控板原理图与端接匹配改版并优化从站同步补偿，整板通过 GB/T 17626.4 电快速瞬变脉冲群抗扰度 3 级（判据 A）测试，支撑 EVT→PVT 首批 200 台试产（一次通过 195 台，直通率 97.5%）。
- 针对关节高速启停共振，对比多级陷波滤波与前馈动力学补偿后放弃过拟合标定表，改用在线惯量辨识与输入整形方案；在额定 5kg 负载与标准测试速度下，末端定位整定时间由 140ms 缩短至 65ms，重复定位精度保持 ±0.02mm。
- 主导搭建基于硬件在环（HIL）的控制器回归测试台架，固化急停安全回路、断电保持与极限负载自动化用例，将原需 3 人日人工执行的台架回归改为自动执行，单轮无人值守运行约 4 小时。

#### 产线标定工具与下一代边缘算力预研 | `Python · 频响辨识 · RK3588 POC`
- 设计产线免拆机手眼标定与伺服频响扫频工具（Python），自动采集波特图并输出共振频点与 PID 初始整定区间，覆盖 2 条装配产线日常出厂校验。
- 为评估下一代多传感器融合算力上限，完成基于 RK3588 NPU 的轻量点云滤波与避障 POC（单帧 20,000 点输入下实测 20FPS、采集至输出端到端延时 48ms），输出硬件选型与热功耗边界评估报告（仅作预研评估，未切入量产）。

### 华工精密自动化 · 嵌入式软件工程师 | 2022.07 – 2024.02

- 负责锂电卷绕机张力控制器固件开发（STM32H7 + FreeRTOS），实现双闭环 PID 纠偏与张力前馈补偿；在 120m/min 线速下将极片张力波动控制在 ±1.5N 以内，批量交付 30+ 套产线设备。
- 重构基于 CANopen 的多轴 IO 扩展协议栈与 Bootloader 差分升级流程，解决现场固件刷写中断变砖风险，将单机升级耗时由 12min 降至 2min。
- 编写 Python 自动化烧录与产测工装脚本，替代产线人工逐项校验 ADC 零漂与光耦隔离状态。

---

## 专利与成果

- **[发明专利]** 一种基于在线惯量辨识的工业机器人末端抑振控制方法（第一发明人，实审中） | 2026
- **[实用新型]** 面向实时工业以太网的抗干扰主控板接口防护结构（第二发明人，已授权） | 2025

---

## 专业技能

- **底层与控制**：C/C++、Linux RT / Xenomai、FreeRTOS、STM32、EtherCAT / CANopen
- **机电与算法**：多轴运动控制、双闭环 PID 与前馈补偿、输入整形、在线惯量与频响辨识、HIL 台架回归
- **硬件与验证**：8 层主控板原理图协同评审、示波器眼图排查、GB/T 17626.4 抗扰度整改、EVT→PVT 试产导入
- **工程工具**：Python（标定与产测工具开发）、Bootloader 差分升级

---

## 教育背景

**哈尔滨工业大学** · 自动化 本科 | 2018.09 – 2022.07  
英语 CET-6 · 全国大学生智能汽车竞赛全国二等奖
