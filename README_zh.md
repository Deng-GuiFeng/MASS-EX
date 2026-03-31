# MASS-EX：面向可解释睡眠分期的专家标注数据集

[English](README.md)

> **关联论文：**  
> Guifeng Deng, Pan Wang, Jiquan Wang, Shuying Rao, Junyi Xie, Wanjun Guo, Tao Li, Haiteng Jiang. "SleepVLM: Explainable and Rule-Grounded Sleep Staging via a Vision-Language Model." *arXiv preprint*, 2026. [arXiv:2603.26738](https://arxiv.org/abs/2603.26738)

---

## 作者

| 姓名 | 单位 | ORCID |
|------|------|-------|
| 邓贵锋 | 浙江大学 | [0009-0001-1940-7797](https://orcid.org/0009-0001-1940-7797) |
| 王盼 | 温州医科大学 | [0009-0001-6664-6934](https://orcid.org/0009-0001-6664-6934) |
| 郭万军 | 浙江大学 | [0000-0002-0517-3352](https://orcid.org/0000-0002-0517-3352) |
| 李涛 ✉ | 浙江大学 | [0000-0003-3831-901X](https://orcid.org/0000-0003-3831-901X) |
| 江海腾 ✉ | 浙江大学 | [0000-0003-0739-8413](https://orcid.org/0000-0003-0739-8413) |

**通讯联系：** 李涛 (litaozjusc@zju.edu.cn)、江海腾 (h.jiang@zju.edu.cn)

---

## 概述

MASS-EX（**M**ontreal **A**rchive of **S**leep **S**tudies — **EX**pert annotations）是基于蒙特利尔睡眠研究档案（MASS）SS3 子集构建的专家标注数据集。该数据集为每个 30 秒多导睡眠图（PSG提供睡眠阶段标签、适用的 AASM 规则标识符，以及（对精细标注子集）完整的专家撰写推理文本（rationale），描述判读决策背后的临床推理过程。MASS-EX 旨在支持可解释自动睡眠分期研究，其详细描述见关联论文 SleepVLM。

| 统计项 | 数值 |
|--------|------|
| 受试者 | 62 人 |
| 总帧数 | 59,317 |
| 已标注帧（含规则标识符） | 59,193 |
| 精细标注（含推理文本） | 5 人 · 5,006 帧 |
| 粗略标注（仅规则标识符） | 57 人 · 54,187 帧 |
| 睡眠阶段 | W、N1、N2、N3、R |
| 规则库 | 15 条 AASM 规则 |

> **重要提示：** 本仓库**仅包含标注数据**，不含原始 PSG 信号。请前往 [MASS 数据库](https://borealisdata.ca/dataset.xhtml?persistentId=doi:10.5683/SP3/9MYUCS) 单独申请访问权限。原始 PSG 数据的使用须遵守 MASS 数据使用协议。

## 标注流程

标注通过**专家驱动、机器辅助的流水线**完成，详见关联论文 Methods 部分：

1. **规则库开发。** 一名受过专业训练的睡眠技师与一名拥有十年以上临床经验的资深睡眠医学医师共同开发了 15 条操作化的 AASM 睡眠分期规则，适用于本研究使用的六通道导联（F4-M1、C4-M1、O2-M1、LOC、ROC、Chin EMG）。
2. **范例撰写。** 两位专家为每个睡眠阶段撰写了高质量的范例标注。
3. **机器辅助草稿生成。** 使用本地部署的 Qwen2.5-VL-72B-Instruct 模型，以专家范例作为少样本示范，为所有目标帧生成标注草稿。
4. **专家审核。** 睡眠技师逐条审阅并修正所有机器生成的标注。
5. **专家验证。** 资深医师独立验证并最终确认标注结果。

由于模型输入使用"前一帧–当前帧–后一帧"的三帧窗口，每条记录的首尾帧无法作为中心帧，因此这些边界帧的 `applicable_rules` 和 `reasoning_text` 字段为空。

## 标注格式

### 精细标注

5 位受试者（5,006 个已标注帧）包含完整的专家推理文本。

| 列名 | 说明 |
|------|------|
| `custom_id` | 帧唯一标识符（格式：`{受试者}#{帧序号}_{阶段}`） |
| `Subject` | MASS-SS3 受试者编号 |
| `N` | 帧序号（从 0 开始） |
| `Stage` | 睡眠阶段标签 (W / N1 / N2 / N3 / R) |
| `reasoning_text` | 专家推理文本，包含通道级观察、特征识别、规则引用和分期结论 |
| `applicable_rules` | 适用的 AASM 规则标识符（如 `"W.1, W.2"`） |

### 粗略标注

57 位受试者（54,187 个已标注帧）仅包含规则标识符，无推理文本。

| 列名 | 说明 |
|------|------|
| `custom_id` | 帧唯一标识符 |
| `Subject` | MASS-SS3 受试者编号 |
| `N` | 帧序号（从 0 开始） |
| `Stage` | 睡眠阶段标签 (W / N1 / N2 / N3 / R) |
| `applicable_rules` | 适用的 AASM 规则标识符 |

## 数据样例

<table>
<tr>
<th colspan="2">精细标注样例 (01-03-0001, 帧 11, N2)</th>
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
<th colspan="2">粗略标注样例 (01-03-0006, 帧 40, N3)</th>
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

标注中引用的 15 条判读规则详见 [`sleep_staging_rules.md`](sleep_staging_rules.md)。这些规则由一名受过专业训练的睡眠技师和一名资深睡眠医学医师根据 AASM 指南提炼和整理，适用于本数据集选取的 6 个通道和成人受试者。

## PSG 通道

按照 AASM 建议的成人睡眠分期导联选取六个通道：

| 通道 | 导联 | 功能 |
|------|------|------|
| F4-M1 | 额区 EEG | K 复合波和慢波检测 |
| C4-M1 | 中央区 EEG | 睡眠纺锤波检测 |
| O2-M1 | 枕区 EEG | α 节律检测 |
| LOC | 左眼电 | 眼动检测 |
| ROC | 右眼电 | 共轭眼动检测 |
| Chin EMG | 颏下肌电 | 肌张力评估 |

## 仓库结构

```
MASS-EX/
├── README.md                    # 英文说明
├── README_zh.md                 # 中文说明（本文件）
├── LICENSE                      # CC BY-NC 4.0 许可证
├── CITATION.cff                 # 机器可读引用元数据
├── .zenodo.json                 # Zenodo 元数据（GitHub 集成用）
├── requirements.txt             # Python 依赖
├── sleep_staging_rules.md       # 15 条 AASM 判读规则
├── annotations/
│   ├── fine/                    # 精细标注（5 人，含推理文本）
│   │   ├── 01-03-0001.csv
│   │   └── ...
│   └── coarse/                  # 粗略标注（57 人，仅规则）
│       ├── 01-03-0006.csv
│       └── ...
├── assets/                      # 示例图片
└── scripts/
    ├── preprocess_mass.py       # MASS-SS3 预处理流水线
    └── psg_renderer.py          # PSG 帧渲染模块
```

## 快速开始

### 1. 获取 MASS-SS3 数据

前往 [MASS 数据库](https://borealisdata.ca/dataset.xhtml?persistentId=doi:10.5683/SP3/9MYUCS) 申请访问权限并下载 SS3 子集。

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 组织数据目录

```
MASS-EX/
└── data/
    └── MASS-SS3/
        └── edfs/
            ├── 01-03-0001 PSG.edf
            ├── 01-03-0001 Base.edf
            └── ...
```

### 4. 预处理与渲染波形图像

```bash
python scripts/preprocess_mass.py --input data/MASS-SS3/edfs --output data/MASS-SS3/images
```

### 5. 读取标注

```python
import pandas as pd

# 加载精细标注（含推理文本）
fine = pd.read_csv("annotations/fine/01-03-0001.csv")
print(fine[["custom_id", "Stage", "applicable_rules", "reasoning_text"]].head())

# 加载粗略标注（仅规则）
coarse = pd.read_csv("annotations/coarse/01-03-0006.csv")
print(coarse[["custom_id", "Stage", "applicable_rules"]].head())
```

## 伦理声明

MASS 数据集的采集已获得相应的机构伦理批准，详见 O'Reilly et al. (2014)。MASS-EX 仅包含衍生标注（睡眠阶段标签、规则标识符和推理文本），不含任何个人身份信息或原始生理信号。

## 引用

若您在研究中使用了 MASS-EX，请同时引用关联论文和本数据集：

```bibtex
@article{deng2026sleepvlm,
  author    = {Deng, Guifeng and Wang, Pan and Wang, Jiquan and Rao, Shuying and Xie, Junyi and Guo, Wanjun and Li, Tao and Jiang, Haiteng},
  title     = {{SleepVLM}: Explainable and Rule-Grounded Sleep Staging
               via a Vision-Language Model},
  year      = {2026},
  eprint    = {2603.26738},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CV},
  doi       = {10.48550/arXiv.2603.26738}
}

@dataset{deng2026massex,
  author    = {Deng, Guifeng and Wang, Pan and Li, Tao and Jiang, Haiteng},
  title     = {{MASS-EX}: Expert-Annotated Dataset for Interpretable
               Sleep Staging},
  year      = {2026},
  publisher = {Zenodo},
  version   = {1.0.0},
  doi       = {10.5281/zenodo.19087197}
}
```

同时请引用原始 MASS 数据集：

```bibtex
@article{oreilly2014mass,
  author  = {O'Reilly, Christian and Gosselin, Nadia and Carrier, Julie
             and Nielsen, Tore},
  title   = {Montreal Archive of Sleep Studies: an open-access resource
             for instrument benchmarking and exploratory research},
  journal = {Journal of Sleep Research},
  volume  = {23},
  number  = {6},
  pages   = {628--635},
  year    = {2014},
  doi     = {10.1111/jsr.12169}
}
```

## 许可证

本数据集采用 [CC BY-NC 4.0](LICENSE) 许可证发布。使用底层 PSG 信号须遵守 [MASS 数据使用协议](https://borealisdata.ca/dataset.xhtml?persistentId=doi:10.5683/SP3/9MYUCS)。

## 参考文献

1. Deng G, Wang P, Wang J, Rao S, Xie J, Guo W, Li T, Jiang H. SleepVLM: Explainable and Rule-Grounded Sleep Staging via a Vision-Language Model. *arXiv preprint arXiv:2603.26738.* 2026.
2. O'Reilly C, Gosselin N, Carrier J, Nielsen T. Montreal Archive of Sleep Studies: an open-access resource for instrument benchmarking and exploratory research. *J Sleep Res*. 2014;23(6):628–635.
3. Berry RB, et al. The AASM Manual for the Scoring of Sleep and Associated Events: Rules, Terminology and Technical Specifications. Version 3. American Academy of Sleep Medicine; 2023.
