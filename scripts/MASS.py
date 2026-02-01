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
        start_time = raw_hdr.info.get("meas_date")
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
        sample_rate = int(sig_raw.info.get("sfreq") or 100)

    # get start time, guard None
    start_time = sig_raw.info.get("meas_date")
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
                # This is a differential pair (e.g., (
                ch1, ch2 = option
                if ch1 in available_channels and ch2 in available_channels:
                    ch1_idx = sig_raw.ch_names.index(ch1)
                    ch2_idx = sig_raw.ch_names.index(ch2)
                    channel_data = sig_data[:, ch1_idx + 1] - sig_data[:, ch2_idx + 1]  # +1 to skip time column
                    break
            else:
                # This is a single channel (e.g., 
                if option in available_channels:
                    ch_idx = sig_raw.ch_names.index(option)
                    channel_data = sig_data[:, ch_idx + 1]  # +1 to skip time column
                    break

        if channel_data is not None:
            sig_dict[target_ch] = {
                "sample_rate": sample_rate,
                "data": channel_data
            }
        else:
            print(f"Warning: Could not find any valid option for channel {target_ch}, existing channels: {sig_raw.ch_names}, {sig_path}")

    return start_time, sig_dict


def load_ano(ano_path):

    stages_mapping = {
        "Sleep stage W": 0, 
        "Sleep stage 1": 1, 
        "Sleep stage 2": 2,
        "Sleep stage 3": 3, "Sleep stage 4": 3, 
        "Sleep stage R": 4, 
    }

    ano_raw = mne.read_annotations(ano_path)
    ano_raw_dsp = ano_raw.description
    stages_onset = ano_raw.onset
    stages_duration = ano_raw.duration

    vectorized_mapping = np.vectorize(lambda x: stages_mapping.get(x, -1))
    stages = vectorized_mapping(ano_raw_dsp)

    return stages, stages_onset, stages_duration


def align_sig_by_annotations(sig_dict, stages, stages_onset, stages_duration):
    if not sig_dict:
        return sig_dict, np.array([], dtype=np.int32)

    # Take the sample rate of the first channel (all channels in MASS-SS1 have the same sample rate)
    any_ch = next(iter(sig_dict))
    sr = int(round(sig_dict[any_ch]["sample_rate"]))

    # Valid label index (excluding unknown or illegal labels and non-positive duration)
    valid_idx = np.where((stages >= 0) & (stages <= 4) & (stages_duration > 0))[0]
    if valid_idx.size == 0:
        return sig_dict, np.array([], dtype=np.int32)

    # Pre-construct the sampling interval and the number of initial labels to be repeated for all segments (30s as 1 epoch)
    segs = []  # (start_samp, n_epochs, stage)
    epoch_samps = 30 * sr

    for i in valid_idx:
        onset_sec = float(stages_onset[i])
        dur_sec = float(stages_duration[i])

        # Align with sampling points and round the duration down to an integer multiple of 30s
        start_samp = int(round(onset_sec * sr))
        n_epochs = int(np.floor(dur_sec / 30.0 + 1e-6))
        if n_epochs <= 0:
            continue
        segs.append((start_samp, n_epochs, int(stages[i])))

    if not segs:
        return sig_dict, np.array([], dtype=np.int32)

    # For each segment, uniformly calculate the number of available epochs based on the minimum available length of all channels to ensure that the channels and labels are consistent
    # First collect the length of each channel
    ch_lengths = {ch_name: len(ch["data"]) for ch_name, ch in sig_dict.items()}

    # Determine the final number of available epochs for each segment
    segs_final = []  # (start_samp, n_epochs_final, stage)
    for (s, n_ep, stg) in segs:
        # For each channel, calculate the maximum number of available epochs for this segment, and then take the minimum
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
                "sample_rate": sr,
                "data": np.array([], dtype=ch["data"].dtype)
            }
        return aligned_sig_dict, np.array([], dtype=np.int32)

    # Construct aligned channel data and unified labels
    aligned_sig_dict = {}
    aligned_labels = []
    for ch_name, ch in sig_dict.items():
        data = ch["data"]
        parts = []
        for (s, n_ep_final, stg) in segs_final:
            e = s + n_ep_final * epoch_samps
            parts.append(data[s:e])
        if parts:
            aligned_data = np.concatenate(parts, axis=0)
        else:
            aligned_data = np.array([], dtype=data.dtype)
        aligned_sig_dict[ch_name] = {
            "sample_rate": sr,
            "data": aligned_data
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
        
        # Filter out available channel data
        filtered_sig_dict = {ch: sig_dict[ch] for ch in available_names}
        
        # Check sample rate consistency
        sample_rates = [filtered_sig_dict[ch]["sample_rate"] for ch in available_names]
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
    subjects = set(os.path.basename(f).split(" ")[0] for f in edf_files) - set(SUB_REMOVE)

    for sub_id in subjects:
        sig_path = os.path.join(src_root, f"{sub_id} PSG.edf")
        ano_path = os.path.join(src_root, f"{sub_id} Base.edf")

        if os.path.exists(sig_path) and os.path.exists(ano_path):
            Inputs.append((sub_id, sig_path, ano_path))

    print(f"Found {len(Inputs)} valid subjects to process")
    
    # Create output directory
    os.makedirs(dst_root, exist_ok=True)
    
    # Count processing results
    success_count = 0
    total_count = len(Inputs)
    
    if total_count == 0:
        return

    with Pool(processes=num_processes) as pool:
        results = list(tqdm(pool.imap(_process_recording_star, Inputs), total=total_count))
        success_count = sum(1 for r in results if r)

    print(f"\nFinished processing. {success_count}/{total_count} subjects successfully rendered.")


if __name__ == "__main__":
    # ====================================================================
    #                           CONFIG
    # ====================================================================
    src_root = "/path/to/your/MASS-SS3/polysomnography/edfs/"
    dst_root = "/path/to/your/output/directory/"
    num_processes = 4  # Number of parallel processes

    # Channels to extract, with fallback options
    channel_id = {
        "F4-M1": ["F4-M1", ("F4", "M1")],
        "C4-M1": ["C4-M1", ("C4", "M1")],
        "O2-M1": ["O2-M1", ("O2", "M1")],
        "E1-M2": ["E1-M2", ("E1", "M2")],
        "E2-M2": ["E2-M2", ("E2", "M2")],
        "Chin EMG": ["Chin EMG", "EMG Chin"],
    }

    # Subjects to exclude
    SUB_REMOVE = {
        # Add subject IDs to exclude, e.g., "01-03-0001"
    }
    # ====================================================================

    run(num_processes)
