这是我在 dev 分支进行的测试修改
# MASS-EX: Expert Annotations with Reasoning for Interpretable Sleep Staging

[中文版](README_zh.md)

**Version:** 1.0.0 &nbsp;|&nbsp; **License:** CC BY-NC 4.0 &nbsp;|&nbsp; **Contact:** 12415024@zju.edu.cn

## Overview

MASS-EX (**M**ontreal **A**rchive of **S**leep **S**tudies - **Ex**planations) is a derivative annotation dataset based on the Montreal Archive of Sleep Studies (MASS) SS3 subset. It provides expert-derived sleep stage annotations with explicit reasoning and rule references for each 30-second epoch, designed to support research in interpretable automated sleep staging.

| Statistic | Value |
|-----------|-------|
| Subjects | 62 |
| Total Epochs | 59,317 |
| Annotated Epochs | 59,193 |
| Fine Annotations (with reasoning) | 5 subjects, 5,016 epochs (5,006 annotated) |
| Coarse Annotations (rules only) | 57 subjects, 54,301 epochs (54,187 annotated) |
| Sleep Stages | W, N1, N2, N3, R |
| Scoring Rules | 15 AASM-based rules |

> **Important:** This dataset contains only annotations. The underlying PSG signals must be obtained separately from the [MASS repository](https://borealisdata.ca/dataset.xhtml?persistentId=doi:10.5683/SP3/9MYUCS).

## Annotation Format

### Fine Annotations
Include detailed reasoning text explaining the scoring decision for each epoch.

| Column | Description |
|--------|-------------|
| `custom_id` | Unique epoch identifier (`{subject}#{epoch}_{stage}`) |
| `Subject` | Subject ID from MASS-SS3 |
| `N` | Epoch number (0-indexed) |
| `Stage` | Sleep stage (W/N1/N2/N3/R) |
| `reasoning_text` | Expert reasoning for the scoring decision |
| `applicable_rules` | Rule IDs applied (e.g., "W.1, W.2") |

> **Note:** The first (N=0) and last epochs have empty `reasoning_text` and `applicable_rules` fields. This is because sleep technologists determine each epoch's stage by examining at least three consecutive epochs (N-1, N, and N+1) together, making boundary epochs impossible to annotate with the same methodology.

### Coarse Annotations
Contain rule references without detailed reasoning.

| Column | Description |
|--------|-------------|
| `custom_id` | Unique epoch identifier |
| `Subject` | Subject ID from MASS-SS3 |
| `N` | Epoch number (0-indexed) |
| `Stage` | Sleep stage (W/N1/N2/N3/R) |
| `applicable_rules` | Rule IDs applied |

> **Note:** The first (N=0) and last epochs have empty `applicable_rules` fields, as sleep staging requires examining three consecutive epochs (N-1, N, N+1), which is not possible at recording boundaries.

## Data Samples

<table>
<tr>
<th colspan="2">Fine Annotation Sample (01-03-0001, Epoch 11, N2)</th>
</tr>
<tr>
<td colspan="2"><img src="assets/sample_fine_01-03-0001_11_N2.png" width="600"></td>
</tr>
<tr>
<td><b>Stage</b></td>
<td>N2</td>
</tr>
<tr>
<td><b>Rules</b></td>
<td>N2.1</td>
</tr>
<tr>
<td><b>Reasoning</b></td>
<td><i>In the target epoch N, the EEG channels (F4-M1 yellow, C4-M1 green, O2-M1 red) display low-amplitude mixed-frequency (LAMF) activity with dominant 4–7 Hz theta waves. A K complex is identified in the F4-M1 channel at 12 seconds, characterized by a negative sharp wave immediately followed by a positive component with a total duration of approximately 0.6 seconds, clearly distinguishable from background activity. The O2-M1 channel shows no alpha rhythm (8–13 Hz). The EOG channels (LOC cyan, ROC magenta) exhibit slow eye movements without rapid eye movements. The chin EMG channel (blue) demonstrates low muscle tone with baseline activity at approximately 25% of the channel height. No high-amplitude slow waves (>75 µV peak-to-peak) are observed in any EEG channel...</i></td>
</tr>
</table>

<table>
<tr>
<th colspan="2">Coarse Annotation Sample (01-03-0006, Epoch 40, N3)</th>
</tr>
<tr>
<td colspan="2"><img src="assets/sample_coarse_01-03-0006_40_N3.png" width="600"></td>
</tr>
<tr>
<td><b>Stage</b></td>
<td>N3</td>
</tr>
<tr>
<td><b>Rules</b></td>
<td>N3.1</td>
</tr>
</table>

The 15 scoring rules referenced in annotations are documented in [sleep_staging_rules.md](sleep_staging_rules.md). These rules were extracted and summarized by two professionally trained sleep technologists based on the AASM guidelines, applicable to the six selected channels and adult populations.

## Repository Structure

```
mass-ex/
├── README.md
├── README_zh.md
├── LICENSE                      # CC BY-NC 4.0
├── CITATION.cff
├── requirements.txt
├── sleep_staging_rules.md       # 15 AASM-based scoring rules
├── annotations/
│   ├── fine/                    # 5 subjects with reasoning
│   │   ├── 01-03-0001.csv
│   │   └── ...
│   └── coarse/                  # 57 subjects without reasoning
│       ├── 01-03-0006.csv
│       └── ...
├── assets/                      # Sample images for README
└── scripts/
    ├── preprocess_mass.py       # MASS-SS3 preprocessing and rendering pipeline
    └── psg_renderer.py          # PSG epoch rendering module
```

## Getting Started

### 1. Obtain MASS-SS3 Data
Apply for access at the [MASS repository](https://borealisdata.ca/dataset.xhtml?persistentId=doi:10.5683/SP3/9MYUCS) and download the SS3 subset.

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Organize Data
```
mass-ex/
└── data/
    └── MASS-SS3/
        └── edfs/
            ├── 01-03-0001 PSG.edf
            ├── 01-03-0001 Base.edf
            └── ...
```

### 4. Process and Render
```bash
python scripts/preprocess_mass.py --input data/MASS-SS3/edfs --output data/MASS-SS3/images
```

### 5. Load Annotations
```python
import pandas as pd

# Load fine annotation
fine = pd.read_csv("annotations/fine/01-03-0001.csv")
print(fine[["custom_id", "Stage", "applicable_rules"]].head())

# Load coarse annotation
coarse = pd.read_csv("annotations/coarse/01-03-0006.csv")
print(coarse.head())
```

## PSG Channels

Six channels selected following AASM recommendations: F4-M1, C4-M1, O2-M1, E1-M2, E2-M2, Chin EMG.

## Citation

If you use MASS-EX in your research, please cite:

```bibtex
@dataset{mass_ex_2026,
  author    = {Deng, Guifeng and Wang, Pan and Jiang, Haiteng},
  title     = {{MASS-EX}: Expert Annotations with Reasoning for Interpretable Sleep Staging},
  year      = {2026},
  publisher = {Zenodo},
  version   = {1.0.0}
}
```

Additionally, cite the original MASS dataset:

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

## License

This dataset is licensed under [CC BY-NC 4.0](LICENSE). Use of the underlying PSG data is subject to the [MASS dataset license](https://borealisdata.ca/dataset.xhtml?persistentId=doi:10.5683/SP3/9MYUCS).

## References

1. O'Reilly C, et al. Montreal Archive of Sleep Studies: an open-access resource for instrument benchmarking and exploratory research. *J Sleep Res*. 2014;23(6):628-635.
2. Berry RB, et al. The AASM Manual for the Scoring of Sleep and Associated Events: Rules, Terminology and Technical Specifications. Version 3.0. American Academy of Sleep Medicine, 2023.
