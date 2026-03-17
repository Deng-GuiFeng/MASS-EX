#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
psg_renderer.py - Polysomnography Signal Rendering Module

This module provides functions to render polysomnography (PSG) signals as 
standardized images for vision-based sleep staging research. Each 30-second 
epoch is rendered as a single image with consistent visual parameters.

Description:
------------
The renderer converts multi-channel PSG signals into visual representations 
suitable for:
- Training vision-language models (VLMs) for sleep staging
- Visual inspection and annotation by sleep technologists
- Documentation and publication figures

The rendering follows conventions designed to mimic the visual appearance
of clinical PSG viewing software while optimizing for machine learning tasks.

Rendering Specifications:
------------------------
- Image size: 448 × 224 pixels
- Epoch duration: 30 seconds
- Background: Black (#000000)
- Time grid: 1-second minor lines, 5-second major lines
- Channel colors: Distinct colors for each channel type

Channel Layout (top to bottom):
1. F4-M1 (Yellow)  - Frontal EEG
2. C4-M1 (Green)   - Central EEG  
3. O2-M1 (Red)     - Occipital EEG
4. LOC (Cyan)      - Left EOG
5. ROC (Magenta)   - Right EOG
6. Chin EMG (Blue) - Muscle activity

Signal Processing:
-----------------
Before rendering, signals undergo:
1. Bandpass filtering (EEG/EOG: 0.3-35 Hz, EMG: 10-100 Hz)
2. 50 Hz notch filtering (power line noise removal)
3. Resampling to 100 Hz
4. Fixed amplitude scaling per channel type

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
"""

import os
import numpy as np
import matplotlib.pyplot as plt
from scipy import signal
from scipy.interpolate import interp1d


# =============================================================================
# Configuration
# =============================================================================

# Rendering configuration
RENDER_CONFIG = {
    # Image dimensions
    'image_width': 448,           # pixels
    'image_height': 224,          # pixels
    'dpi': 100,                   # dots per inch
    
    # Epoch parameters
    'epoch_duration': 30,         # seconds
    'target_sample_rate': 100,    # Hz (after resampling)
    
    # Visual style
    'background_color': 'black',
    'grid_color': '#404040',
    'grid_alpha': 0.6,
    'grid_alpha_major': 0.8,
    'line_width': 0.6,
    
    # Channel colors (in display order from top to bottom)
    # Colors chosen for visual distinction on dark background
    'channel_colors': {
        'F4': '#FFFF00',    # Yellow - frontal EEG
        'C4': '#00FF00',    # Green - central EEG
        'O2': '#FF0000',    # Red - occipital EEG
        'LOC': '#00FFFF',   # Cyan - left EOG
        'ROC': '#FF00FF',   # Magenta - right EOG
        'Chin': '#0000FF',  # Blue - chin EMG
    },
    
    # Amplitude ranges (microvolts) - fixed for consistency
    # These ranges are based on typical PSG signal amplitudes
    'amplitude_ranges': {
        'F4': (-50.0, 50.0),
        'C4': (-50.0, 50.0),
        'O2': (-50.0, 50.0),
        'LOC': (-50.0, 50.0),
        'ROC': (-50.0, 50.0),
        'Chin': (-40.0, 40.0),
    },
}

# Filter configuration
FILTER_CONFIG = {
    # EEG and EOG channels: 0.3-35 Hz bandpass
    'eeg_eog': {
        'low_freq': 0.3,
        'high_freq': 35.0,
        'filter_order': 4,
    },
    # EMG channels: 10-100 Hz bandpass
    'emg': {
        'low_freq': 10.0,
        'high_freq': 100.0,
        'filter_order': 4,
    },
    # 50 Hz notch filter for power line noise
    'notch': {
        'freq': 50.0,
        'quality_factor': 20,
    },
}

# Sleep stage code to label mapping
STAGE_LABELS = {
    0: 'W',    # Wakefulness
    1: 'N1',   # NREM Stage 1
    2: 'N2',   # NREM Stage 2
    3: 'N3',   # NREM Stage 3
    4: 'R',    # REM
}


# =============================================================================
# Signal Processing Functions
# =============================================================================

def apply_bandpass_filter(signal_data, sample_rate, low_freq, high_freq, order=4):
    """
    Apply a Butterworth bandpass filter to the signal.
    
    Parameters
    ----------
    signal_data : np.ndarray
        Input signal (1D array)
    sample_rate : float
        Signal sampling rate in Hz
    low_freq : float
        Low cutoff frequency in Hz
    high_freq : float
        High cutoff frequency in Hz
    order : int
        Filter order (default: 4)
    
    Returns
    -------
    np.ndarray
        Filtered signal
    
    Notes
    -----
    Uses scipy.signal.filtfilt for zero-phase filtering to avoid
    phase distortion which could affect waveform morphology.
    """
    nyquist = sample_rate / 2
    
    # Ensure frequencies are within valid range
    low = max(low_freq / nyquist, 0.001)
    high = min(high_freq / nyquist, 0.999)
    
    if low >= high:
        return signal_data
    
    try:
        b, a = signal.butter(order, [low, high], btype='bandpass')
        return signal.filtfilt(b, a, signal_data)
    except Exception as e:
        print(f"Warning: Bandpass filter failed: {e}")
        return signal_data


def apply_notch_filter(signal_data, sample_rate, notch_freq=50.0, quality_factor=20):
    """
    Apply a notch filter to remove power line interference.
    
    Parameters
    ----------
    signal_data : np.ndarray
        Input signal (1D array)
    sample_rate : float
        Signal sampling rate in Hz
    notch_freq : float
        Frequency to notch out (default: 50 Hz for European power lines)
    quality_factor : float
        Quality factor of the notch filter (default: 20)
    
    Returns
    -------
    np.ndarray
        Filtered signal with power line interference removed
    """
    try:
        b, a = signal.iirnotch(notch_freq, quality_factor, sample_rate)
        return signal.filtfilt(b, a, signal_data)
    except Exception as e:
        print(f"Warning: Notch filter failed: {e}")
        return signal_data


def resample_signal(signal_data, original_rate, target_rate):
    """
    Resample signal to a target sampling rate using linear interpolation.
    
    Parameters
    ----------
    signal_data : np.ndarray
        Input signal (1D array)
    original_rate : float
        Original sampling rate in Hz
    target_rate : float
        Target sampling rate in Hz
    
    Returns
    -------
    np.ndarray
        Resampled signal
    """
    if abs(original_rate - target_rate) < 0.1:
        return signal_data
    
    n_original = len(signal_data)
    n_target = int(round(target_rate / original_rate * n_original))
    
    try:
        x_original = np.linspace(0, n_original - 1, n_original)
        x_target = np.linspace(0, n_original - 1, n_target)
        interpolator = interp1d(x_original, signal_data, kind='linear')
        return interpolator(x_target)
    except Exception as e:
        print(f"Warning: Resampling failed: {e}")
        return signal_data


def preprocess_channel(channel_data, sample_rate, channel_name, target_rate=100):
    """
    Preprocess a single channel: filter, resample, and segment into epochs.
    
    Parameters
    ----------
    channel_data : np.ndarray
        Raw channel data (1D array)
    sample_rate : float
        Original sampling rate in Hz
    channel_name : str
        Channel name (used to select appropriate filter settings)
    target_rate : float
        Target sampling rate after resampling (default: 100 Hz)
    
    Returns
    -------
    np.ndarray or None
        Preprocessed data shaped as (n_epochs, samples_per_epoch),
        or None if preprocessing fails
    
    Notes
    -----
    The function applies different filter settings based on channel type:
    - EEG/EOG channels: 0.3-35 Hz bandpass
    - EMG channels: 10-100 Hz bandpass
    All channels receive 50 Hz notch filtering.
    """
    data = channel_data.copy()
    
    # Select filter configuration based on channel type
    if channel_name in ['F4', 'C4', 'O2', 'LOC', 'ROC']:
        # EEG and EOG channels
        filter_cfg = FILTER_CONFIG['eeg_eog']
    elif channel_name == 'Chin':
        # EMG channel
        filter_cfg = FILTER_CONFIG['emg']
    else:
        raise ValueError(f"Unknown channel name: {channel_name}")
    
    # Apply bandpass filter
    data = apply_bandpass_filter(
        data, sample_rate,
        filter_cfg['low_freq'],
        filter_cfg['high_freq'],
        filter_cfg['filter_order']
    )
    
    # Apply notch filter for power line noise
    notch_cfg = FILTER_CONFIG['notch']
    data = apply_notch_filter(
        data, sample_rate,
        notch_cfg['freq'],
        notch_cfg['quality_factor']
    )
    
    # Resample to target rate
    if sample_rate != target_rate:
        data = resample_signal(data, sample_rate, target_rate)
    
    # Segment into epochs
    epoch_duration = RENDER_CONFIG['epoch_duration']
    samples_per_epoch = epoch_duration * target_rate
    n_epochs = len(data) // samples_per_epoch
    
    if n_epochs == 0:
        print(f"Warning: Not enough data for {channel_name} to create epochs")
        return None
    
    # Reshape to (n_epochs, samples_per_epoch)
    data = data[:n_epochs * samples_per_epoch]
    return data.reshape(n_epochs, samples_per_epoch)


def preprocess_signals(sig_dict, target_rate=100):
    """
    Preprocess all channels in a signal dictionary.
    
    Parameters
    ----------
    sig_dict : dict
        Dictionary mapping channel names to their data:
        {channel_name: {'sample_rate': int, 'data': np.ndarray}}
    target_rate : float
        Target sampling rate (default: 100 Hz)
    
    Returns
    -------
    dict
        Dictionary mapping channel names to preprocessed epoch arrays:
        {channel_name: np.ndarray with shape (n_epochs, samples_per_epoch)}
    """
    processed = {}
    
    for channel_name, channel_info in sig_dict.items():
        sample_rate = channel_info['sample_rate']
        data = channel_info['data']
        
        processed_data = preprocess_channel(
            data, sample_rate, channel_name, target_rate
        )
        
        if processed_data is not None:
            processed[channel_name] = processed_data
    
    return processed


# =============================================================================
# Rendering Functions
# =============================================================================

def render_epoch(epoch_data, channel_names, epoch_index, stage_label, output_path):
    """
    Render a single 30-second epoch as an image.
    
    Parameters
    ----------
    epoch_data : np.ndarray
        Signal data for one epoch, shape (samples_per_epoch, n_channels)
    channel_names : list of str
        Names of channels in column order
    epoch_index : int
        Index of this epoch in the recording
    stage_label : str
        Sleep stage label ('W', 'N1', 'N2', 'N3', or 'R')
    output_path : str
        Full path for the output image file
    
    Returns
    -------
    str
        Path to the saved image file
    
    Notes
    -----
    The rendered image has:
    - Black background for optimal contrast
    - Each channel in a separate horizontal band
    - Vertical grid lines at 1-second intervals (emphasized at 5 seconds)
    - Horizontal lines separating channels
    - No axis labels or ticks (clean visual for ML input)
    """
    cfg = RENDER_CONFIG
    n_samples, n_channels = epoch_data.shape
    
    # Create figure with black background
    fig_width = cfg['image_width'] / cfg['dpi']
    fig_height = cfg['image_height'] / cfg['dpi']
    
    fig = plt.figure(figsize=(fig_width, fig_height), dpi=cfg['dpi'])
    fig.patch.set_facecolor(cfg['background_color'])
    
    ax = fig.add_subplot(111)
    ax.set_facecolor(cfg['background_color'])
    
    # Time axis
    time_axis = np.linspace(0, cfg['epoch_duration'], n_samples)
    
    # Calculate channel spacing (equal vertical space for each channel)
    channel_spacing = 1.0 / n_channels
    
    # Render each channel
    for ch_idx, ch_name in enumerate(channel_names):
        # Get channel color
        color = cfg['channel_colors'].get(ch_name, '#FFFFFF')
        
        # Get amplitude range for normalization
        amp_min, amp_max = cfg['amplitude_ranges'].get(ch_name, (-50, 50))
        amp_range = amp_max - amp_min
        if amp_range == 0:
            amp_range = 1.0
        
        # Get channel data
        channel_data = epoch_data[:, ch_idx]
        
        # Normalize to [0, 1] within channel's amplitude range
        normalized = (channel_data - (amp_min + amp_max) / 2) / amp_range
        
        # Map to vertical position (channels ordered top to bottom)
        channel_center = (n_channels - ch_idx - 0.5) * channel_spacing
        y_data = channel_center + normalized * channel_spacing
        
        # Plot
        ax.plot(time_axis, y_data, color=color, linewidth=cfg['line_width'],
                antialiased=True)
    
    # Add vertical grid lines (1-second intervals)
    for t in range(1, cfg['epoch_duration']):
        alpha = cfg['grid_alpha_major'] if t % 5 == 0 else cfg['grid_alpha']
        width = 0.8 if t % 5 == 0 else 0.5
        ax.axvline(x=t, color=cfg['grid_color'], alpha=alpha,
                  linewidth=width, linestyle='-')
    
    # Add horizontal channel separator lines
    for ch in range(1, n_channels):
        y_pos = ch * channel_spacing
        ax.axhline(y=y_pos, color=cfg['grid_color'], alpha=cfg['grid_alpha_major'],
                  linewidth=0.8, linestyle='-')
    
    # Set axis limits
    ax.set_xlim(0, cfg['epoch_duration'])
    ax.set_ylim(0, 1)
    
    # Remove all axis decorations
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    
    # Tight layout
    plt.subplots_adjust(left=0, right=1, top=1, bottom=0, hspace=0, wspace=0)
    
    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Save image
    plt.savefig(output_path, facecolor=cfg['background_color'],
                bbox_inches='tight', pad_inches=0, dpi=cfg['dpi'])
    plt.close(fig)
    
    return output_path


def render_psg_from_dict(sig_dict, stages, output_dir, subject_id):
    """
    Render all epochs from a signal dictionary as images.
    
    This is the main entry point for rendering a complete PSG recording.
    
    Parameters
    ----------
    sig_dict : dict
        Dictionary mapping channel names to their data:
        {channel_name: {'sample_rate': int, 'data': np.ndarray}}
    stages : np.ndarray
        Array of sleep stage codes (0=W, 1=N1, 2=N2, 3=N3, 4=R)
    output_dir : str
        Base output directory
    subject_id : str
        Subject identifier for organizing output
    
    Returns
    -------
    list of str
        List of paths to rendered image files
    
    Example
    -------
    >>> rendered = render_psg_from_dict(sig_dict, stages, "output", "01-03-0001")
    >>> print(f"Rendered {len(rendered)} epochs")
    """
    # Preprocess all channels
    processed = preprocess_signals(sig_dict, RENDER_CONFIG['target_sample_rate'])
    
    if not processed:
        print(f"[Skip] {subject_id}: No processed channels available")
        return []
    
    # Get channel names (in consistent order)
    channel_order = ['F4', 'C4', 'O2', 'LOC', 'ROC', 'Chin']
    channel_names = [ch for ch in channel_order if ch in processed]
    n_channels = len(channel_names)
    
    # Get number of epochs (should be same for all channels)
    n_epochs = processed[channel_names[0]].shape[0]
    samples_per_epoch = processed[channel_names[0]].shape[1]
    
    # Verify annotation length
    if len(stages) < n_epochs:
        print(f"Warning: Fewer annotations ({len(stages)}) than epochs ({n_epochs})")
        n_epochs = len(stages)
    
    # Combine channels into single array
    all_data = np.zeros((n_epochs, samples_per_epoch, n_channels))
    for ch_idx, ch_name in enumerate(channel_names):
        all_data[:, :, ch_idx] = processed[ch_name][:n_epochs]
    
    # Create output directory for this subject
    subject_output_dir = os.path.join(output_dir, subject_id)
    os.makedirs(subject_output_dir, exist_ok=True)
    
    # Render each epoch
    rendered_files = []
    for epoch_idx in range(n_epochs):
        stage_code = stages[epoch_idx]
        stage_label = STAGE_LABELS.get(stage_code, '?')
        
        # Output filename: {epoch_index}_{stage}.png
        filename = f"{epoch_idx}_{stage_label}.png"
        output_path = os.path.join(subject_output_dir, filename)
        
        try:
            render_epoch(
                epoch_data=all_data[epoch_idx],
                channel_names=channel_names,
                epoch_index=epoch_idx,
                stage_label=stage_label,
                output_path=output_path
            )
            rendered_files.append(output_path)
        except Exception as e:
            print(f"Error rendering epoch {epoch_idx}: {e}")
            continue
    
    return rendered_files


# =============================================================================
# Standalone Usage
# =============================================================================

if __name__ == "__main__":
    print("PSG Renderer Module")
    print("=" * 50)
    print("This module is designed to be imported by preprocess_mass.py")
    print("For standalone usage, import the render_psg_from_dict function.")
    print()
    print("Example:")
    print("  from psg_renderer import render_psg_from_dict")
    print("  rendered = render_psg_from_dict(sig_dict, stages, 'output', 'subject_01')")
