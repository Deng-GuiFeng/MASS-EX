# MASS-EX: Expert-Annotated Dataset for Interpretable Sleep Staging

[中文版](README_zh.md)

> **Associated Paper:**  
> Guifeng Deng, Pan Wang, Jiquan Wang, Shuying Rao, Junyi Xie, Wanjun Guo, Tao Li, Haiteng Jiang. "SleepVLM: Explainable and Rule-Grounded Sleep Staging via a Vision-Language Model." *arXiv preprint*, 2026. [arXiv:2603.26738](https://arxiv.org/abs/2603.26738)

---

## Authors

| Name | Affiliation | ORCID |
|------|------------|-------|
| Guifeng Deng | Zhejiang University | [0009-0001-1940-7797](https://orcid.org/0009-0001-1940-7797) |
| Pan Wang | Wenzhou Medical University | [0009-0001-6664-6934](https://orcid.org/0009-0001-6664-6934) |
| Wanjun Guo | Zhejiang University | [0000-0002-0517-3352](https://orcid.org/0000-0002-0517-3352) |
| Tao Li ✉ | Zhejiang University | [0000-0003-3831-901X](https://orcid.org/0000-0003-3831-901X) |
| Haiteng Jiang ✉ | Zhejiang University | [0000-0003-0739-8413](https://orcid.org/0000-0003-0739-8413) |

**Correspondence:** Tao Li (litaozjusc@zju.edu.cn) and Haiteng Jiang (h.jiang@zju.edu.cn)

---

## Overview

MASS-EX (**M**ontreal **A**rchive of **S**leep **S**tudies — **EX**pert annotations) is an expert-annotated dataset built upon the MASS SS3 subset. For each 30-second polysomnography (PSG) epoch, it provides a sleep stage label, applicable AASM rule identifiers, and—for a fine-annotated subset—a full expert-written rationale describing the clinical reasoning behind the staging decision. MASS-EX was developed to support research on interpretable automated sleep staging, as described in the accompanying SleepVLM paper.

| Statistic | Value |
|-----------|-------|
| Subjects | 62 |
| Total epochs | 59,317 |
| Annotated epochs (with rule identifiers) | 59,193 |
| Fine annotations (with rationale) | 5 subjects · 5,006 epochs |
| Coarse annotations (rules only) | 57 subjects · 54,187 epochs |
| Sleep stages | W, N1, N2, N3, R |
| Rule library | 15 AASM-based rules |

> **Important:** This repository contains **annotations only**. The underlying PSG signals must be obtained separately from the [MASS repository](https://borealisdata.ca/dataset.xhtml?persistentId=doi:10.5683/SP3/9MYUCS). Use of the original PSG data is subject to the MASS data use agreement.

## Annotation Pipeline

Annotations were produced through an **expert-driven, machine-assisted pipeline** as described in the Methods section of the accompanying paper:

1. **Rule library development.** A trained sleep technologist and a senior sleep medicine physician (with over a decade of clinical experience) jointly developed a set of 15 operationalized AASM sleep staging rules applicable to the six-channel montage (F4-M1, C4-M1, O2-M1, LOC, ROC, Chin EMG) used in this study.
2. **Exemplar authoring.** The two experts authored high-quality exemplar annotations for each sleep stage.
3. **Machine-assisted draft generation.** A locally deployed Qwen2.5-VL-72B-Instruct model generated draft annotations for all target epochs using the expert exemplars as few-shot demonstrations.
4. **Expert review.** The trained sleep technologist manually reviewed and corrected every generated annotation.
5. **Expert verification.** The senior physician independently verified and finalized the results.

Because the model input uses a preceding–current–subsequent three-epoch window, the first and last epoch of each recording could not serve as the center epoch. These boundary epochs are therefore excluded from annotation (their `applicable_rules` and `reasoning_text` fields are empty).

## Annotation Format

### Fine Annotations

Five subjects (5,006 annotated epochs) include the full expert-written rationale.

| Column | Description |
|--------|-------------|
| `custom_id` | Unique epoch identifier (`{subject}#{epoch}_{stage}`) |
| `Subject` | Subject ID from MASS-SS3 |
| `N` | Epoch number (0-indexed) |
| `Stage` | Sleep stage label (W / N1 / N2 / N3 / R) |
| `reasoning_text` | Expert rationale describing channel-level observations, feature identification, rule citation, and staging conclusion |
| `applicable_rules` | AASM rule identifiers applied (e.g., `"W.1, W.2"`) |

### Coarse Annotations

Fifty-seven subjects (54,187 annotated epochs) include rule identifiers but no rationale text.

| Column | Description |
|--------|-------------|
| `custom_id` | Unique epoch identifier |
| `Subject` | Subject ID from MASS-SS3 |
| `N` | Epoch number (0-indexed) |
| `Stage` | Sleep stage label (W / N1 / N2 / N3 / R) |
| `applicable_rules` | AASM rule identifiers applied |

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
<td><b>Rationale</b></td>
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

The 15 scoring rules referenced in annotations are documented in [`sleep_staging_rules.md`](sleep_staging_rules.md). These rules were extracted and summarized by a trained sleep technologist and a senior sleep medicine physician based on the AASM guidelines, applicable to the six selected channels and adult populations.

## PSG Channels

Six channels following the AASM-recommended montage for adult sleep staging:

| Channel | Derivation | Function |
|---------|-----------|----------|
| F4-M1 | Frontal EEG | K-complex and slow-wave detection |
| C4-M1 | Central EEG | Sleep spindle detection |
| O2-M1 | Occipital EEG | Alpha rhythm detection |
| LOC | Left EOG | Eye movement detection |
| ROC | Right EOG | Conjugate eye movement detection |
| Chin EMG | Submental EMG | Muscle tone assessment |

## Repository Structure

```
MASS-EX/
├── README.md                    # This file
├── README_zh.md                 # Chinese version
├── LICENSE                      # CC BY-NC 4.0
├── CITATION.cff                 # Machine-readable citation metadata
├── .zenodo.json                 # Zenodo metadata for GitHub integration
├── requirements.txt             # Python dependencies
├── sleep_staging_rules.md       # 15 AASM-based scoring rules
├── annotations/
│   ├── fine/                    # 5 subjects with rationale
│   │   ├── 01-03-0001.csv
│   │   └── ...
│   └── coarse/                  # 57 subjects, rules only
│       ├── 01-03-0006.csv
│       └── ...
├── assets/                      # Sample images for README
└── scripts/
    ├── preprocess_mass.py       # MASS-SS3 preprocessing pipeline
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
MASS-EX/
└── data/
    └── MASS-SS3/
        └── edfs/
            ├── 01-03-0001 PSG.edf
            ├── 01-03-0001 Base.edf
            └── ...
```

### 4. Preprocess and Render Waveform Images

```bash
python scripts/preprocess_mass.py --input data/MASS-SS3/edfs --output data/MASS-SS3/images
```

### 5. Load Annotations

```python
import pandas as pd

# Load a fine annotation (with rationale)
fine = pd.read_csv("annotations/fine/01-03-0001.csv")
print(fine[["custom_id", "Stage", "applicable_rules", "reasoning_text"]].head())

# Load a coarse annotation (rules only)
coarse = pd.read_csv("annotations/coarse/01-03-0006.csv")
print(coarse[["custom_id", "Stage", "applicable_rules"]].head())
```

## Ethics Statement

The MASS dataset was collected with appropriate institutional ethical approval as described in O'Reilly et al. (2014). MASS-EX contains only derived annotations (sleep stage labels, rule identifiers, and textual rationales) and does not include any personally identifiable information or original physiological signals.

## Citation

If you use MASS-EX in your research, please cite both the accompanying paper and this dataset:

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

Additionally, please cite the original MASS dataset:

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

## License

This dataset is licensed under [Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)](LICENSE). Use of the underlying PSG signals is subject to the [MASS data use agreement](https://borealisdata.ca/dataset.xhtml?persistentId=doi:10.5683/SP3/9MYUCS).

## References

1. Deng G, Wang P, Wang J, Rao S, Xie J, Guo W, Li T, Jiang H. SleepVLM: Explainable and Rule-Grounded Sleep Staging via a Vision-Language Model. *arXiv preprint arXiv:2603.26738.* 2026.
2. O'Reilly C, Gosselin N, Carrier J, Nielsen T. Montreal Archive of Sleep Studies: an open-access resource for instrument benchmarking and exploratory research. *J Sleep Res*. 2014;23(6):628–635.
3. Berry RB, et al. The AASM Manual for the Scoring of Sleep and Associated Events: Rules, Terminology and Technical Specifications. Version 3. American Academy of Sleep Medicine; 2023.
