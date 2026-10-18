# mm-ADL-Home Data Format

This document is the authoritative technical reference for the mm-ADL-Home
recording layout, CSV fields, coordinate and timestamp conventions,
camera-to-radar activity-label alignment, and landmark-registration procedure.
For the dataset overview, download, research uses, citation, and license, see
[README.md](README.md).

## Recording layout

```text
recordings/
└── room-XX/
    └── sub-X/
        ├── point_cloud.csv
        ├── frame_labels.csv
        ├── timestamps.csv
        ├── location_annotations.csv
        └── <floorplan-image>.png
```

Each `room-XX/sub-X/` directory contains one continuous participant-room
recording. Room and participant identifiers are pseudonymous. The released
participant-room pairs and their paths are listed in
`metadata/recording_manifest.csv`.

## Recording files

### `point_cloud.csv`

Each row represents one detected radar point. Points belonging to the same
radar processing frame share `Frame Number` and `timestamp`. The fields follow
the Texas Instruments Radar Toolbox point-cloud and target-association output
conventions.

| Column | Unit | Meaning |
|---|---:|---|
| `Frame Number` | dimensionless | Radar processing-frame index. All detected points belonging to the same radar frame share this value. |
| `X` | m | Lateral, or cross-range, Cartesian coordinate in the radar coordinate frame. |
| `Y` | m | Forward-range, or depth, Cartesian coordinate in the radar coordinate frame. |
| `Z` | m | Vertical, or elevation, Cartesian coordinate in the radar coordinate frame. |
| `velocity` | m/s | Radial Doppler velocity relative to the radar sensor. |
| `snr` | dB | Signal-to-noise ratio of the detected radar reflection. |
| `elevation` | rad | Elevation angle of the detected point relative to the radar horizontal plane. |
| `azimuth` | rad | Horizontal azimuth angle of the detected point in the radar x-y plane. |
| `rangeVal` | m | Three-dimensional radial distance from the radar sensor to the detected point. Subject to stored precision, this corresponds to $\sqrt{X^2+Y^2+Z^2}$. |
| `timestamp` | s | Unix epoch timestamp associated with the radar processing frame. |
| `target_id` | dimensionless | Target-tracker association identifier for the detected point. Values 0-249 denote tracked targets; 253 denotes a point not associated because its SNR is too weak; 254 denotes a point outside the boundary of interest; and 255 denotes a point considered noise. |

The x-y origin is the radar location, represented as `(0, 0)` in the
horizontal plane. A radar frame that contains no detected points has no row in
`point_cloud.csv`; therefore, `Frame Number` values need not be contiguous.
This behavior is expected when the radar's moving-target processing suppresses
stationary returns. 

The radar acquisition configuration used during collection is preserved in
`metadata/radar_configuration/`.

### `frame_labels.csv`

This file contains camera-frame activity-annotation boundaries. It has two columns:

| Column | Unit | Meaning |
|---|---:|---|
| `Frame` | dimensionless | Camera-frame index at which an annotated activity segment begins. |
| `Label` | category | Raw activity label assigned from this boundary until the next annotation boundary. The raw-label and class-ID mapping is defined in `metadata/label_taxonomy.csv`. |

These labels were assigned using synchronized RGB recordings. They are
camera-derived annotations and must be mapped to radar timestamps before radar
frames or temporal windows are labeled.

### `timestamps.csv`

This file maps camera frames to their acquisition times:

| Column | Unit | Meaning |
|---|---:|---|
| `Frame` | dimensionless | Camera-frame index. |
| `Timestamp` | s | Unix epoch timestamp associated with the corresponding camera frame. |

`timestamps.csv` provides the common time reference used to project both
activity annotations and landmark-registration intervals onto
`point_cloud.csv`.

### `location_annotations.csv`

This file contains camera-frame boundaries for the one-time landmark
registration performed at the beginning of a participant-room recording. It
does not directly store landmark coordinates or continuous subject locations.

| Column | Unit | Meaning |
|---|---:|---|
| `Frame` | dimensionless | Camera-frame index marking the start or end of a landmark-registration interval. |
| `Label` | category | Landmark interval marker formatted as `<landmark> START` or `<landmark> END`. |

Supported landmark names are `Table-Chair`, `Chair/Sofa`, `Bed/Sofa`,
`Kitchen`, `Bath-Entry`, and `Room-Entry`. When several physical landmarks
share a name, each START/END interval represents a separate landmark instance.
For example, four seats around a table may produce four separate
`Table-Chair` intervals.

The radar sensor is registered separately at `(0, 0)` and therefore does not
require a START/END interval in `location_annotations.csv`.

## Mapping camera-derived activity labels to radar points

The camera and radar recordings use separate frame indices but share Unix
timestamps. Activity annotations are aligned as follows:

1. Look up each boundary frame in `frame_labels.csv` using the matching
   `Frame` entry in `timestamps.csv`.
2. Treat the label at boundary `i` as applying to the half-open timestamp
   interval from boundary `i` up to, but not including, boundary `i+1`.
3. Assign that label to radar points whose `timestamp` falls within the
   interval.
4. Exclude points outside labeled intervals and points inside a `DELETE`
   interval. An `END` boundary terminates activity labeling.
5. If the final boundary is neither `END` nor missing from `timestamps.csv`,
   its label extends through the remaining radar data.

This procedure appends an activity label to aligned radar points without
modifying the released raw CSV files. The release does not impose a fixed
temporal-window length, stride, padding rule, or window-labeling rule.

## Deriving registered landmark coordinates

Landmark registration uses the same camera-to-radar time reference but remains
separate from activity annotation:

1. At the beginning of a recording, the participant visits each landmark and
   remains there briefly.
2. Each visit is marked by a matching `<landmark> START` and
   `<landmark> END` pair in `location_annotations.csv`.
3. The two boundary frames are converted to Unix timestamps through
   `timestamps.csv`.
4. Radar points belonging to the subject during that interval are selected
   from `point_cloud.csv`.
5. The average x-y centroid of the subject-associated point cloud over the
   interval is used as the registered coordinate of that landmark.

The resulting coordinate is fixed for the participant-room recording and can
be used to construct the room floor plan. Repeated raw labels remain distinct
landmark instances and must not be averaged together unless an application
explicitly requires that operation.

The landmark roles used in the associated floorplan-context-aware HAR study
are:

| Raw landmark name | Role | Context category ID | Paper-facing name |
|---|---|---:|---|
| `Table-Chair` | Sittable furniture | 1 | Chair/Sofa |
| `Chair/Sofa` | Sittable furniture | 1 | Chair/Sofa |
| `Bed/Sofa` | Furniture supporting sitting and lying activities | 2 | Bed/Couch |
| `Kitchen` | Auxiliary floor-plan location | not assigned | Kitchen |
| `Bath-Entry` | Auxiliary floor-plan location | not assigned | Bathroom entry |
| `Room-Entry` | Auxiliary floor-plan location | not assigned | Room entry |
| Radar sensor | Fixed coordinate origin | not assigned | Sensor `(0, 0)` |

Category 1 and category 2 both support sitting-related transition activities,
whereas only category 2 supports lying-related activities. The category IDs
are derived context metadata; they are not stored as columns in
`location_annotations.csv`.

## Floor-plan PNG files

The PNG file in each participant-room directory visualizes the radar location,
registered landmarks, and the subject trajectory used to verify the spatial
layout. Coordinates are expressed in metres relative to the radar origin.

Some visualizations may rotate the plotted layout for readability. Such a
rotation affects only the rendered PNG and does not modify the coordinates in
`point_cloud.csv` or the timestamp intervals in `location_annotations.csv`.
For quantitative processing, derive landmark coordinates from the released
CSV files rather than estimating coordinates from image pixels.

## Labels and metadata

`metadata/label_taxonomy.csv` defines the numeric class identifier, raw label,
paper-facing display name, and description for the shared ten-class mm-ADL and
mm-ADL-Home activity taxonomy.

`metadata/recording_manifest.csv` lists the 14 participant-room recordings and
their release paths. 

`metadata/file_schemas.csv` is the machine-readable counterpart to the column
descriptions in this document. The radar acquisition configuration is stored
under `metadata/radar_configuration/`.



