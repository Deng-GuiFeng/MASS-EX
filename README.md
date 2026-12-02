# MASS-EX: Expert-Annotated Dataset for Interpretable Sleep Staging

[中文版](README_zh.md)

> **Associated Paper:**  
> Guifeng Deng, Pan Wang, Mengfan Niu, Jiquan Wang, Shuying Rao, Junyi Xie, Xi'ang Chen, Sha Zhao, Gang Pan, Wanjun Guo, Jianjun Li, Tao Li, Haiteng Jiang. "SleepVLM: A Rule-Grounded Vision-Language Model for Auditable Sleep Staging." *arXiv preprint*, 2026. [arXiv:2603.26738](https://arxiv.org/abs/2603.26738)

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

MASS-EX (**M**ontreal **A**rchive of **S**leep **S**tudies — **EX**pert annotations) is an expert-annotated dataset built upon MASS-SS3. For each 30-second polysomnography (PSG) epoch, it provides a sleep stage label, the applicable rule identifiers, and—for a fine-grained subset—an expert-annotated rationale describing the waveform evidence behind the staging decision. MASS-EX was developed to support research on interpretable automated sleep staging, as described in the accompanying SleepVLM paper.

| Statistic | Value |
|-----------|-------|
| Subjects | 62 |
| Total epochs | 59,317 |
| Annotated epochs (with rule identifiers) | 59,193 |
| Fine annotations (with rationale) | 5 subjects · 5,006 epochs |
| Coarse annotations (rules only) | 57 subjects · 54,187 epochs |
| Sleep stages | W, N1, N2, N3, R |
| Rule set | 15 rules adapted from the AASM manual (Version 3) |

> **Important:** This repository contains **annotations only**. The underlying PSG signals must be obtained separately from the [MASS repository](https://borealisdata.ca/dataset.xhtml?persistentId=doi:10.5683/SP3/9MYUCS). Use of the original PSG data is subject to the MASS data use agreement.

## Annotation Process

A trained sleep technologist and a senior sleep medicine physician with more than a decade of clinical experience produced all annotations:

1. **Rule set.** The two experts jointly adapted 15 adult sleep staging rules from Version 3 of the AASM manual, restricted to criteria applicable to the six-channel montage (F4-M1, C4-M1, O2-M1, LOC, ROC, chin EMG).
2. **Exemplars.** They selected 16 epochs that together cover all 15 rules and wrote an exemplar annotation for each, describing channel-wise waveforms, identifying supporting features, citing the applicable rules, and stating the stage.
3. **Rationale drafts (fine-grained subset).** Using the exemplars as few-shot demonstrations, a locally deployed Qwen2.5-VL-72B-Instruct model generated initial rationale drafts.
4. **Technologist revision.** The technologist checked the waveform descriptions and rule citations of each draft against the waveform image, revised 4,639 drafts (92.7%), and assigned the applicable rule identifiers. For the coarse subset, the technologist assigned the applicable rule identifiers directly.
5. **Physician review.** The physician reviewed all annotations of both subsets and corrected entries as needed.

Each epoch was annotated alongside its preceding and subsequent epochs to cover rules that refer to adjacent epochs. The first and last epoch of each recording lack one adjacent epoch and are therefore not annotated (their `applicable_rules` and `reasoning_text` fields are empty).

## Annotation Format

### Fine Annotations

Five subjects (5,006 annotated epochs) include an expert-annotated rationale.

| Column | Description |
|--------|-------------|
| `custom_id` | Unique epoch identifier (`{subject}#{epoch}_{stage}`) |
| `Subject` | Subject ID from MASS-SS3 |
| `N` | Zero-based index of the epoch among the scored 30-second epochs of the recording, in chronological order (the numbering produced by `scripts/preprocess_mass.py`) |
| `Stage` | Sleep stage label (W / N1 / N2 / N3 / R) |
| `reasoning_text` | Expert-annotated rationale describing channel-level observations, feature identification, rule citation, and staging conclusion |
| `applicable_rules` | Identifiers of the applicable rules (e.g., `"W.1, W.2"`) |

### Coarse Annotations

Fifty-seven subjects (54,187 annotated epochs) include rule identifiers but no rationale text.

| Column | Description |
|--------|-------------|
| `custom_id` | Unique epoch identifier |
| `Subject` | Subject ID from MASS-SS3 |
| `N` | Zero-based index of the epoch among the scored 30-second epochs of the recording, in chronological order (the numbering produced by `scripts/preprocess_mass.py`) |
| `Stage` | Sleep stage label (W / N1 / N2 / N3 / R) |
| `applicable_rules` | Identifiers of the applicable rules |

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

The 15 rules referenced in the annotations are documented in [`sleep_staging_rules.md`](sleep_staging_rules.md). They were adapted by a trained sleep technologist and a senior sleep medicine physician from Version 3 of the AASM manual and are restricted to criteria applicable to the six selected channels in adults.

## PSG Channels

Six channels following the AASM-recommended montage for adult sleep staging:

| Channel | Signal | Used for |
|---------|--------|----------|
| F4-M1 | Frontal EEG | K complexes and slow waves |
| C4-M1 | Central EEG | Sleep spindles and vertex sharp waves |
| O2-M1 | Occipital EEG | Alpha rhythm |
| LOC, ROC | Left and right EOG | Eye blinks, rapid and slow eye movements |
| Chin EMG | Submental EMG | Muscle tone |

## Repository Structure

```
MASS-EX/
├── README.md                    # This file
├── README_zh.md                 # Chinese version
├── LICENSE                      # CC BY-NC 4.0
├── CITATION.cff                 # Machine-readable citation metadata
├── .zenodo.json                 # Zenodo metadata for GitHub integration
├── requirements.txt             # Python dependencies
├── sleep_staging_rules.md       # Rule set (15 rules)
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

1. Deng G, Wang P, Niu M, Wang J, Rao S, Xie J, Chen X, Zhao S, Pan G, Guo W, Li J, Li T, Jiang H. SleepVLM: A Rule-Grounded Vision-Language Model for Auditable Sleep Staging. *arXiv preprint arXiv:2603.26738.* 2026.
2. O'Reilly C, Gosselin N, Carrier J, Nielsen T. Montreal Archive of Sleep Studies: an open-access resource for instrument benchmarking and exploratory research. *J Sleep Res*. 2014;23(6):628–635.
3. Berry RB, et al. The AASM Manual for the Scoring of Sleep and Associated Events: Rules, Terminology and Technical Specifications. Version 3. American Academy of Sleep Medicine; 2023.
