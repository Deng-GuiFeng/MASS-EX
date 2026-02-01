# MASS-EX: A Rule-based Annotation Dataset for Interpretable Sleep Staging

**Version:** 1.0.0  
**Release Date:** February 1, 2026  
**Contact:** Guifeng Deng (12415024@zju.edu.cn)

---

## 1. Introduction

MASS-EX (**M**ontreal **A**rchive of **S**leep **S**tudies - **Ex**planations) is a derivative dataset designed to facilitate research in interpretable automated sleep staging. It provides detailed, expert-derived annotations and the explicit reasoning rules used for scoring, based on a subset of the Montreal Archive of Sleep Studies (MASS) SS3 cohort [1].

This dataset was created to bridge the gap between black-box machine learning models and the nuanced, rule-based decision-making process of human experts. By providing not just the sleep stage labels but also the specific AASM-based rules applied for each 30-second epoch, MASS-EX enables the development and evaluation of models that can explain their predictions.

**Key Features:**

*   **Expert Annotations:** ~58,000 epochs scored by certified sleep technologists across 62 subjects.
*   **Two-Tier Annotation:**
    *   **Fine-grained:** For 5 subjects, annotations include detailed `reasoning_text` explaining the scoring logic.
    *   **Coarse:** For 57 subjects, annotations include the list of `applicable_rules`.
*   **Rule-based Framework:** A comprehensive library of 15 explicit scoring rules adapted from the AASM manual.
*   **Reproducibility Scripts:** Python scripts are provided to demonstrate how to process the original MASS data and render the PSG epochs into images.

**Important Note:** This dataset **does not** contain any raw or rendered polysomnography (PSG) signal data. Users must first obtain access to the original MASS-SS3 dataset via their official repository.

## 2. Rendered Samples

To provide a visual context for the annotations, here are samples of rendered 30-second PSG epochs, paired with their corresponding expert annotations.

### Fine-grained Annotation Samples (with Reasoning Text)

| Image | Custom ID | Stage | Applicable Rules | Reasoning Text |
| :--- | :--- | :--- | :--- | :--- |
| <img src="./rendered_samples/fine_examples/01-03-0001_0_W.png" width="400"> | `01-03-0001_0#W` | W | W.1, W.2 | In the target epoch N, the O2-M1 channel (red) displays a clear alpha rhythm (8-13 Hz) for approximately 22 seconds of the 30-second epoch (73.3%), characterized by a sinusoidal pattern with amplitude occupying 40-50% of the channel height (40-50 µV peak-to-peak) over the occipital region... |
| <img src="./rendered_samples/fine_examples/01-03-0001_100_N3.png" width="400"> | `01-03-0001_100#N3` | N3 | N3.1 | In the target epoch N, the F4-M1 channel (yellow) and C4-M1 channel (green) display high-amplitude (>75 µV peak-to-peak) slow-wave activity (0.5–2 Hz) for approximately 20 seconds, which constitutes 66.7% of the 30-second epoch... |
| <img src="./rendered_samples/fine_examples/01-03-0001_200_N2.png" width="400"> | `01-03-0001_200#N2` | N2 | N2.1 | In the target epoch N, a clear K-complex is visible in the F4-M1 channel (yellow) at 12 seconds, characterized by a sharp negative deflection followed by a positive component with a total duration of approximately 0.8 seconds... |
| <img src="./rendered_samples/fine_examples/01-03-0001_300_R.png" width="400"> | `01-03-0001_300#R` | R | R.1 | The target epoch N displays low-amplitude mixed-frequency EEG activity across all channels... The EOG channels (LOC cyan, ROC magenta) show conjugate rapid eye movements (REMs) at 5-7 seconds and 18-20 seconds... The chin EMG channel (blue) exhibits the lowest muscle tone... |
| <img src="./rendered_samples/fine_examples/01-03-0001_400_N2.png" width="400"> | `01-03-0001_400#N2` | N2 | N2.2 | The target epoch N continues from a preceding N2 epoch and shows low-amplitude mixed-frequency EEG activity. Although no K-complexes or sleep spindles are present in this specific epoch, it does not meet the criteria for any other stage... |

### Coarse Annotation Samples (without Reasoning Text)

| Image | Custom ID | Stage | Applicable Rules |
| :--- | :--- | :--- | :--- |
| <img src="./rendered_samples/coarse_examples/01-03-0006_0_W.png" width="400"> | `01-03-0006_0#W` | W | W.1, W.2 |
| <img src="./rendered_samples/coarse_examples/01-03-0006_100_N3.png" width="400"> | `01-03-0006_100#N3` | N3 | N3.1 |
| <img src="./rendered_samples/coarse_examples/01-03-0006_200_W.png" width="400"> | `01-03-0006_200#W` | W | W.1 |
| <img src="./rendered_samples/coarse_examples/01-03-0006_300_N2.png" width="400"> | `01-03-0006_300#N2` | N2 | N2.1 |
| <img src="./rendered_samples/coarse_examples/01-03-0006_400_R.png" width="400"> | `01-03-0006_400#R` | R | R.1 |

## 3. Dataset Structure

```
mass-ex/
├── .gitignore
├── CITATION.cff
├── LICENSE
├── README.md
├── requirements.txt
├── annotations/
│   ├── fine_annotations/     (5 subjects, each as a .csv file)
│   │   ├── 01-03-0001.csv
│   │   └── ...
│   └── coarse_annotations/   (57 subjects, each as a .csv file)
│       ├── 01-03-0006.csv
│       └── ...
├── rendered_samples/
│   ├── fine_examples/
│   └── coarse_examples/
├── rules/
│   └── sleep_staging_rules.md
└── scripts/
    ├── MASS.py
    └── eeg_renderer.py
```

## 4. How to Use

1.  **Obtain MASS-SS3:** First, you must apply for and download the original MASS-SS3 dataset from the [official repository](https://borealisdata.ca/dataset.xhtml?persistentId=doi:10.5683/SP3/9MYUCS).

2.  **Install Dependencies:** Install the required Python packages:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Explore Annotations:** The `annotations/` directory contains the core data of this project. You can load the individual CSV files for each subject using pandas to explore the labels and reasoning.

4.  **Use the Scripts:** The `scripts/` directory contains helper functions to load data from the original `.edf` files (`MASS.py`) and to render the PSG epochs into images (`eeg_renderer.py`), as shown in the samples above. Note that the scripts are provided as a reference for reproducibility and may require path adjustments.

## 5. Data Description

### Annotations

*   **`annotations/fine_annotations/`**: Contains 5 CSV files, one for each of the first 5 subjects. These files include the `reasoning_text` column.
*   **`annotations/coarse_annotations/`**: Contains 57 CSV files, one for each of the remaining 57 subjects. The `reasoning_text` column is omitted.

**Columns in each CSV file:**

| Column Name | Data Type | Description |
| :--- | :--- | :--- |
| `custom_id` | String | A unique identifier for each epoch, combining subject ID and epoch number. |
| `Subject` | String | The subject identifier from the original MASS dataset. |
| `N` | Integer | The 30-second epoch number within the subject's recording. |
| `Stage` | String | The sleep stage label (W, N1, N2, N3, R). |
| `reasoning_text` | String | (Fine annotations only) A detailed, human-readable explanation of the scoring decision. |
| `applicable_rules` | String | A list of rule IDs (e.g., "W.1, N2.3") from the `sleep_staging_rules.md` file that apply to the epoch. |

### Rules

*   **`rules/sleep_staging_rules.md`**: A Markdown file detailing the 15 scoring rules used for annotation.

## 6. Citation

If you use the MASS-EX dataset in your research, please cite this work. The citation information is available in the `CITATION.cff` file.

A Zenodo DOI will be generated upon the first public release of this dataset.

Furthermore, you **must** also cite the original Montreal Archive of Sleep Studies (MASS) paper:

```bibtex
@article{oreilly2014montreal,
  title = {Montreal Archive of Sleep Studies: an open-access resource for instrument benchmarking and exploratory research},
  author = {O'Reilly, Christian and Gosselin, Nadia and Carrier, Julie and Nielsen, Tore},
  journal = {Journal of Sleep Research},
  volume = {23},
  number = {6},
  pages = {628--635},
  year = {2014},
  doi = {10.1111/jsr.12169},
  publisher = {Wiley Online Library}
}
```

## 7. License and Usage Restrictions

*   The MASS-EX dataset (annotations, rules, and scripts) is licensed under the **Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)** license. See the `LICENSE` file for more details.
*   Usage of this dataset is strictly limited to **non-commercial research purposes**.
*   Your use of the underlying PSG data is subject to the terms and conditions of the original **MASS dataset license**. You are responsible for adhering to their requirements.

---

*This dataset was prepared by Guifeng Deng, Pan Wang, and Haiteng Jiang.*
