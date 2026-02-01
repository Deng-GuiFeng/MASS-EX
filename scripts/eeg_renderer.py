import numpy as np
import matplotlib.pyplot as plt
from scipy import signal
from scipy.interpolate import interp1d
import os


# Global parameter configuration
CONFIG = {
    'image_width': 448,          # Image width (pixels)
    'image_height': 224,          # Image height (pixels)
    'segment_duration': 30,       # Segment duration (seconds)
    'background_color': 'black',  # Background color
    'channel_colors': ['#FFFF00', '#00FF00', '#FF0000', '#00FFFF', '#FF00FF', '#0000FF',
                      '#FFFFFF', '#FFA500', '#FFB6C1', '#90EE90'],  # Channel colors
    'line_width': 0.6,           # Signal line width
    'grid_color': '#404040',     # Grid line color
    'grid_alpha': 0.6,           # Grid line transparency
    'dpi': 100,                  # Image DPI
    'output_dir': 'eeg_renders',  # Output directory
    # Fixed channel amplitude ranges (in microvolts typically)
    'fixed_channel_ranges': {
        'F4': (-50.0, 50.0),
        'C4': (-50.0, 50.0),
        'O2': (-50.0, 50.0),
        'E1': (-50.0, 50.0),
        'E2': (-50.0, 50.0),
        'Chin': (-40.0, 40.0),
    },
}


def pre_process(sig_dict, resample_rate=100, norch=True):
    """
    Pre-process EEG signals: filtering, downsampling, normalization

    Args:
        sig_dict: Signal dictionary containing channel data
        resample_rate: Target resampling rate
        norch: Whether to apply 50Hz notch filtering

    Returns:
        processed_dict: Processed signal dictionary, each channel shaped (EpochN, EpochL)
    """
    # print("Processing EEG signal (filtering, resampling, segmenting)...")

    processed_dict = {}

    for ch_name, ch_data in sig_dict.items():
        sig = ch_data['data']
        sample_rate = ch_data['sample_rate']

        TN = len(sig)

        # Apply filtering based on channel name
        if ch_name in ['F3', 'F4', 'C3', 'C4', 'O1', 'O2', 'E1', 'E2']:
            # 0.3-35Hz bandpass filtering
            try:
                nyquist = sample_rate / 2
                low = 0.3 / nyquist
                high = min(35, nyquist - 1) / nyquist
                if low < high and low > 0 and high < 1:
                    b, a = signal.butter(N=4, Wn=[low, high], btype='bandpass')
                    sig = signal.filtfilt(b, a, sig)
            except Exception as e:
                print(f"Warning: Bandpass filtering failed for {ch_name}: {e}")

        elif ch_name in ['Chin']:
            # 10-100Hz bandpass filtering
            try:
                nyquist = sample_rate / 2
                low = 10 / nyquist
                high = min(100, nyquist - 1) / nyquist
                if low < high and low > 0 and high < 1:
                    b, a = signal.butter(N=4, Wn=[low, high], btype='bandpass')
                    sig = signal.filtfilt(b, a, sig)
            except Exception as e:
                print(f"Warning: Bandpass filtering failed for {ch_name}: {e}")

        else:
            raise ValueError(f"Unknown channel name: {ch_name}")

        # 50Hz notch filtering
        if norch:
            try:
                b_notch, a_notch = signal.iirnotch(w0=50, Q=20, fs=sample_rate)
                sig = signal.filtfilt(b_notch, a_notch, sig)
            except Exception as e:
                print(f"Warning: Notch filtering failed for {ch_name}: {e}")

        # Resampling
        if resample_rate != sample_rate:
            try:
                scaled_TN = round(resample_rate / sample_rate * TN)
                sig_r = interp1d(np.linspace(0, TN - 1, TN), sig, kind='linear')(
                    np.linspace(0, TN - 1, scaled_TN))
            except Exception as e:
                print(f"Warning: Resampling failed for {ch_name}: {e}")
                sig_r = sig
        else:
            sig_r = sig

        # Reshape into 30-second segments
        EpochL = 30 * resample_rate
        EpochN = len(sig_r) // EpochL
        if EpochN > 0:
            sig_r = np.reshape(sig_r[:EpochN * EpochL], (EpochN, EpochL))
            processed_dict[ch_name] = sig_r
        else:
            print(f"Warning: Not enough data for {ch_name} to create 30s segments")

    return processed_dict

def _get_fixed_ranges_for_channels(channel_names):
    """Return fixed amplitude range (min, max) for each channel based on global config."""
    ranges_cfg = CONFIG['fixed_channel_ranges']
    ranges = []
    for name in channel_names:
        # Exact match; use default range if not configured
        r = ranges_cfg[name]
        # Protection: ensure (min, max) order is correct
        if r[0] > r[1]:
            r = (r[1], r[0])
        ranges.append(r)
    return ranges


def render_eeg_segment(segment_data, amplitude_ranges, segment_idx=0, stage_label='W',
                      output_dir=None, channel_names=None):
    """
    Render a single 30-second EEG segment

    Args:
        segment_data: EEG data for a single segment
        amplitude_ranges: Amplitude range for each channel
        segment_idx: Segment index
        stage_label: Sleep stage label
        output_dir: Output directory
        channel_names: List of channel names

    Returns:
        filename: Saved filename
    """
    num_samples, num_channels = segment_data.shape

    if output_dir is None:
        output_dir = CONFIG['output_dir']

    if channel_names is None:
        channel_names = [f'Ch{i+1}' for i in range(num_channels)]

    # Create figure with black background
    fig = plt.figure(figsize=(CONFIG['image_width']/CONFIG['dpi'],
                             CONFIG['image_height']/CONFIG['dpi']),
                     dpi=CONFIG['dpi'])
    fig.patch.set_facecolor(CONFIG['background_color'])

    ax = fig.add_subplot(111)
    ax.set_facecolor(CONFIG['background_color'])

    # Time axis
    time_axis = np.linspace(0, CONFIG['segment_duration'], num_samples)

    # Calculate vertical position for each channel
    channel_spacing = 1.0 / num_channels

    # Plot each channel (using fixed amplitude range)
    for ch in range(num_channels):
        # Get channel color
        color = CONFIG['channel_colors'][ch % len(CONFIG['channel_colors'])]

        # Get channel data and amplitude range
        channel_data = segment_data[:, ch]
        amp_min, amp_max = amplitude_ranges[ch]
        # # Clip to fixed amplitude range
        # channel_data = np.clip(channel_data, amp_min, amp_max)

        # Avoid division by zero
        if amp_max == amp_min:
            amp_range = 1.0
        else:
            amp_range = amp_max - amp_min

        # Normalize data to channel range
        # Each channel occupies channel_spacing vertical space
        channel_center = (num_channels - ch - 0.5) * channel_spacing
        channel_amplitude = channel_spacing * 1.0  # Use 100% of channel space as amplitude range

        # Normalize and map to channel position
        normalized_data = (channel_data - (amp_min + amp_max) / 2) / amp_range
        y_data = channel_center + normalized_data * channel_amplitude

        # Plot signal line
        ax.plot(time_axis, y_data, color=color, linewidth=CONFIG['line_width'],
                antialiased=True)

    # Add vertical time grid lines (one per second)
    for t in range(1, CONFIG['segment_duration']):
        ax.axvline(x=t, color=CONFIG['grid_color'], alpha=CONFIG['grid_alpha'],
                  linewidth=0.5, linestyle='-')

    # Add coarse grid lines every 5 seconds
    for t in range(5, CONFIG['segment_duration'], 5):
        ax.axvline(x=t, color=CONFIG['grid_color'], alpha=CONFIG['grid_alpha'] + 0.2,
                  linewidth=0.8, linestyle='-')

    # Add horizontal channel separator lines
    for ch in range(1, num_channels):
        y_pos = ch * channel_spacing
        ax.axhline(y=y_pos, color=CONFIG['grid_color'], alpha=CONFIG['grid_alpha'] + 0.2,
                  linewidth=0.8, linestyle='-')

    # Set axis range
    ax.set_xlim(0, CONFIG['segment_duration'])
    ax.set_ylim(0, 1)

    # Remove all axis decorations for compact display
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)

    # Compact layout, remove all margins
    plt.subplots_adjust(left=0, right=1, top=1, bottom=0, hspace=0, wspace=0)

    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)

    # Save image
    filename = os.path.join(output_dir, f'{segment_idx}_{stage_label}.png')
    plt.savefig(filename, facecolor=CONFIG['background_color'],
                bbox_inches='tight', pad_inches=0, dpi=CONFIG['dpi'])
    plt.close()

    return filename


def render_eeg_from_dict(sig_dict, ano_stages, output_dir, sub_id):
    """
    Render EEG images from dictionary format

    Args:
        sig_dict: Signal dictionary containing channel data
        ano_stages: Sleep stage annotation array
        output_dir: Output directory
        sub_id: Subject ID

    Returns:
        rendered_files: List of rendered files
    """
    # Sleep stage mapping
    stage_mapping = {0: 'W', 1: 'N1', 2: 'N2', 3: 'N3', 4: 'R'}

    # Pre-process EEG signals
    processed_dict = pre_process(sig_dict, resample_rate=100, norch=True)

    if not processed_dict:
        print(f"[Skip] {sub_id}: No processed channels available.")
        return []

    # Get channel names and data
    channel_names = list(processed_dict.keys())
    num_channels = len(channel_names)

    # Get number of segments (all channels should have same segment count)
    num_segments = processed_dict[channel_names[0]].shape[0]
    segment_length = processed_dict[channel_names[0]].shape[1]

    # Check annotation length matches
    if len(ano_stages) < num_segments:
        print(f"Warning: Annotation length ({len(ano_stages)}) < number of segments ({num_segments})")
        num_segments = len(ano_stages)

    # Organize data as (num_segments, segment_length, num_channels)
    all_segments = np.zeros((num_segments, segment_length, num_channels))
    for ch_idx, ch_name in enumerate(channel_names):
        all_segments[:, :, ch_idx] = processed_dict[ch_name][:num_segments]

    # Use fixed channel amplitude ranges (no longer dynamically adjusted by data)
    amplitude_ranges = _get_fixed_ranges_for_channels(channel_names)

    # Create output directory
    subject_output_dir = os.path.join(output_dir, sub_id)
    os.makedirs(subject_output_dir, exist_ok=True)

    # Render each segment
    # print(f"Rendering {num_segments} segments for {sub_id}...")
    rendered_files = []

    for i in range(num_segments):
        segment_data = all_segments[i]  # (segment_length, num_channels)
        stage_id = ano_stages[i]
        stage_label = stage_mapping.get(stage_id, '?')

        try:
            filename = render_eeg_segment(
                segment_data=segment_data,
                amplitude_ranges=amplitude_ranges,
                segment_idx=i,
                stage_label=stage_label,
                output_dir=subject_output_dir,
                channel_names=channel_names
            )
            rendered_files.append(filename)

            # if (i + 1) % 50 == 0:  # Print progress every 50 segments
            #     print(f"  Rendered {i+1}/{num_segments} segments")

        except Exception as e:
            print(f"Error rendering segment {i}: {e}")
            continue

    # print(f"Completed rendering {len(rendered_files)}/{num_segments} segments for {sub_id}")
    return rendered_files
