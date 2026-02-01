import os
import numpy as np
import matplotlib.pyplot as plt
from tqdm import tqdm


def render_eeg_segment(epoch_data, output_path, epoch_samps=6720, dpi=32):
    """
    Renders a single 30-second EEG epoch to a PNG image.

    Args:
        epoch_data (dict): A dictionary where keys are channel names and values are 1D numpy arrays of signal data for the epoch.
        output_path (str): The path to save the output PNG file.
        epoch_samps (int): The number of samples in a 30-second epoch (e.g., 224 * 30 = 6720 for a target width of 224px at 30s).
        dpi (int): The resolution of the output image.
    """
    num_channels = len(epoch_data)
    if num_channels == 0:
        return

    # Create figure and axes
    fig, axes = plt.subplots(num_channels, 1, figsize=(epoch_samps / dpi, num_channels * 36 / dpi), dpi=dpi)
    if num_channels == 1:
        axes = [axes]

    fig.subplots_adjust(left=0, right=1, top=1, bottom=0, hspace=0)

    colors = ["yellow", "lime", "red", "cyan", "magenta", "blue"]

    for i, (ch_name, ch_data) in enumerate(epoch_data.items()):
        ax = axes[i]
        ax.set_facecolor("black")
        ax.plot(ch_data, color=colors[i % len(colors)], linewidth=0.5)
        ax.axis("off")

        # Normalize Y-axis to fill the vertical space
        min_val, max_val = np.min(ch_data), np.max(ch_data)
        if max_val > min_val:
            ax.set_ylim(min_val, max_val)
        else:
            ax.set_ylim(min_val - 1, max_val + 1) # Avoid zero-range error

    plt.savefig(output_path, dpi=dpi, format="png", bbox_inches="tight", pad_inches=0)
    plt.close(fig)


def render_eeg_from_dict(sig_dict, ano_stages, output_dir, sub_id):
    """
    Processes a dictionary of EEG signals and renders each 30-second epoch.

    Args:
        sig_dict (dict): Dictionary of signals, where keys are channel names.
        ano_stages (np.ndarray): Array of sleep stage annotations.
        output_dir (str): The root directory to save the rendered images.
        sub_id (str): The subject ID.

    Returns:
        list: A list of paths to the rendered files.
    """
    if not sig_dict:
        return []

    # Get sample rate from the first channel
    first_ch = next(iter(sig_dict))
    sr = sig_dict[first_ch]["sample_rate"]
    epoch_samps = 30 * sr

    # Determine the total number of epochs from the shortest channel
    num_epochs = min(len(ch["data"]) for ch in sig_dict.values()) // epoch_samps

    if num_epochs != len(ano_stages):
        print(f"Warning: Mismatch between number of epochs in signals ({num_epochs}) and annotations ({len(ano_stages)}). Truncating to the minimum.")
        num_epochs = min(num_epochs, len(ano_stages))

    rendered_files = []
    stage_map = {0: "W", 1: "N1", 2: "N2", 3: "N3", 4: "R"}

    for i in tqdm(range(num_epochs), desc=f"Rendering {sub_id}", leave=False):
        stage_code = ano_stages[i]
        if stage_code not in stage_map:
            continue

        stage_name = stage_map[stage_code]
        
        # Prepare data for the current epoch
        epoch_data = {}
        for ch_name, ch_info in sig_dict.items():
            start = i * epoch_samps
            end = start + epoch_samps
            epoch_data[ch_name] = ch_info["data"][start:end]

        # Define output path
        filename = f"{sub_id}#{i}_{stage_name}.png"
        file_path = os.path.join(output_dir, filename)

        # Render the segment
        render_eeg_segment(epoch_data, file_path)
        rendered_files.append(file_path)

    return rendered_files
