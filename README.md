# mm-ADL-Home

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23456178.svg)](https://doi.org/10.5281/zenodo.23456178)
[![arXiv](https://img.shields.io/badge/arXiv-2611.19640-b31b1b.svg)](https://arxiv.org/abs/2611.19640)

**mm-ADL-Home** is a synchronized millimeter-wave (mmWave) radar point-cloud
dataset for recognizing activities of daily living (ADLs) and fall-related
movements across furnished residential environments. It extends the controlled,
open-room setting of [mm-ADL](https://doi.org/10.5281/zenodo.22405011) to more
realistic home layouts, where furniture can introduce occlusion, multipath
reflections, and environment-dependent changes in radar point-cloud quality.

The release preserves complete continuous participant-room recordings,
camera-derived frame-level activity annotations, synchronization timestamps,
landmark-registration annotations, and floor-plan visualizations. Synchronized
RGB videos were used for annotation but are not included in the public release.

## Download

The complete versioned dataset archive is available from Zenodo:

> **mm-ADL-Home v1.0:** [https://doi.org/10.5281/zenodo.23456178](https://doi.org/10.5281/zenodo.23456178)

The large recording files are not stored in this Git repository. This
repository provides documentation, machine-readable metadata, label-alignment
and visualization utilities, and supporting research code.

## Dataset at a glance

| Item | Description |
|---|---|
| Participants | 4 pseudonymous participants (`sub-A` to `sub-D`) |
| Environments | 4 furnished residential environments |
| Participant-room pairs | 14 total; all participants attended rooms 1–3, while `sub-A` and `sub-B` attended room 4 |
| Recording unit | One continuous participant-room recording of approximately 15–20 minutes |
| Modality | Time-series mmWave radar point clouds |
| Radar platform | Texas Instruments IWR6843ISK-ODS with MMWAVEICBOOST |
| Activity taxonomy | 10 frame-level ADL, posture, transition, and fall-related classes |
| Spatial information | Landmark-registration annotations and floor-plan visualizations |

## Motivation

Many cross-environment mmWave radar HAR datasets do not provide corresponding
floor-plan information. mm-ADL-Home supports research on whether explicit
spatial context can improve generalization from controlled open-room data to
furnished home environments without requiring target-domain activity labels for
model adaptation.

Compared with an empty room, furniture may occlude the participant and create
complex multipath reflections. These effects can reduce point-cloud quality and
produce domain shifts between collection environments.

## Collection environments and protocol

- `room-01`, `room-02`, and `room-03` are simulated bachelor-unit layouts
  constructed within a 4 m × 8 m indoor room using residential furniture.
- `room-04` is a real bachelor-unit environment.
- `sub-A` through `sub-D` participated in rooms 1–3; only `sub-A` and `sub-B`
  participated in room 4.

Each participant-room recording is a continuous daily-life sequence.
Participants move freely within the furnished environment and perform standing,
walking, kitchen-related movement, sitting, lying, fall, and floor-to-standing
recovery activities. Sitting and lying periods simulate common activities such
as watching television, reading, typing, using a mobile phone, and resting.

Each recording contains at least 10 instances of each activity class. Falls may
occur at different usable locations rather than at one fixed location. The
radar may produce few or no detected points while a participant remains
stationary because moving-target processing can suppress stationary returns;
this is an expected sensing characteristic.

Room and participant identifiers are pseudonymous and do not expose the source
names used during collection.

## Dataset contents

Recordings are organized by environment and participant under
`recordings/room-XX/sub-X/`. Each directory contains radar point clouds,
camera-derived activity boundaries, synchronization timestamps,
landmark-registration intervals, and a floor-plan visualization.

For the complete directory structure, exact CSV schemas, coordinate and
timestamp conventions, activity-label alignment procedure, target identifiers,
and landmark-registration method, see [`DATA_FORMAT.md`](DATA_FORMAT.md).

The shared 10-class taxonomy covers Standing/Walking, Falling,
Floor-to-Stand, Stand-to-Sit, Sit-to-Lie, Lie-to-Sit, Sit-to-Stand, Sitting,
Lying Down, and Lying-on-Floor. The authoritative IDs and raw-label mappings
are defined in `metadata/label_taxonomy.csv`.

## Utilities

Project camera-frame activity boundaries onto radar points using their shared
Unix timestamps:

```bash
python scripts/align_video_labels_to_radar_home.py --help
```

Visualize the resulting labeled radar point clouds:

```bash
python scripts/visualize_labeled_radar_pointcloud_home.py --help
```

The released raw CSV files are not modified by the intended alignment workflow.
The dataset does not prescribe a fixed window length, stride, padding method,
or window-labeling rule.

## Intended research uses

mm-ADL-Home is intended to support research on:

- cross-environment mmWave radar human activity recognition;
- generalization from controlled open rooms to furnished home environments;
- floor-plan- and location-aware activity recognition;
- domain adaptation and transfer learning for radar sensing;
- temporal activity segmentation in continuous recordings; 
- fall-related activity recognition.

## Privacy and responsible use

Participant identifiers are pseudonymous, and the synchronized RGB videos used
for manual annotation are not included in the public release. The study was
reviewed by the University of Ottawa Research Ethics Board.

## Citation

If you use mm-ADL-Home, please cite both the associated paper and the Zenodo
dataset record.

### Associated paper

> Z. Han, X. Wang, C. Zhao, A. Mourad, and M. Bolic, “Floorplan-Context-Aware
> Cross-Environment Human Activity Recognition from mmWave Radar Point Clouds,”
> arXiv:2611.19640, 2026. Available:
> [https://arxiv.org/abs/2611.19640](https://arxiv.org/abs/2611.19640).

```bibtex
@misc{han2026floorplancontextaware,
  title         = {Floorplan-Context-Aware Cross-Environment Human Activity
                   Recognition from mmWave Radar Point Clouds},
  author        = {Han, Zixiong and Wang, Xilai and Zhao, Chenzhe and
                   Mourad, Amr and Bolic, Miodrag},
  year          = {2026},
  eprint        = {2611.19640},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CV},
  url           = {https://arxiv.org/abs/2611.19640}
}
```

### Dataset

> Z. Han, X. Wang, C. Zhao, A. Mourad, and M. Bolic, “mm-ADL-Home: A
> Cross-Environment Millimeter-Wave Radar Point-Cloud Dataset for Activities of
> Daily Living in Furnished Homes,” Zenodo, version 1.0.0, 2026. doi:
> [10.5281/zenodo.23456178](https://doi.org/10.5281/zenodo.23456178).

```bibtex
@dataset{han_2026_mm_adl_home,
  author    = {Han, Zixiong and Wang, Xilai and Zhao, Chenzhe and
               Mourad, Amr and Bolic, Miodrag},
  title     = {{mm-ADL-Home: A Cross-Environment Millimeter-Wave Radar
               Point-Cloud Dataset for Activities of Daily Living in
               Furnished Homes}},
  year      = {2026},
  publisher = {Zenodo},
  version   = {1.0.0},
  doi       = {10.5281/zenodo.23456178},
  url       = {https://doi.org/10.5281/zenodo.23456178}
}
```


## License

The mm-ADL-Home dataset is licensed under the
[Creative Commons Attribution 4.0 International License (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).
See [`LICENSE-DATA`](LICENSE-DATA) for the dataset license notice.
