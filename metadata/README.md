# Metadata

This directory contains lightweight, machine-readable metadata that can remain
in GitHub independently of the large recording files.

## Included files

- `recording_manifest.csv` lists the 14 expected participant–room pairs and
  their planned archive paths.
- `room_manifest.csv` describes the four pseudonymous environments.
- `label_taxonomy.csv` defines the shared mm-ADL/mm-ADL-Home class mapping.

## Planned additions before v1.0

- a verified schema table for every released CSV file;
- the radar acquisition configuration used during collection;
- floor-plan scale, orientation, and coordinate-system metadata;
- recording durations, frame counts, point counts, and label distributions;
- checksums for the versioned archive; and
- the exact approved ethics and data-use wording.

Metadata must contain only pseudonymous identifiers. Original participant names,
original room names, workstation paths, and video filenames must not be committed.

