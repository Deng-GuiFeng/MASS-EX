# MASS-EX: 面向可解释睡眠分期的专家标注数据集

[English](README.md)

**版本:** 1.0.0 &nbsp;|&nbsp; **许可证:** CC BY-NC 4.0 &nbsp;|&nbsp; **联系方式:** 12415024@zju.edu.cn

## 概述

MASS-EX (**M**ontreal **A**rchive of **S**leep **S**tudies - **Ex**planations) 是基于蒙特利尔睡眠研究档案 (MASS) SS3 子集的衍生标注数据集。该数据集为每个 30 秒睡眠时期提供专家标注的睡眠阶段、详细推理过程和规则引用，旨在支持可解释自动睡眠分期研究。

| 统计项 | 数值 |
|--------|------|
| 受试者 | 62 人 |
| 总时期数 | 59,317 |
| 已标注时期 | 59,193 |
| 精细标注（含推理） | 5 人，5,016 个时期（5,006 已标注） |
| 粗略标注（仅规则） | 57 人，54,301 个时期（54,187 已标注） |
| 睡眠阶段 | W, N1, N2, N3, R |
| 判读规则 | 15 条（基于 AASM 指南） |

> **重要提示：** 本仓库仅包含标注数据，不含原始 PSG 信号。请前往 [MASS 数据库](https://borealisdata.ca/dataset.xhtml?persistentId=doi:10.5683/SP3/9MYUCS) 单独申请访问权限。

## 标注格式

### 精细标注
包含对每个时期判读依据的详细推理文本。

| 列名 | 说明 |
|------|------|
| `custom_id` | 时期唯一标识符（格式：`{受试者}#{时期号}_{阶段}`） |
| `Subject` | MASS-SS3 受试者编号 |
| `N` | 时期序号（从 0 开始） |
| `Stage` | 睡眠阶段 (W/N1/N2/N3/R) |
| `reasoning_text` | 专家的判读推理过程 |
| `applicable_rules` | 应用的规则编号（如 "W.1, W.2"） |

> **注意：** 第 0 个和最后一个时期的 `reasoning_text` 和 `applicable_rules` 字段为空。这是因为睡眠技师在判读时需要同时参考相邻三个时期（N-1、N、N+1）的信息，而边界时期缺少前驱或后续时期，无法采用相同的标注方法。

### 粗略标注
仅包含规则引用，不含推理文本。

| 列名 | 说明 |
|------|------|
| `custom_id` | 时期唯一标识符 |
| `Subject` | MASS-SS3 受试者编号 |
| `N` | 时期序号（从 0 开始） |
| `Stage` | 睡眠阶段 (W/N1/N2/N3/R) |
| `applicable_rules` | 应用的规则编号 |

> **注意：** 同样，第 0 个和最后一个时期的 `applicable_rules` 为空，原因同上。

## 数据样例

<table>
<tr>
<th colspan="2">精细标注样例 (01-03-0001, 时期 11, N2)</th>
</tr>
<tr>
<td colspan="2"><img src="assets/sample_fine_01-03-0001_11_N2.png" width="600"></td>
</tr>
<tr>
<td><b>阶段</b></td>
<td>N2</td>
</tr>
<tr>
<td><b>规则</b></td>
<td>N2.1</td>
</tr>
<tr>
<td><b>推理</b></td>
<td><i>In the target epoch N, the EEG channels (F4-M1 yellow, C4-M1 green, O2-M1 red) display low-amplitude mixed-frequency (LAMF) activity with dominant 4–7 Hz theta waves. A K complex is identified in the F4-M1 channel at 12 seconds, characterized by a negative sharp wave immediately followed by a positive component with a total duration of approximately 0.6 seconds, clearly distinguishable from background activity. The O2-M1 channel shows no alpha rhythm (8–13 Hz). The EOG channels (LOC cyan, ROC magenta) exhibit slow eye movements without rapid eye movements. The chin EMG channel (blue) demonstrates low muscle tone with baseline activity at approximately 25% of the channel height. No high-amplitude slow waves (>75 µV peak-to-peak) are observed in any EEG channel...</i></td>
</tr>
</table>

<table>
<tr>
<th colspan="2">粗略标注样例 (01-03-0006, 时期 40, N3)</th>
</tr>
<tr>
<td colspan="2"><img src="assets/sample_coarse_01-03-0006_40_N3.png" width="600"></td>
</tr>
<tr>
<td><b>阶段</b></td>
<td>N3</td>
</tr>
<tr>
<td><b>规则</b></td>
<td>N3.1</td>
</tr>
</table>

标注中引用的 15 条判读规则详见 [sleep_staging_rules.md](sleep_staging_rules.md)。这些规则由 2 名受过专业培训的睡眠技师根据 AASM 指南提炼和整理，适用于本数据集选取的 6 个通道和成人受试者。

## 仓库结构

```
mass-ex/
├── README.md
├── README_zh.md
├── LICENSE                      # CC BY-NC 4.0 许可证
├── CITATION.cff
├── requirements.txt
├── sleep_staging_rules.md       # 15 条判读规则
├── annotations/
│   ├── fine/                    # 精细标注（5 人）
│   │   ├── 01-03-0001.csv
│   │   └── ...
│   └── coarse/                  # 粗略标注（57 人）
│       ├── 01-03-0006.csv
│       └── ...
├── assets/                      # 示例图片
└── scripts/
    ├── preprocess_mass.py       # 数据预处理与图像渲染脚本
    └── psg_renderer.py          # PSG 时期渲染模块
```

## 快速开始

### 1. 获取 MASS-SS3 数据
前往 [MASS 数据库](https://borealisdata.ca/dataset.xhtml?persistentId=doi:10.5683/SP3/9MYUCS) 申请访问权限，下载 SS3 子集。

### 2. 安装依赖
```bash
pip install -r requirements.txt
```

### 3. 组织数据目录
```
mass-ex/
└── data/
    └── MASS-SS3/
        └── edfs/
            ├── 01-03-0001 PSG.edf
            ├── 01-03-0001 Base.edf
            └── ...
```

### 4. 预处理与渲染
```bash
python scripts/preprocess_mass.py --input data/MASS-SS3/edfs --output data/MASS-SS3/images
```

### 5. 读取标注
```python
import pandas as pd

# 加载精细标注
fine = pd.read_csv("annotations/fine/01-03-0001.csv")
print(fine[["custom_id", "Stage", "applicable_rules"]].head())

# 加载粗略标注
coarse = pd.read_csv("annotations/coarse/01-03-0006.csv")
print(coarse.head())
```

## PSG 通道

按照 AASM 建议选取了六个通道：F4-M1、C4-M1、O2-M1、E1-M2、E2-M2、Chin EMG。

## 引用

若您在研究中使用了 MASS-EX，请引用：

```bibtex
@dataset{mass_ex_2026,
  author    = {Deng, Guifeng and Wang, Pan and Jiang, Haiteng},
  title     = {{MASS-EX}: Expert Annotations with Reasoning for Interpretable Sleep Staging},
  year      = {2026},
  publisher = {Zenodo},
  version   = {1.0.0}
}
```

同时请引用原始 MASS 数据集：

```bibtex
@article{oreilly2014mass,
  author  = {O'Reilly, Christian and Gosselin, Nadia and Carrier, Julie and Nielsen, Tore},
  title   = {Montreal Archive of Sleep Studies: an open-access resource for instrument benchmarking and exploratory research},
  journal = {Journal of Sleep Research},
  volume  = {23},
  number  = {6},
  pages   = {628--635},
  year    = {2014},
  doi     = {10.1111/jsr.12169}
}
```

## 许可证

本数据集采用 [CC BY-NC 4.0](LICENSE) 许可证发布。使用底层 PSG 信号时，需遵守 [MASS 数据集许可协议](https://borealisdata.ca/dataset.xhtml?persistentId=doi:10.5683/SP3/9MYUCS)。

## 参考文献

1. O'Reilly C, et al. Montreal Archive of Sleep Studies: an open-access resource for instrument benchmarking and exploratory research. *J Sleep Res*. 2014;23(6):628-635.
2. Berry RB, et al. The AASM Manual for the Scoring of Sleep and Associated Events: Rules, Terminology and Technical Specifications. Version 3.0. American Academy of Sleep Medicine, 2023.
