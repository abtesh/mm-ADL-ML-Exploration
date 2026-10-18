#!/usr/bin/env python3
"""
visualize_labeled_radar_pointcloud_home.py

Animate the labeled mmWave radar point cloud of one mm-ADL-Home recording,
frame by frame, in 3D.

This script reads the labeled radar file produced by
``align_video_labels_to_radar_home.py``, so run that script first.

Expected input (<DATASET_ROOT> is the release folder, e.g. mm-ADL-Home-v1.0):

    <DATASET_ROOT>/derived/camera_to_radar_labels/room-XX/sub-X/
        point_cloud_labeled.csv

Required columns: Frame Number, X, Y, Z, target_id, Label.
(Other columns such as velocity, snr, elevation, azimuth, rangeVal and
timestamp may be present but are not used.)

Coordinate system:
    X, Y, Z in point_cloud.csv are given relative to the radar, which is at
    the origin. The radar is mounted RADAR_HEIGHT meters above the floor, so
    for plotting, Z is shifted by RADAR_HEIGHT: the floor is drawn at z = 0
    and the radar at (0, 0, RADAR_HEIGHT). The radar faces the +Y direction,
    along the diagonal of the room. The coordinates are plotted as stored
    (no rotation).

Point colors:
    blue - points of the dominant target in the frame, i.e. the most common
           target_id within the valid track range [0, 252]
    red  - all other points (target_id 253-255, or other targets)

Usage:
    python visualize_labeled_radar_pointcloud_home.py --dataset-root /path/to/mm-ADL-Home-v1.0 \
        --room room-01 --subject sub-A
"""

import argparse
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.animation import FuncAnimation

# -----------------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------------
# Location of the labeled files inside the release root
# (must match the output of align_video_labels_to_radar_home.py).
LABELED_DIR = Path("derived") / "camera_to_radar_labels"
LABELED_FILENAME = "point_cloud_labeled.csv"

REQUIRED_COLUMNS = ["Frame Number", "X", "Y", "Z", "target_id", "Label"]

# Valid target IDs assigned by the radar tracker. IDs outside this range
# (253-255) mark points that are not associated with any tracked target.
VALID_TID_MIN = 0
VALID_TID_MAX = 252

# Radar mounting height above the floor in meters.
RADAR_HEIGHT = 1.53
RADAR_POSITION = (0, 0, RADAR_HEIGHT)
RADAR_MARKER_SIZE = 100
RADAR_COLOR = (0, 1.0, 0, 0.8)  # light green with transparency

# Fixed axis limits in meters (floor at z = 0). The 4 m x 8 m room is viewed
# along its diagonal, so the area in front of the radar is roughly square.
X_LIM = [-4, 4]
Y_LIM = [0, 7.5]
Z_LIM = [0, 2.5]

# Initial viewing angle.
VIEW_ELEV = 10
VIEW_AZIM = 300


def get_default_input_path(dataset_root, room, subject):
    """Return the labeled radar file of one recording, e.g.
    <dataset_root>/derived/camera_to_radar_labels/room-01/sub-A/point_cloud_labeled.csv
    """
    return Path(dataset_root) / LABELED_DIR / room / subject / LABELED_FILENAME


def load_labeled_radar_data(input_path):
    """Load the labeled radar CSV and keep only the columns used for plotting.

    Z is converted from radar-relative height to height above the floor.
    """
    input_path = Path(input_path)
    if not input_path.is_file():
        raise FileNotFoundError(
            f"Labeled radar file not found: {input_path}\n"
            "Run align_video_labels_to_radar_home.py first to generate it."
        )

    data = pd.read_csv(input_path)

    missing = [col for col in REQUIRED_COLUMNS if col not in data.columns]
    if missing:
        raise ValueError(f"{input_path} is missing required column(s): {', '.join(missing)}")
    if data.empty:
        raise ValueError(f"{input_path} contains no radar points.")

    data = data[REQUIRED_COLUMNS].copy()
    data["Z"] = data["Z"] + RADAR_HEIGHT
    return data


def assign_point_colors(target_ids):
    """Color the dominant valid target blue and every other point red."""
    valid_tids = [tid for tid in target_ids if VALID_TID_MIN <= tid <= VALID_TID_MAX]

    # No valid target in this frame: every point is treated as noise.
    if not valid_tids:
        return ["red"] * len(target_ids)

    dominant_tid = Counter(valid_tids).most_common(1)[0][0]
    return ["blue" if tid == dominant_tid else "red" for tid in target_ids]


def format_frame_number(frame_number):
    """Show integer-valued frame numbers without a trailing '.0'."""
    if float(frame_number).is_integer():
        return str(int(frame_number))
    return str(frame_number)


def draw_frame(ax, frame_number, frame_data):
    """Draw the point cloud of a single radar frame."""
    ax.clear()

    colors = assign_point_colors(frame_data["target_id"].tolist())
    ax.scatter(frame_data["X"], frame_data["Y"], frame_data["Z"], c=colors, marker="o")

    # Radar position and a dashed vertical line from the radar to the floor.
    ax.scatter(*RADAR_POSITION, color=RADAR_COLOR, marker="^",
               s=RADAR_MARKER_SIZE, label="Radar Position")
    ax.plot([RADAR_POSITION[0], RADAR_POSITION[0]],
            [RADAR_POSITION[1], RADAR_POSITION[1]],
            [RADAR_POSITION[2], 0],
            color=RADAR_COLOR, linestyle="--", label="Radar Ground Line")

    # Empty scatters to add the point colors to the legend.
    ax.scatter([], [], c="blue", marker="o", label="Non-Noise Points")
    ax.scatter([], [], c="red", marker="o", label="Noise Points")

    ax.set_title(f"3D point cloud, frame {format_frame_number(frame_number)}")
    ax.set_xlabel("X-Axis (m)")
    ax.set_ylabel("Y-Axis (m)")
    ax.set_zlabel("Height above floor (m)")
    ax.set_xlim(X_LIM)
    ax.set_ylim(Y_LIM)
    ax.set_zlim(Z_LIM)
    ax.legend()

    # Activity label of the frame (all points in a frame share the same label).
    activity = frame_data["Label"].iloc[0]
    ax.text2D(0.05, 0.95, f"Activity: {activity}", transform=ax.transAxes,
              fontsize=10, color="blue")


def animate_point_cloud(data, interval_ms, start_frame=None):
    """Play the frames of the recording as a looping 3D animation."""
    grouped = data.groupby("Frame Number")
    frame_numbers = sorted(grouped.groups.keys())

    # Optionally start the animation at a later frame of the long recording.
    if start_frame is not None:
        frame_numbers = [f for f in frame_numbers if f >= start_frame]
        if not frame_numbers:
            raise ValueError(f"No labeled frames at or after frame {start_frame}.")

    fig = plt.figure(figsize=(8, 7))
    ax = fig.add_subplot(111, projection="3d")
    ax.view_init(elev=VIEW_ELEV, azim=VIEW_AZIM)

    def update(frame_number):
        draw_frame(ax, frame_number, grouped.get_group(frame_number))

    # Keep a reference to the animation so it is not garbage-collected.
    animation = FuncAnimation(fig, update, frames=frame_numbers,
                              interval=interval_ms, repeat=True)
    plt.show()
    return animation


def parse_args():
    parser = argparse.ArgumentParser(
        description="Animate the labeled radar point cloud of one mm-ADL-Home recording."
    )
    parser.add_argument("--dataset-root", default=None,
                        help="Path to the mm-ADL-Home release folder, e.g. /path/to/mm-ADL-Home-v1.0")
    parser.add_argument("--room", default="room-01", help="Room ID, e.g. room-01")
    parser.add_argument("--subject", default="sub-A", help="Subject ID, e.g. sub-A")
    parser.add_argument("--input", default=None,
                        help="Path to a labeled radar CSV file. Overrides --room and --subject.")
    parser.add_argument("--start-frame", type=int, default=None,
                        help="Start the animation at this radar frame number (default: first frame)")
    parser.add_argument("--interval", type=int, default=1,
                        help="Delay between frames in milliseconds (default: 1)")
    args = parser.parse_args()

    if args.input is None and args.dataset_root is None:
        parser.error("either --dataset-root or --input is required.")
    return args


def main():
    args = parse_args()

    input_path = args.input or get_default_input_path(args.dataset_root, args.room, args.subject)
    print(f"Input file: {input_path}")

    data = load_labeled_radar_data(input_path)
    animate_point_cloud(data, args.interval, args.start_frame)


if __name__ == "__main__":
    main()
