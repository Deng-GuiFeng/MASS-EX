import os
import numpy as np
import shutil
from multiprocessing import Pool
from tqdm import tqdm
import mne
from mne.io import read_raw_edf

from eeg_renderer import render_eeg_from_dict


def find_files_with_suffix(dir, suffix):
    matched_files = []
    for dirpath, dirnames, filenames in os.walk(dir):
        for filename in filenames:
            if filename.endswith(suffix):
                matched_files.append(os.path.join(dirpath, filename))
    return matched_files


def get_ch_names(edf_path):
    """Return channel names without preloading samples (faster)."""
    sig_raw = read_raw_edf(edf_path, preload=False, verbose=False)
    return sig_raw.ch_names


def load_sig(sig_path, channel_id):
    """Load signals needed for the configured channels.

    Builds a safe include list (subset of existing channels only) to avoid MNE
    errors, computes sample rate from time column, and returns a dict of
    requested target channels.
    """
    # Discover available channels first (no preload)
    avail_full = set(get_ch_names(sig_path))

    # Build include list safely (only names that truly exist in file)
    include_channels = set()
    for channel_options in channel_id.values():
        for option in channel_options:
            if isinstance(option, tuple):
                # differential pair: add both if present
                for ch in option:
                    if ch in avail_full:
                        include_channels.add(ch)
            else:
                # single channel name
                if option in avail_full:
                    include_channels.add(option)

    if not include_channels:
        # Still read header to get start_time, then return empty dict
        raw_hdr = read_raw_edf(sig_path, preload=False, verbose=False)
        start_time = raw_hdr.info.get('meas_date')
        if start_time is not None:
            try:
                start_time = start_time.replace(tzinfo=None)
            except Exception:
                pass
        print(f"Warning: No required channels found in {sig_path}. Available: {sorted(list(avail_full))}")
        return start_time, {}

    # Read only necessary channels
    sig_raw = read_raw_edf(sig_path, include=sorted(list(include_channels)), verbose=False)
    available_channels = set(sig_raw.ch_names)
    sig_data = sig_raw.to_data_frame().to_numpy()  # (TN, C) with leading time column
    # Derive sample rate from time column
    if sig_data.shape[0] >= 2:
        sample_rate = round(1 / (sig_data[1, 0] - sig_data[0, 0]))
    else:
        sample_rate = int(sig_raw.info.get('sfreq') or 100)

    # get start time, guard None
    start_time = sig_raw.info.get('meas_date')
    if start_time is not None:
        try:
            start_time = start_time.replace(tzinfo=None)    # remove timezone
        except Exception:
            pass

    sig_dict = {}

    for target_ch, channel_options in channel_id.items():
        channel_data = None

        # Try each option in order
        for option in channel_options:
            if isinstance(option, tuple) and len(option) == 2:
                # This is a differential pair (e.g., ('F3', 'M2'))
                ch1, ch2 = option
                if ch1 in available_channels and ch2 in available_channels:
                    ch1_idx = sig_raw.ch_names.index(ch1)
                    ch2_idx = sig_raw.ch_names.index(ch2)
                    channel_data = sig_data[:, ch1_idx + 1] - sig_data[:, ch2_idx + 1]  # +1 to skip time column
                    break
            else:
                # This is a single channel (e.g., 'F3-M2')
                if option in available_channels:
                    ch_idx = sig_raw.ch_names.index(option)
                    channel_data = sig_data[:, ch_idx + 1]  # +1 to skip time column
                    break

        if channel_data is not None:
            sig_dict[target_ch] = {
                'sample_rate': sample_rate,
                'data': channel_data
            }
        else:
            print(f"Warning: Could not find any valid option for channel {target_ch}, existing channels: {sig_raw.ch_names}, {sig_path}")

    return start_time, sig_dict


def load_ano(ano_path):

    stages_mapping = {
        'Sleep stage W': 0,
        'Sleep stage 1': 1,
        'Sleep stage 2': 2,
        'Sleep stage 3': 3, 'Sleep stage 4': 3,
        'Sleep stage R': 4,
    }

    ano_raw = mne.read_annotations(ano_path)
    ano_raw_dsp = ano_raw.description
    stages_onset = ano_raw.onset
    stages_duration = ano_raw.duration

    vectorized_mapping = np.vectorize(lambda x: stages_mapping.get(x, -1))
    stages = vectorized_mapping(ano_raw_dsp)

    return stages, stages_onset, stages_duration


def align_sig_by_annotations(sig_dict, stages, stages_onset, stages_duration):
    """
    Align and concatenate continuous signals based on annotation onset and duration,
    ensuring alignment with labels.

    Inputs:
    - sig_dict: {ch_name: { 'sample_rate': int, 'data': 1D np.ndarray }}
    - stages: (N,) np.ndarray with values in {0..4} or -1 (unknown)
    - stages_onset: (N,) annotation onset times (seconds)
    - stages_duration: (N,) annotation durations (seconds)

    Outputs:
    - aligned_sig_dict: Structure consistent with sig_dict, but data is
      cropped/concatenated as continuous segments aligned with labels
    - aligned_stages: (M,) aligned labels, one per 30-second epoch,
      where M is cumulative epoch count by duration

    Notes:
    - For each valid annotation (stages in 0..4), convert onset and duration
      to sample point intervals.
    - To ensure consistency with 30-second epoch segmentation, round duration
      down to integer multiples of 30 seconds, and crop signals accordingly
      to ensure signal length is exactly 30s*sr integer multiples.
    """
    if not sig_dict:
        return sig_dict, np.array([], dtype=np.int32)

    # Get sample rate from first channel (MASS-SS3 has consistent sample rates)
    any_ch = next(iter(sig_dict))
    sr = int(round(sig_dict[any_ch]['sample_rate']))

    # Valid label indices (exclude unknown/invalid labels and non-positive durations)
    valid_idx = np.where((stages >= 0) & (stages <= 4) & (stages_duration > 0))[0]
    if valid_idx.size == 0:
        return sig_dict, np.array([], dtype=np.int32)

    # Pre-construct sample intervals and initial label repeat counts (30s = 1 epoch)
    segs = []  # (start_samp, n_epochs, stage)
    epoch_samps = 30 * sr

    for i in valid_idx:
        onset_sec = float(stages_onset[i])
        dur_sec = float(stages_duration[i])

        # Align to sample points and round duration to 30s integer multiples (floor)
        start_samp = int(round(onset_sec * sr))
        n_epochs = int(np.floor(dur_sec / 30.0 + 1e-6))
        if n_epochs <= 0:
            continue
        segs.append((start_samp, n_epochs, int(stages[i])))

    if not segs:
        return sig_dict, np.array([], dtype=np.int32)

    # For each segment, calculate available epoch count based on minimum available
    # length across all channels, ensuring channel-label consistency
    # First collect channel lengths
    ch_lengths = {ch_name: len(ch['data']) for ch_name, ch in sig_dict.items()}

    # Determine final available epoch count for each segment
    segs_final = []  # (start_samp, n_epochs_final, stage)
    for (s, n_ep, stg) in segs:
        # Calculate max available epoch count per channel, then take minimum
        n_ep_candidates = []
        for L in ch_lengths.values():
            if s >= L:
                n_ep_candidates.append(0)
            else:
                max_samps = L - s
                n_ep_candidates.append(max_samps // epoch_samps)
        n_ep_final = min(n_ep, min(n_ep_candidates) if n_ep_candidates else 0)
        if n_ep_final > 0:
            segs_final.append((s, n_ep_final, stg))

    if not segs_final:
        # No available segments
        aligned_sig_dict = {}
        for ch_name, ch in sig_dict.items():
            aligned_sig_dict[ch_name] = {
                'sample_rate': sr,
                'data': np.array([], dtype=ch['data'].dtype)
            }
        return aligned_sig_dict, np.array([], dtype=np.int32)

    # Build aligned channel data and unified labels
    aligned_sig_dict = {}
    aligned_labels = []
    for ch_name, ch in sig_dict.items():
        data = ch['data']
        parts = []
        for (s, n_ep_final, stg) in segs_final:
            e = s + n_ep_final * epoch_samps
            parts.append(data[s:e])
        if parts:
            aligned_data = np.concatenate(parts, axis=0)
        else:
            aligned_data = np.array([], dtype=data.dtype)
        aligned_sig_dict[ch_name] = {
            'sample_rate': sr,
            'data': aligned_data
        }

    # Generate unified label sequence
    for (_, n_ep_final, stg) in segs_final:
        aligned_labels.extend([stg] * n_ep_final)
    final_labels = np.asarray(aligned_labels, dtype=np.int32)

    return aligned_sig_dict, final_labels


def process_recording(sub_id, sig_path, ano_path):
    # print(f"\nProcessing {sub_id}...")

    try:
        # Read EEG signals and sleep stage annotations
        start_time, sig_dict = load_sig(sig_path, channel_id)  # returns start_time and sig_dict
        ano, stages_onset, stages_duration = load_ano(ano_path)

        sig_dict, ano = align_sig_by_annotations(sig_dict, ano, stages_onset, stages_duration)

        # Check if there are available channels
        channel_names = list(channel_id.keys())
        available_names = [ch for ch in channel_names if ch in sig_dict]

        if len(available_names) == 0:
            print(f"[Skip] {sub_id}: no valid channels found.")
            return False

        # print(f"  Available channels: {available_names}")

        # Filter available channel data
        filtered_sig_dict = {ch: sig_dict[ch] for ch in available_names}

        # Check sample rate consistency
        sample_rates = [filtered_sig_dict[ch]['sample_rate'] for ch in available_names]
        if len(set(sample_rates)) > 1:
            print(f"Warning: Inconsistent sample rates found: {set(sample_rates)}")

        # Call EEG rendering function
        rendered_files = render_eeg_from_dict(
            sig_dict=filtered_sig_dict,
            ano_stages=ano,
            output_dir=dst_root,
            sub_id=sub_id
        )

        if rendered_files:
            # print(f"  Successfully rendered {len(rendered_files)} segments for {sub_id}")
            return True
        else:
            # print(f"  No segments rendered for {sub_id}")
            return False

    except Exception as e:
        print(f"Error processing {sub_id}: {e}")
        import traceback
        traceback.print_exc()
    return False


def _process_recording_star(args):
    """Top-level wrapper to unpack tuple args for multiprocessing."""
    sub_id, sig_path, ano_path = args
    return process_recording(sub_id, sig_path, ano_path)


def run(num_processes):
    Inputs = []

    edf_files = find_files_with_suffix(src_root, ".edf")
    subjects = set(os.path.basename(f).split(' ')[0] for f in edf_files) - set(SUB_REMOVE)

    for sub_id in subjects:
        sig_path = os.path.join(src_root, f"{sub_id} PSG.edf")
        ano_path = os.path.join(src_root, f"{sub_id} Base.edf")

        if os.path.exists(sig_path) and os.path.exists(ano_path):
            Inputs.append((sub_id, sig_path, ano_path))

    print(f"Found {len(Inputs)} valid subjects to process")

    # Create output directory
    os.makedirs(dst_root, exist_ok=True)

    # Track processing results
    success_count = 0
    total_count = len(Inputs)

    if total_count == 0:
        print("No subjects to process!")
        return

    # Use multiprocessing
    print(f"Starting multiprocessing with {num_processes} workers...")

    try:
        # Use process pool
        with Pool(num_processes) as pool:
            # Use imap_unordered for progress feedback and improved parallel efficiency
            results = []
            with tqdm(total=total_count, desc="Processing MASS Dataset") as pbar:
                for result in pool.imap_unordered(_process_recording_star, Inputs):
                    results.append(result)
                    if result:
                        success_count += 1
                    pbar.update(1)
            # with-context will handle close/join

    except KeyboardInterrupt:
        print("\nInterrupted by user!")
        pool.terminate()
        pool.join()
        return
    except Exception as e:
        print(f"Error in multiprocessing: {e}")
        return

    print(f"\nProcessing completed!")
    print(f"Successfully processed: {success_count}/{total_count} subjects")
    print(f"Success rate: {success_count/total_count*100:.1f}%")
    print(f"Output directory: {dst_root}")


if __name__ == "__main__":
    print('='*30 + 'PREPROCESSING MASS DATASET' + '='*30)

    channel_id = {
        # 'F3': ('EEG F3-CLE', 'EEG F3-LER'),
        'F4': ('EEG F4-CLE', 'EEG F4-LER'),
        # 'C3': ('EEG C3-CLE', 'EEG C3-LER'),
        'C4': ('EEG C4-CLE', 'EEG C4-LER'),
        # 'O1': ('EEG O1-CLE', 'EEG O1-LER'),
        'O2': ('EEG O2-CLE', 'EEG O2-LER'),
        'E1': ('EOG Left Horiz',),
        'E2': ('EOG Right Horiz',),

        'Chin': (('EMG Chin1','EMG Chin2'),),
    }

    ### MASS-SS3 ###
    print('='*30 + 'PREPROCESSING MASS-SS3 DATASET' + '='*30)

    src_root = r"MASS-SS3/edfs/"
    dst_root = r"MASS-SS3/images/"
    shutil.rmtree(dst_root, ignore_errors=True)
    SUB_REMOVE = []
    run(64)
