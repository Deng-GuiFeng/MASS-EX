# Sleep Staging Rules

This document outlines the 15 sleep staging rules adapted from the AASM Manual for the Scoring of Sleep and Associated Events. These rules were used by expert sleep technologists to annotate the MASS-EX dataset.

---

### Stage W (Wakefulness)

Score an epoch as **Stage W** if more than 50% of the epoch meets any of the following criteria:

-   **Rule W.1**: The EEG shows alpha rhythm over the occipital region.
-   **Rule W.2**: Eye blinks at a frequency of 0.5–2 Hz are present.
-   **Rule W.3**: Irregular, conjugate rapid eye movements are present, accompanied by normal or increased chin EMG tone.

### Stage N1 (NREM Stage 1)

-   **For individuals who generate an alpha rhythm**:
    -   **Rule N1.1**: If attenuation of the alpha rhythm (replacement by low-amplitude, mixed-frequency (LAMF) activity) occurs for more than 50% of the epoch, score as **Stage N1**.
-   **For individuals who do not generate an alpha rhythm**:
    -   **Rule N1.2**: Commence scoring **Stage N1** from the earliest appearance of any of the following phenomena:
        -   EEG activity shifts into the 4–7 Hz range, with background frequencies slowed by ≥1 Hz compared with Stage W.
        -   Vertex sharp waves appear.
        -   Slow eye movements appear.

### Stage N2 (NREM Stage 2)

-   **Start of Stage N2**:
    -   **Rule N2.1**: Begin scoring **Stage N2** if one or both of the following waveforms occur (and N3 criteria are not met). The waveform must appear in the first half of the current epoch or the last half of the previous epoch:
        -   One or more K-complexes (not associated with arousals).
        -   One or more sleep spindles.
-   **Continuation of Stage N2**:
    -   **Rule N2.2**: If an epoch consists of LAMF activity without K-complexes or sleep spindles but follows an epoch scored as Stage N2 by Rule N2.1 and no arousal occurs, continue scoring as **Stage N2**.
    -   **Rule N2.3 (Continuation after N3)**: An epoch following Stage N3 that no longer meets N3 criteria, and does not meet criteria for Stage W or Stage R, is scored as **Stage N2**.
-   **End of Stage N2**:
    -   **Rule N2.4**: End scoring **Stage N2** when any of the following events occur:
        -   Transition to Stage W, Stage N3, or Stage R.
        -   An arousal occurs. The epoch after the arousal should be scored as Stage N1 until a K-complex or sleep spindle reappears.
        -   A major body movement occurs followed by slow eye movements. The epoch after the body movement should be scored as Stage N1.

### Stage N3 (NREM Stage 3)

-   **Rule N3.1**: Score as **Stage N3** if ≥20% of an epoch consists of slow-wave activity (0.5–2 Hz, >75 µV in frontal channels).

### Stage R (REM Sleep)

-   **Start of Stage R (Definite Stage R)**:
    -   **Rule R.1**: Score the epoch as **Stage R** if all of the following phenomena are present:
        -   Low-amplitude, mixed-frequency (LAMF) EEG activity.
        -   Low chin EMG tone.
        -   Rapid eye movements (REMs).
-   **Continuation of Stage R**:
    -   **Rule R.2**: If an epoch is contiguous with a definite Stage R epoch (before or after) and all of the following standards are met, continue scoring as **Stage R** even if the epoch has no REMs:
        -   The EEG shows LAMF activity with no K-complexes or sleep spindles.
        -   The chin EMG tone remains low.
        -   No arousal occurs.
-   **End of Stage R**:
    -   **Rule R.3**: End scoring **Stage R** when any of the following events occur:
        -   Transition to Stage W or Stage N3.
        -   Chin EMG tone markedly increases above the Stage R level, and the epoch meets criteria for Stage N1.
        -   An arousal occurs followed by slow eye movements. Subsequent epochs should be scored as Stage N1.
        -   K-complexes or sleep spindles appear without REMs. Score the epoch as Stage N2.

### Major Body Movements (MBM)

-   **Definition**: A major body movement is when movement and muscle artifact obscure more than half of the epoch's EEG signal, making the sleep stage indeterminable.
-   **Rule MBM.1**: If alpha rhythm can be identified in any part of the epoch, or the epochs immediately before and after are both Stage W, score the epoch with the body movement as **Stage W**.
-   **Rule MBM.2**: In other situations, score the epoch containing the major body movement as the same stage as the epoch that follows.
