#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
preprocess_mass.py - MASS-SS3 Polysomnography Data Preprocessing Script

This script processes polysomnography (PSG) data from the Montreal Archive of 
Sleep Studies (MASS) SS3 cohort, extracting specified EEG/EOG/EMG channels and 
rendering them as 30-second epoch images for sleep staging research.

Description:
------------
The script performs the following operations:
1. Reads EDF files containing PSG signals and sleep stage annotations
2. Extracts six channels recommended by AASM for sleep staging:
   - F4-M1 (frontal EEG) - for K-complex and slow-wave detection
   - C4-M1 (central EEG) - for sleep spindle detection  
   - O2-M1 (occipital EEG) - for alpha rhythm detection
   - E1-M2 (left EOG) - for eye movement detection
   - E2-M2 (right EOG) - for eye movement detection
   - Chin EMG - for muscle tone assessment
3. Aligns signals with sleep stage annotations
4. Renders each 30-second epoch as a standardized image

Prerequisites:
--------------
1. Obtain access to the MASS-SS3 dataset from:
   https://borealisdata.ca/dataset.xhtml?persistentId=doi:10.5683/SP3/9MYUCS

2. Install required packages:
   pip install numpy mne matplotlib scipy pandas tqdm

Directory Structure:
-------------------
Before running this script, organize your data as follows:

    your_workspace/
    ├── mass-ex/                      # This repository
    └── data/
        └── MASS-SS3/
            └── edfs/
                ├── 01-03-0001 PSG.edf    # PSG signal file
                ├── 01-03-0001 Base.edf   # Annotation file
                ├── 01-03-0002 PSG.edf
                ├── 01-03-0002 Base.edf
                └── ...

Usage:
------
    # From the repository root directory:
    python scripts/preprocess_mass.py --input ../data/MASS-SS3/edfs --output ../data/MASS-SS3/images

    # Or with default paths:
    python scripts/preprocess_mass.py

Output:
-------
Rendered images will be saved to:
    data/MASS-SS3/images/{subject_id}/{epoch_index}_{stage}.png

Example output structure:
    data/MASS-SS3/images/
    ├── 01-03-0001/
    │   ├── 0_W.png
    │   ├── 1_W.png
    │   ├── 2_N1.png
    │   └── ...
    ├── 01-03-0002/
    │   └── ...
    └── ...

Authors:
--------
    Guifeng Deng, Pan Wang, Haiteng Jiang
    Zhejiang University / Wenzhou Medical University

License:
--------
    CC BY-NC 4.0

Version:
--------
    1.0.0 (February 2026)

References:
-----------
    [1] O'Reilly et al. (2014). Montreal Archive of Sleep Studies: an open-access 
        resource for instrument benchmarking and exploratory research. 
        Journal of Sleep Research, 23(6), 628-635.
    [2] Berry et al. (2023). The AASM Manual for the Scoring of Sleep and 
        Associated Events. Version 3.0.
"""

import os
import argparse
import numpy as np
import shutil
from multiprocessing import Pool, cpu_count
from tqdm import tqdm
import mne
from mne.io import read_raw_edf

# Import the PSG rendering module
from psg_renderer import render_psg_from_dict


# =============================================================================
# Configuration
# =============================================================================

# Channel configuration for MASS-SS3 dataset
# Maps target channel names to possible source channel names in EDF files
# MASS-SS3 uses different naming conventions across recordings
CHANNEL_CONFIG = {
    # Frontal EEG (F4 referenced to contralateral mastoid)
    # Used for: K-complex detection, slow-wave activity measurement
    'F4': ('EEG F4-CLE', 'EEG F4-LER'),
    
    # Central EEG (C4 referenced to contralateral mastoid)
    # Used for: Sleep spindle detection
    'C4': ('EEG C4-CLE', 'EEG C4-LER'),
    
    # Occipital EEG (O2 referenced to contralateral mastoid)
    # Used for: Alpha rhythm detection during wakefulness
    'O2': ('EEG O2-CLE', 'EEG O2-LER'),
    
    # Left EOG (E1 referenced to mastoid)
    # Used for: Eye movement detection (slow eye movements, REMs)
    'E1': ('EOG Left Horiz',),
    
    # Right EOG (E2 referenced to mastoid)
    # Used for: Eye movement detection (conjugate movements)
    'E2': ('EOG Right Horiz',),
    
    # Chin EMG (bipolar: Chin1 - Chin2)
    # Used for: Muscle tone assessment (critical for REM identification)
    'Chin': (('EMG Chin1', 'EMG Chin2'),),
}

# Sleep stage mapping from MASS annotation format to numeric codes
STAGE_MAPPING = {
    'Sleep stage W': 0,   # Wakefulness
    'Sleep stage 1': 1,   # NREM Stage 1
    'Sleep stage 2': 2,   # NREM Stage 2
    'Sleep stage 3': 3,   # NREM Stage 3 (slow-wave sleep)
    'Sleep stage 4': 3,   # NREM Stage 4 (merged with Stage 3 per AASM)
    'Sleep stage R': 4,   # REM sleep
}

# Epoch duration in seconds (AASM standard)
EPOCH_DURATION = 30


# =============================================================================
# Utility Functions
# =============================================================================

def find_edf_files(directory, suffix=".edf"):
    """
    Recursively find all files with the specified suffix in a directory.
    
    Parameters
    ----------
    directory : str
        Root directory to search
    suffix : str
        File extension to match (default: ".edf")
    
    Returns
    -------
    list of str
        List of absolute file paths matching the suffix
    """
    matched_files = []
    for dirpath, _, filenames in os.walk(directory):
        for filename in filenames:
            if filename.endswith(suffix):
                matched_files.append(os.path.join(dirpath, filename))
    return matched_files


def get_channel_names(edf_path):
    """
    Get channel names from an EDF file without loading signal data.
    
    This function reads only the header information, making it much faster
    than loading the entire file when only channel names are needed.
    
    Parameters
    ----------
    edf_path : str
        Path to the EDF file
    
    Returns
    -------
    list of str
        List of channel names in the file
    """
    raw = read_raw_edf(edf_path, preload=False, verbose=False)
    return raw.ch_names


# =============================================================================
# Signal Loading Functions
# =============================================================================

def load_psg_signals(sig_path, channel_config):
    """
    Load PSG signals from an EDF file for the configured channels.
    
    This function handles the complexity of MASS-SS3's varying channel naming
    conventions by trying multiple possible channel names for each target
    channel. It also supports differential channel computation for EMG.
    
    Parameters
    ----------
    sig_path : str
        Path to the PSG EDF file (e.g., "01-03-0001 PSG.edf")
    channel_config : dict
        Mapping of target channel names to possible source names.
        Values can be:
        - Tuple of strings: try each as a single channel name
        - Tuple containing a tuple pair: compute differential (ch1 - ch2)
    
    Returns
    -------
    start_time : datetime or None
        Recording start time from EDF header
    sig_dict : dict
        Dictionary mapping channel names to their data:
        {channel_name: {'sample_rate': int, 'data': np.ndarray}}
    
    Notes
    -----
    The function will print warnings for channels that cannot be found,
    but will continue processing available channels.
    """
    # Get list of available channels without loading data
    available_channels = set(get_channel_names(sig_path))
    
    # Build list of channels to actually load
    channels_to_load = set()
    for channel_options in channel_config.values():
        for option in channel_options:
            if isinstance(option, tuple):
                # Differential pair: add both channels if present
                for ch in option:
                    if ch in available_channels:
                        channels_to_load.add(ch)
            else:
                # Single channel name
                if option in available_channels:
                    channels_to_load.add(option)
    
    # Handle case where no required channels are found
    if not channels_to_load:
        raw_header = read_raw_edf(sig_path, preload=False, verbose=False)
        start_time = raw_header.info.get('meas_date')
        if start_time is not None:
            start_time = start_time.replace(tzinfo=None)
        print(f"Warning: No required channels found in {sig_path}")
        print(f"  Available channels: {sorted(list(available_channels))}")
        return start_time, {}
    
    # Load the required channels
    raw = read_raw_edf(
        sig_path, 
        include=sorted(list(channels_to_load)), 
        verbose=False
    )
    loaded_channels = set(raw.ch_names)
    
    # Convert to DataFrame for easier manipulation
    df = raw.to_data_frame()
    data_array = df.to_numpy()  # Shape: (n_samples, n_channels+1) with time column
    
    # Calculate sample rate from time column
    if data_array.shape[0] >= 2:
        sample_rate = round(1 / (data_array[1, 0] - data_array[0, 0]))
    else:
        sample_rate = int(raw.info.get('sfreq') or 256)
    
    # Get recording start time
    start_time = raw.info.get('meas_date')
    if start_time is not None:
        start_time = start_time.replace(tzinfo=None)
    
    # Extract data for each target channel
    sig_dict = {}
    for target_name, channel_options in channel_config.items():
        channel_data = None
        
        for option in channel_options:
            if isinstance(option, tuple) and len(option) == 2:
                # Differential channel: compute ch1 - ch2
                ch1, ch2 = option
                if ch1 in loaded_channels and ch2 in loaded_channels:
                    ch1_idx = raw.ch_names.index(ch1) + 1  # +1 to skip time column
                    ch2_idx = raw.ch_names.index(ch2) + 1
                    channel_data = data_array[:, ch1_idx] - data_array[:, ch2_idx]
                    break
            else:
                # Single channel
                if option in loaded_channels:
                    ch_idx = raw.ch_names.index(option) + 1  # +1 to skip time column
                    channel_data = data_array[:, ch_idx]
                    break
        
        if channel_data is not None:
            sig_dict[target_name] = {
                'sample_rate': sample_rate,
                'data': channel_data
            }
        else:
            print(f"Warning: Could not find channel {target_name} in {sig_path}")
            print(f"  Tried options: {channel_options}")
    
    return start_time, sig_dict


def load_sleep_annotations(ano_path):
    """
    Load sleep stage annotations from a MASS annotation EDF file.
    
    Parameters
    ----------
    ano_path : str
        Path to the annotation EDF file (e.g., "01-03-0001 Base.edf")
    
    Returns
    -------
    stages : np.ndarray
        Array of sleep stage codes (0=W, 1=N1, 2=N2, 3=N3, 4=R, -1=unknown)
    onsets : np.ndarray
        Array of annotation onset times in seconds
    durations : np.ndarray
        Array of annotation durations in seconds
    
    Notes
    -----
    The MASS dataset uses the Rechtschaffen & Kales terminology in annotations
    (stages 1-4 and R), which are mapped to AASM terminology (N1, N2, N3, R)
    where stages 3 and 4 are merged into N3.
    """
    annotations = mne.read_annotations(ano_path)
    
    # Convert stage descriptions to numeric codes
    stages = np.array([
        STAGE_MAPPING.get(desc, -1) 
        for desc in annotations.description
    ])
    
    return stages, annotations.onset, annotations.duration


# =============================================================================
# Signal Alignment Functions
# =============================================================================

def align_signals_with_annotations(sig_dict, stages, onsets, durations):
    """
    Align and segment PSG signals based on sleep stage annotations.
    
    This function ensures that signals are properly aligned with their
    corresponding sleep stage labels by:
    1. Finding valid annotation segments (known sleep stages)
    2. Extracting corresponding signal segments
    3. Ensuring each segment contains whole 30-second epochs
    
    Parameters
    ----------
    sig_dict : dict
        Dictionary of channel signals from load_psg_signals()
    stages : np.ndarray
        Sleep stage codes for each annotation
    onsets : np.ndarray
        Annotation onset times in seconds
    durations : np.ndarray
        Annotation durations in seconds
    
    Returns
    -------
    aligned_sig_dict : dict
        Aligned signal dictionary with same structure as input
    aligned_stages : np.ndarray
        Array of sleep stage codes, one per 30-second epoch
    
    Notes
    -----
    This function handles the common case in PSG data where annotations
    may not perfectly align with epoch boundaries or signal boundaries.
    It conservatively truncates to ensure valid epoch alignment.
    """
    if not sig_dict:
        return sig_dict, np.array([], dtype=np.int32)
    
    # Get sample rate (assumed consistent across all channels in MASS-SS3)
    sample_rate = int(round(next(iter(sig_dict.values()))['sample_rate']))
    samples_per_epoch = EPOCH_DURATION * sample_rate
    
    # Find valid annotations (known sleep stages with positive duration)
    valid_mask = (stages >= 0) & (stages <= 4) & (durations > 0)
    valid_indices = np.where(valid_mask)[0]
    
    if len(valid_indices) == 0:
        return sig_dict, np.array([], dtype=np.int32)
    
    # Build list of valid segments
    # Each segment: (start_sample, num_epochs, stage_code)
    segments = []
    for i in valid_indices:
        start_sample = int(round(onsets[i] * sample_rate))
        num_epochs = int(np.floor(durations[i] / EPOCH_DURATION + 1e-6))
        if num_epochs > 0:
            segments.append((start_sample, num_epochs, int(stages[i])))
    
    if not segments:
        return sig_dict, np.array([], dtype=np.int32)
    
    # Get channel lengths for bounds checking
    channel_lengths = {name: len(ch['data']) for name, ch in sig_dict.items()}
    
    # Validate and adjust segments based on actual data availability
    final_segments = []
    for start, num_epochs, stage in segments:
        # Find minimum available epochs across all channels
        available_epochs = []
        for length in channel_lengths.values():
            if start >= length:
                available_epochs.append(0)
            else:
                max_samples = length - start
                available_epochs.append(max_samples // samples_per_epoch)
        
        final_num_epochs = min(num_epochs, min(available_epochs) if available_epochs else 0)
        if final_num_epochs > 0:
            final_segments.append((start, final_num_epochs, stage))
    
    if not final_segments:
        # Return empty aligned data
        aligned_dict = {
            name: {'sample_rate': sample_rate, 'data': np.array([], dtype=ch['data'].dtype)}
            for name, ch in sig_dict.items()
        }
        return aligned_dict, np.array([], dtype=np.int32)
    
    # Extract and concatenate aligned signal segments
    aligned_dict = {}
    for name, ch in sig_dict.items():
        data = ch['data']
        parts = []
        for start, num_epochs, _ in final_segments:
            end = start + num_epochs * samples_per_epoch
            parts.append(data[start:end])
        
        aligned_dict[name] = {
            'sample_rate': sample_rate,
            'data': np.concatenate(parts) if parts else np.array([], dtype=data.dtype)
        }
    
    # Build aligned stage labels (one per epoch)
    aligned_stages = []
    for _, num_epochs, stage in final_segments:
        aligned_stages.extend([stage] * num_epochs)
    
    return aligned_dict, np.array(aligned_stages, dtype=np.int32)


# =============================================================================
# Processing Functions
# =============================================================================

def process_subject(subject_id, sig_path, ano_path, output_dir, channel_config):
    """
    Process a single subject's PSG recording.
    
    This function orchestrates the complete processing pipeline for one subject:
    1. Load PSG signals
    2. Load sleep annotations
    3. Align signals with annotations
    4. Render each epoch as an image
    
    Parameters
    ----------
    subject_id : str
        Subject identifier (e.g., "01-03-0001")
    sig_path : str
        Path to PSG signal EDF file
    ano_path : str
        Path to annotation EDF file
    output_dir : str
        Base output directory for rendered images
    channel_config : dict
        Channel configuration dictionary
    
    Returns
    -------
    bool
        True if processing succeeded, False otherwise
    """
    try:
        # Load signals and annotations
        _, sig_dict = load_psg_signals(sig_path, channel_config)
        stages, onsets, durations = load_sleep_annotations(ano_path)
        
        # Align signals with annotations
        sig_dict, stages = align_signals_with_annotations(
            sig_dict, stages, onsets, durations
        )
        
        # Check for available channels
        expected_channels = list(channel_config.keys())
        available_channels = [ch for ch in expected_channels if ch in sig_dict]
        
        if not available_channels:
            print(f"[Skip] {subject_id}: No valid channels found")
            return False
        
        # Filter to available channels only
        filtered_sig_dict = {ch: sig_dict[ch] for ch in available_channels}
        
        # Verify consistent sample rates
        sample_rates = {filtered_sig_dict[ch]['sample_rate'] for ch in available_channels}
        if len(sample_rates) > 1:
            print(f"Warning: Inconsistent sample rates in {subject_id}: {sample_rates}")
        
        # Render epochs as images
        rendered_files = render_psg_from_dict(
            sig_dict=filtered_sig_dict,
            stages=stages,
            output_dir=output_dir,
            subject_id=subject_id
        )
        
        return len(rendered_files) > 0
    
    except Exception as e:
        print(f"Error processing {subject_id}: {e}")
        import traceback
        traceback.print_exc()
        return False


def _process_subject_wrapper(args):
    """Wrapper function for multiprocessing Pool."""
    return process_subject(*args)


def run_preprocessing(input_dir, output_dir, num_workers=None, subjects_to_exclude=None):
    """
    Run the preprocessing pipeline on all subjects in the input directory.
    
    Parameters
    ----------
    input_dir : str
        Directory containing MASS-SS3 EDF files
    output_dir : str
        Directory for output rendered images
    num_workers : int, optional
        Number of parallel workers. Default: CPU count
    subjects_to_exclude : list, optional
        List of subject IDs to skip
    
    Returns
    -------
    tuple
        (success_count, total_count) - number of successfully processed subjects
    """
    if num_workers is None:
        num_workers = min(cpu_count(), 64)
    
    if subjects_to_exclude is None:
        subjects_to_exclude = []
    
    # Find all EDF files
    edf_files = find_edf_files(input_dir, ".edf")
    
    # Extract unique subject IDs
    subject_ids = set()
    for f in edf_files:
        basename = os.path.basename(f)
        # MASS naming: "01-03-0001 PSG.edf" -> "01-03-0001"
        subject_id = basename.split(' ')[0]
        if subject_id not in subjects_to_exclude:
            subject_ids.add(subject_id)
    
    # Build processing tasks
    tasks = []
    for subject_id in sorted(subject_ids):
        sig_path = os.path.join(input_dir, f"{subject_id} PSG.edf")
        ano_path = os.path.join(input_dir, f"{subject_id} Base.edf")
        
        if os.path.exists(sig_path) and os.path.exists(ano_path):
            tasks.append((subject_id, sig_path, ano_path, output_dir, CHANNEL_CONFIG))
    
    if not tasks:
        print("No valid subjects found to process!")
        return 0, 0
    
    print(f"Found {len(tasks)} subjects to process")
    print(f"Using {num_workers} parallel workers")
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Process with multiprocessing
    success_count = 0
    with Pool(num_workers) as pool:
        with tqdm(total=len(tasks), desc="Processing subjects") as pbar:
            for result in pool.imap_unordered(_process_subject_wrapper, tasks):
                if result:
                    success_count += 1
                pbar.update(1)
    
    return success_count, len(tasks)


# =============================================================================
# Main Entry Point
# =============================================================================

def main():
    """Main entry point for the preprocessing script."""
    parser = argparse.ArgumentParser(
        description="Preprocess MASS-SS3 PSG data for sleep staging research",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python preprocess_mass.py
  python preprocess_mass.py --input /path/to/edfs --output /path/to/images
  python preprocess_mass.py --workers 8

For more information, see the module docstring or README.md
        """
    )
    
    parser.add_argument(
        '--input', '-i',
        default='data/MASS-SS3/edfs',
        help='Input directory containing MASS-SS3 EDF files (default: data/MASS-SS3/edfs)'
    )
    
    parser.add_argument(
        '--output', '-o', 
        default='data/MASS-SS3/images',
        help='Output directory for rendered images (default: data/MASS-SS3/images)'
    )
    
    parser.add_argument(
        '--workers', '-w',
        type=int,
        default=None,
        help='Number of parallel workers (default: number of CPU cores)'
    )
    
    parser.add_argument(
        '--clean',
        action='store_true',
        help='Remove existing output directory before processing'
    )
    
    args = parser.parse_args()
    
    print("=" * 70)
    print("MASS-SS3 Polysomnography Preprocessing")
    print("=" * 70)
    print(f"Input directory:  {args.input}")
    print(f"Output directory: {args.output}")
    print("=" * 70)
    
    # Clean output directory if requested
    if args.clean and os.path.exists(args.output):
        print(f"Removing existing output directory: {args.output}")
        shutil.rmtree(args.output)
    
    # Run preprocessing
    success, total = run_preprocessing(
        input_dir=args.input,
        output_dir=args.output,
        num_workers=args.workers
    )
    
    # Print summary
    print("\n" + "=" * 70)
    print("Processing Complete")
    print("=" * 70)
    print(f"Successfully processed: {success}/{total} subjects")
    if total > 0:
        print(f"Success rate: {success/total*100:.1f}%")
    print(f"Output directory: {args.output}")


if __name__ == "__main__":
    main()
