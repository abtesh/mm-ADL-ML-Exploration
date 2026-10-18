#!/usr/bin/env python3
"""
align_video_labels_to_radar_home.py

Transfer activity labels annotated on the RGB video to the mmWave radar
point cloud data of the mm-ADL-Home dataset.

The annotation was originally performed on the RGB video, which is not part of
the public release. Each participant-room folder contains one continuous
recording; the files used by this script are:

    frame_labels.csv  - columns: Frame, Label
                        Each row marks the video frame at which a new label
                        starts. Special labels:
                          START  : segment before the activity sequence starts; discarded
                          DELETE : segment is discarded
                          END    : this frame and everything after it is discarded
    timestamps.csv    - columns: Frame, Timestamp
                        Unix timestamp of every video frame.
    point_cloud.csv   - columns: Frame Number, X, Y, Z, velocity, snr, elevation,
                        azimuth, rangeVal, timestamp, target_id
                        Radar point cloud, one row per point.

location_annotations.csv and the floor-plan image are not used by this script.

Each radar point is assigned the label of the video segment whose time
interval [start_time, end_time) contains the point's timestamp. Points that
fall outside every labeled segment, inside a START or DELETE segment, or after
END are dropped. All remaining points are kept, including points that the
radar tracker did not associate with a target (target_id 253-255).

Labels are written as the raw labels used in frame_labels.csv (e.g.
"Transition-Stand-to-Sit"). The mapping from raw labels to class IDs and
display names is given in metadata/label_taxonomy.csv; if that file is
present, labels that are not listed in it are reported as warnings.

Expected dataset layout (<DATASET_ROOT> is the release folder, e.g. mm-ADL-Home-v1.0):

    <DATASET_ROOT>/recordings/room-XX/sub-X/
        frame_labels.csv
        timestamps.csv
        point_cloud.csv
    <DATASET_ROOT>/metadata/label_taxonomy.csv

Output (the source files are never modified):

    <DATASET_ROOT>/derived/camera_to_radar_labels/room-XX/sub-X/
        point_cloud_labeled.csv

Usage:
    python align_video_labels_to_radar_home.py --dataset-root /path/to/mm-ADL-Home-v1.0 \
        --room room-01 --subject sub-A
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

# -----------------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------------
# Sub-folders and files inside the release root, following the published dataset structure.
RECORDINGS_DIR = "recordings"
TAXONOMY_FILE = Path("metadata") / "label_taxonomy.csv"
OUTPUT_DIR = Path("derived") / "camera_to_radar_labels"
OUTPUT_FILENAME = "point_cloud_labeled.csv"

LABEL_FILENAME = "frame_labels.csv"
TIMESTAMP_FILENAME = "timestamps.csv"
RADAR_FILENAME = "point_cloud.csv"

# Special labels used in frame_labels.csv.
LABEL_START = "START"
LABEL_DELETE = "DELETE"
LABEL_END = "END"
DISCARDED_LABELS = {LABEL_START, LABEL_DELETE}


def get_recording_dir(dataset_root, room, subject):
    """Return the folder of one participant-room recording, e.g.
    <dataset_root>/recordings/room-01/sub-A
    """
    return Path(dataset_root) / RECORDINGS_DIR / room / subject


def get_default_output_path(dataset_root, room, subject):
    """Return the default output CSV path, e.g.
    <dataset_root>/derived/camera_to_radar_labels/room-01/sub-A/point_cloud_labeled.csv
    """
    return Path(dataset_root) / OUTPUT_DIR / room / subject / OUTPUT_FILENAME


def read_csv_checked(path, required_columns):
    """Read a CSV file and make sure the required columns are present."""
    if not path.is_file():
        raise FileNotFoundError(f"Required input file not found: {path}")
    data = pd.read_csv(path)
    missing = [col for col in required_columns if col not in data.columns]
    if missing:
        raise ValueError(f"{path} is missing required column(s): {', '.join(missing)}")
    return data


def load_video_timestamps(path):
    """Load timestamps.csv as a dict {video frame index: timestamp}.

    Rows that are not numeric (e.g. a header line repeated inside the data)
    are removed.
    """
    timestamps_df = read_csv_checked(path, ["Frame", "Timestamp"])
    timestamps_df["Frame"] = pd.to_numeric(timestamps_df["Frame"], errors="coerce")
    timestamps_df["Timestamp"] = pd.to_numeric(timestamps_df["Timestamp"], errors="coerce")

    invalid = timestamps_df["Frame"].isna() | timestamps_df["Timestamp"].isna()
    if invalid.any():
        print(f"Warning: removed {invalid.sum()} non-numeric row(s) from {path.name}.")
        timestamps_df = timestamps_df[~invalid]

    timestamps_df["Frame"] = timestamps_df["Frame"].astype(int)
    if timestamps_df["Frame"].duplicated().any():
        raise ValueError(f"{path} contains duplicate video frame indices.")

    return timestamps_df.set_index("Frame")["Timestamp"].to_dict()


def load_known_labels(dataset_root):
    """Return the set of raw labels listed in label_taxonomy.csv, or None if absent."""
    taxonomy_path = Path(dataset_root) / TAXONOMY_FILE
    if not taxonomy_path.is_file():
        print(f"Note: {taxonomy_path} not found; label names are not checked.")
        return None
    taxonomy = read_csv_checked(taxonomy_path, ["raw_label"])
    return set(taxonomy["raw_label"].astype(str))


def build_label_intervals(frame_labels_df, video_ts_dict):
    """Convert per-frame label boundaries into time intervals.

    Consecutive rows (frame_i, label_i) and (frame_{i+1}, label_{i+1}) form the
    interval [ts(frame_i), ts(frame_{i+1})) carrying label_i. If the last row is
    not END, its label extends until the end of the recording.

    Returns:
        DataFrame with columns start_time, end_time, Label, sorted by start_time.
    """
    rows = list(frame_labels_df[["Frame", "Label"]].itertuples(index=False, name=None))
    intervals = []

    for i, (start_frame, label) in enumerate(rows):
        label = str(label).strip()

        # END: this frame and all following frames are discarded.
        if label == LABEL_END:
            break

        if i + 1 < len(rows):
            next_frame = rows[i + 1][0]
        else:
            next_frame = None  # last row: open-ended interval

        # Skip segments whose boundary frames have no timestamp.
        if start_frame not in video_ts_dict or (
            next_frame is not None and next_frame not in video_ts_dict
        ):
            print(f"Warning: skipped segment starting at video frame {start_frame} "
                  "(boundary frame has no timestamp).")
            continue

        intervals.append({
            "start_time": video_ts_dict[start_frame],
            "end_time": video_ts_dict[next_frame] if next_frame is not None else np.inf,
            "Label": label,
        })

    if not intervals:
        raise ValueError("No valid label intervals could be built from frame_labels.csv.")

    intervals_df = pd.DataFrame(intervals).sort_values("start_time").reset_index(drop=True)

    # Each interval must have positive length and must not overlap the next one.
    if (intervals_df["end_time"] <= intervals_df["start_time"]).any():
        raise ValueError("frame_labels.csv contains segments of zero or negative duration; "
                         "check that the Frame column is increasing.")
    if (intervals_df["end_time"].iloc[:-1].to_numpy()
            > intervals_df["start_time"].iloc[1:].to_numpy()).any():
        raise ValueError("Label segments overlap; check that the Frame column is increasing.")

    return intervals_df


def assign_labels(radar_data_df, intervals_df):
    """Give each radar point the label of the interval containing its timestamp.

    Points outside every interval, or in a START/DELETE segment, are dropped.
    The original row order and column types of the radar data are preserved.
    """
    radar_ts = radar_data_df[["timestamp"]].copy()
    radar_ts["_row"] = np.arange(len(radar_ts))
    radar_ts = radar_ts.sort_values("timestamp")

    # For every point, find the last interval that starts at or before its timestamp.
    matched = pd.merge_asof(radar_ts, intervals_df, left_on="timestamp",
                            right_on="start_time", direction="backward")

    # Keep the point only if it is also before the end of that interval
    # and the interval is not a discarded segment.
    keep = (
        matched["Label"].notna()
        & (matched["timestamp"] < matched["end_time"])
        & ~matched["Label"].isin(DISCARDED_LABELS)
    )
    matched = matched.loc[keep, ["_row", "Label"]].sort_values("_row")

    labeled = radar_data_df.iloc[matched["_row"].to_numpy()].copy()
    labeled["Label"] = matched["Label"].to_numpy()
    return labeled


def label_radar_data(recording_dir, output_path, known_labels=None):
    """Label the radar point cloud of one recording and save it as a CSV file."""
    recording_dir = Path(recording_dir)
    output_path = Path(output_path)

    print(f"Input recording folder : {recording_dir}")
    print(f"Output file            : {output_path}")

    # 1. Load CSV files.
    frame_labels_df = read_csv_checked(recording_dir / LABEL_FILENAME, ["Frame", "Label"])
    video_ts_dict = load_video_timestamps(recording_dir / TIMESTAMP_FILENAME)
    radar_data_df = read_csv_checked(recording_dir / RADAR_FILENAME, ["timestamp"])
    radar_data_df["timestamp"] = pd.to_numeric(radar_data_df["timestamp"], errors="raise")

    # 2. Report labels that are neither special labels nor listed in the taxonomy.
    if known_labels is not None:
        special = DISCARDED_LABELS | {LABEL_END}
        used = set(frame_labels_df["Label"].astype(str).str.strip())
        unknown = sorted(used - known_labels - special)
        if unknown:
            print(f"Warning: labels not listed in label_taxonomy.csv: {unknown}")

    # 3. Build labeled time intervals from the video annotation.
    intervals_df = build_label_intervals(frame_labels_df, video_ts_dict)

    # 4. Assign a label to every radar point.
    result_df = assign_labels(radar_data_df, intervals_df)

    # 5. Save the result.
    output_path.parent.mkdir(parents=True, exist_ok=True)
    result_df.to_csv(output_path, index=False)
    print(f"Saved {len(result_df)} of {len(radar_data_df)} radar points with labels.")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Transfer video-based activity labels to radar point cloud data (mm-ADL-Home dataset)."
    )
    parser.add_argument("--dataset-root", required=True,
                        help="Path to the mm-ADL-Home release folder containing recordings/, "
                             "e.g. /path/to/mm-ADL-Home-v1.0")
    parser.add_argument("--room", default="room-01", help="Room ID, e.g. room-01")
    parser.add_argument("--subject", default="sub-A", help="Subject ID, e.g. sub-A")
    parser.add_argument("--output", default=None,
                        help="Output CSV path (default: <dataset-root>/derived/camera_to_radar_labels/"
                             "<room>/<subject>/point_cloud_labeled.csv)")
    return parser.parse_args()


def main():
    args = parse_args()

    recording_dir = get_recording_dir(args.dataset_root, args.room, args.subject)
    output_path = args.output or get_default_output_path(args.dataset_root, args.room, args.subject)
    known_labels = load_known_labels(args.dataset_root)

    label_radar_data(recording_dir, output_path, known_labels)


if __name__ == "__main__":
    main()
