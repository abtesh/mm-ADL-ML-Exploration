# mm-ADL-Home

> **Release status:** Repository documentation is under preparation. The dataset,
> processing code, DOI, and associated paper citation are not yet publicly
> available.

**mm-ADL-Home** is a synchronized millimeter-wave (mmWave) radar point-cloud
dataset for recognizing activities of daily living (ADLs) and fall-related
movements across furnished residential environments. It extends the controlled,
open-room setting of mm-ADL to more realistic home layouts in which furniture can
introduce occlusion, multipath reflections, and changes in radar point-cloud
quality.

The planned public release will preserve continuous participant–room recordings,
frame-level activity annotations derived from synchronized RGB video, spatial
location annotations, timestamps, and room floor plans. RGB videos were used for
annotation and are not included in the planned public release.

## Dataset at a glance

| Item | Description |
|---|---|
| Participants | 4 pseudonymous participants (`sub-A` to `sub-D`) |
| Environments | 4 furnished residential environments: 3 simulated bachelor-unit layouts and 1 real bachelor unit |
| Participant–room pairs | 14 total; all 4 participants attended rooms 1–3, while `sub-A` and `sub-B` attended room 4 |
| Modality | Time-series mmWave radar point clouds |
| Radar platform | Texas Instruments IWR6843ISK-ODS with MMWAVEICBOOST |
| Recording style | Continuous daily-life sequences of approximately 15–20 minutes per participant–room pair |
| Frame-level classes | 10 ADL, posture, transition, and fall-related classes |
| Annotations | Frame-level activity labels, timestamps, spatial location annotations, and room floor plans |
| Video release | Synchronized RGB video was used for annotation but will not be distributed |

## Motivation

Many cross-environment mmWave radar HAR datasets do not provide corresponding
floor-plan information. mm-ADL-Home was collected to support research on whether
explicit spatial context can improve generalization from controlled open-room
data to furnished home environments without requiring target activity labels for
model adaptation.

Compared with an empty room, furniture may occlude the participant and create
complex multipath reflections. These effects can reduce point-cloud quality and
produce domain shifts between collection environments.

## Collection environments

- `room-01`, `room-02`, and `room-03` are simulated bachelor-unit layouts
  constructed within a 4 m × 8 m indoor room using furniture such as chairs,
  desks, and a bed or sofa.
- `room-04` is a real bachelor-unit environment.
- `sub-A` through `sub-D` participated in the first three rooms.
- Only `sub-A` and `sub-B` participated in `room-04`.

Room identifiers and participant identifiers are pseudonymous and do not expose
the source folder names used during data collection.

## Recording protocol

Each continuous sequence lasts approximately 15–20 minutes. Participants perform
activities freely within the furnished environment, including:

- standing and walking associated with everyday movement and kitchen activity;
- sitting on a chair or sofa while simulating activities such as watching
  television, reading, typing, or using a mobile phone;
- lying on a bed or sofa to simulate rest; and
- fall and recovery movements.

Each activity class is represented at least 10 times within the corresponding
collection protocol. Fall trials were performed separately at a shorter distance
from the radar and included front-, left-, and right-facing orientations. The
radar may produce few or no points during periods when a participant remains
stationary, which is an expected property of the sensing modality rather than a
missing-data correction performed by the release.

## Activity taxonomy

mm-ADL-Home uses the same 10-class frame-level taxonomy as mm-ADL.

| Class ID | Display name |
|---:|---|
| 0 | Standing/Walking |
| 1 | Falling |
| 2 | Floor-to-Stand |
| 3 | Stand-to-Sit |
| 4 | Sit-to-Lie |
| 5 | Lie-to-Sit |
| 6 | Sit-to-Stand |
| 7 | Sitting |
| 8 | Lying Down |
| 9 | Lying-on-Floor |

The authoritative machine-readable mapping is provided in
[`metadata/label_taxonomy.csv`](metadata/label_taxonomy.csv).

## Planned dataset layout

The full data files will be distributed through the archival dataset record, not
committed to GitHub. The planned archive layout is:

```text
mm-ADL-Home-v1.0/
├── README.md
├── DATASET_CARD.md
├── DATA_FORMAT.md
├── LICENSE-DATA
├── recordings/
│   └── room-XX/sub-X/
│       ├── frame_labels.csv
│       ├── location_annotations.csv
│       ├── point_cloud.csv
│       ├── timestamps.csv
│       └── <floorplan-image>.png        # when included
├── metadata/
│   ├── recording_manifest.csv
│   ├── room_manifest.csv
│   ├── label_taxonomy.csv
│   └── README.md
└── scripts/
    ├── verify_release.py
    └── generate_checksums.py
```

Each participant–room folder contains one continuous recording. See
[`DATA_FORMAT.md`](DATA_FORMAT.md) for the current file-level description. Exact
column names, units, timestamp definitions, and synchronization rules will be
documented and verified against the release files before publication.

## Data and code availability

The dataset and experimental code are not yet publicly available. When the
release is ready:

1. the complete versioned dataset archive will be deposited on Zenodo;
2. the Zenodo DOI and checksum information will be added here;
3. processing and evaluation code will be added to this repository; and
4. the recommended paper and dataset citations will be provided.

The large recording files will remain outside Git history. This repository is
intended to host documentation, metadata, lightweight utilities, and research
code.

## Intended research uses

mm-ADL-Home is intended to support research on:

- cross-environment mmWave radar human activity recognition;
- generalization from open-room to furnished-home environments;
- floor-plan- and location-aware activity recognition;
- domain adaptation and transfer learning for radar sensing;
- temporal activity segmentation in continuous recordings; and
- fall-related activity recognition.

## Privacy and responsible use

Participant identifiers are pseudonymous. The synchronized RGB videos used for
manual annotation are not part of the planned public release. Radar point clouds
can nevertheless contain behavioral or biometric information. Users must follow
the applicable dataset license and all ethical, institutional, and legal
requirements. Attempts to re-identify participants or connect pseudonymous
recordings to real identities are prohibited.

The study was reviewed by the University of Ottawa Research Ethics Board. The
final public documentation will include the approved ethics wording and any
release conditions required by the consent and data-governance materials.

## Relationship to mm-ADL

mm-ADL provides controlled open-room recordings, whereas mm-ADL-Home provides
continuous recordings in furnished residential environments. They share the
same frame-level activity taxonomy and are intended to support evaluation of
cross-environment generalization.

## Citation

The associated paper citation and Zenodo dataset citation will be added when
they become publicly available. Please do not construct a citation from this
development repository alone.

## License

No public dataset or code license has yet been granted. See
[`LICENSE-DATA`](LICENSE-DATA) for the current pre-release notice. Separate data
and code licenses will be added before their respective public releases.

