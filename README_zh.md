# MASS-EX：面向可解释睡眠分期的专家标注数据集

[English](README.md)

> **关联论文：**  
> Guifeng Deng, Pan Wang, Mengfan Niu, Jiquan Wang, Shuying Rao, Junyi Xie, Xi'ang Chen, Sha Zhao, Gang Pan, Wanjun Guo, Jianjun Li, Tao Li, Haiteng Jiang. "SleepVLM: A Rule-Grounded Vision-Language Model for Auditable Sleep Staging." *arXiv preprint*, 2026. [arXiv:2603.26738](https://arxiv.org/abs/2603.26738)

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

MASS-EX（**M**ontreal **A**rchive of **S**leep **S**tudies — **EX**pert annotations）是基于蒙特利尔睡眠研究档案（MASS）SS3 子集构建的专家标注数据集。该数据集为每个 30 秒多导睡眠图（PSG）帧提供睡眠阶段标签、适用的规则标识符，以及（对精细标注子集）专家标注的判读依据（rationale），描述判读决策所依据的波形证据。MASS-EX 旨在支持可解释自动睡眠分期研究，其详细描述见关联论文 SleepVLM。

| 统计项 | 数值 |
|--------|------|
| 受试者 | 62 例 |
| 总帧数 | 59,317 |
| 已标注帧（含规则标识符） | 59,193 |
| 精细标注（含判读依据） | 5 例 · 5,006 帧 |
| 粗略标注（仅规则标识符） | 57 例 · 54,187 帧 |
| 睡眠阶段 | W、N1、N2、N3、R |
| 规则集 | 15 条规则，改编自 AASM 手册（第 3 版） |

> **重要提示：** 本仓库**仅包含标注数据**，不含原始 PSG 信号。请前往 [MASS 数据库](https://borealisdata.ca/dataset.xhtml?persistentId=doi:10.5683/SP3/9MYUCS) 单独申请访问权限。原始 PSG 数据的使用须遵守 MASS 数据使用协议。

## 标注流程

全部标注由一名受过专业训练的睡眠技师和一名拥有十年以上临床经验的资深睡眠医学医师完成：

1. **规则集。** 两位专家依据 AASM 手册第 3 版共同整理出 15 条成人睡眠分期规则，只保留适用于六通道导联（F4-M1、C4-M1、O2-M1、LOC、ROC、颏肌电）的判据。
2. **范例。** 两位专家选出 16 帧、合起来覆盖全部 15 条规则，为每一帧撰写范例标注：逐通道描述波形，指出支持判读的特征，引用适用的规则，给出分期。
3. **判读依据草稿（精细标注子集）。** 以这些范例作为少样本示范，由本地部署的 Qwen2.5-VL-72B-Instruct 模型生成判读依据的初稿。
4. **技师修订。** 技师对照波形图像逐条核对初稿中的波形描述与规则引用，修订了 4,639 条初稿（92.7%），并标注适用的规则标识符。粗略标注子集的规则标识符由技师直接标注。
5. **医师审核。** 医师审核了两个子集的全部标注，并在需要处作出修正。

每一帧都结合其前后各一帧进行标注，以覆盖涉及相邻帧的规则。每份记录的首帧和末帧缺少一侧的相邻帧，因此不作标注（其 `applicable_rules` 与 `reasoning_text` 字段为空）。

## 标注格式

### 精细标注

5 位受试者（5,006 个已标注帧）包含专家标注的判读依据。

| 列名 | 说明 |
|------|------|
| `custom_id` | 帧唯一标识符（格式：`{受试者}#{帧序号}_{阶段}`） |
| `Subject` | MASS-SS3 受试者编号 |
| `N` | 该帧在记录全部已判读的 30 秒帧中按时间先后的序号，从 0 开始（即 `scripts/preprocess_mass.py` 生成的编号） |
| `Stage` | 睡眠阶段标签 (W / N1 / N2 / N3 / R) |
| `reasoning_text` | 专家标注的判读依据，包含通道级观察、特征识别、规则引用和分期结论 |
| `applicable_rules` | 适用规则的标识符（如 `"W.1, W.2"`） |

### 粗略标注

57 位受试者（54,187 个已标注帧）仅包含规则标识符，不含判读依据文本。

| 列名 | 说明 |
|------|------|
| `custom_id` | 帧唯一标识符 |
| `Subject` | MASS-SS3 受试者编号 |
| `N` | 该帧在记录全部已判读的 30 秒帧中按时间先后的序号，从 0 开始（即 `scripts/preprocess_mass.py` 生成的编号） |
| `Stage` | 睡眠阶段标签 (W / N1 / N2 / N3 / R) |
| `applicable_rules` | 适用规则的标识符 |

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
<td><b>判读依据</b></td>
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

标注中引用的 15 条规则详见 [`sleep_staging_rules.md`](sleep_staging_rules.md)。这些规则由一名受过专业训练的睡眠技师和一名资深睡眠医学医师依据 AASM 手册第 3 版整理，只保留适用于所选 6 个通道的成人判据。

## PSG 通道

按照 AASM 建议的成人睡眠分期导联选取六个通道：

| 通道 | 信号 | 用于判读 |
|------|------|----------|
| F4-M1 | 额区 EEG | K 复合波、慢波 |
| C4-M1 | 中央区 EEG | 睡眠纺锤波、顶尖波 |
| O2-M1 | 枕区 EEG | α 节律 |
| LOC、ROC | 左、右眼电 | 眨眼、快速眼动、慢速眼动 |
| Chin EMG | 颏下肌电 | 肌张力 |

## 仓库结构

```
MASS-EX/
├── README.md                    # 英文说明
├── README_zh.md                 # 中文说明（本文件）
├── LICENSE                      # CC BY-NC 4.0 许可证
├── CITATION.cff                 # 机器可读引用元数据
├── .zenodo.json                 # Zenodo 元数据（GitHub 集成用）
├── requirements.txt             # Python 依赖
├── sleep_staging_rules.md       # 规则集（15 条规则）
├── annotations/
│   ├── fine/                    # 精细标注（5 例，含判读依据）
│   │   ├── 01-03-0001.csv
│   │   └── ...
│   └── coarse/                  # 粗略标注（57 例，仅规则）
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

# 加载精细标注（含判读依据）
fine = pd.read_csv("annotations/fine/01-03-0001.csv")
print(fine[["custom_id", "Stage", "applicable_rules", "reasoning_text"]].head())

# 加载粗略标注（仅规则）
coarse = pd.read_csv("annotations/coarse/01-03-0006.csv")
print(coarse[["custom_id", "Stage", "applicable_rules"]].head())
```

## 伦理声明

MASS 数据集的采集已获得相应的机构伦理批准，详见 O'Reilly et al. (2014)。MASS-EX 仅包含衍生标注（睡眠阶段标签、规则标识符和判读依据文本），不含任何个人身份信息或原始生理信号。

## 引用

若您在研究中使用了 MASS-EX，请同时引用关联论文和本数据集：

```bibtex
@article{deng2026sleepvlm,
  title   = {{SleepVLM}: A Rule-Grounded Vision-Language Model for Auditable Sleep Staging},
  author  = {Deng, Guifeng and Wang, Pan and Niu, Mengfan and Wang, Jiquan and Rao, Shuying and Xie, Junyi and
             Chen, Xi'ang and Zhao, Sha and Pan, Gang and Guo, Wanjun and Li, Jianjun and Li, Tao and Jiang, Haiteng},
  journal = {arXiv preprint arXiv:2603.26738},
  year    = {2026}
}

@dataset{deng2026massex,
  author    = {Deng, Guifeng and Wang, Pan and Guo, Wanjun and Li, Tao and Jiang, Haiteng},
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

1. Deng G, Wang P, Niu M, Wang J, Rao S, Xie J, Chen X, Zhao S, Pan G, Guo W, Li J, Li T, Jiang H. SleepVLM: A Rule-Grounded Vision-Language Model for Auditable Sleep Staging. *arXiv preprint arXiv:2603.26738.* 2026.
2. O'Reilly C, Gosselin N, Carrier J, Nielsen T. Montreal Archive of Sleep Studies: an open-access resource for instrument benchmarking and exploratory research. *J Sleep Res*. 2014;23(6):628–635.
3. Berry RB, et al. The AASM Manual for the Scoring of Sleep and Associated Events: Rules, Terminology and Technical Specifications. Version 3. American Academy of Sleep Medicine; 2023.
