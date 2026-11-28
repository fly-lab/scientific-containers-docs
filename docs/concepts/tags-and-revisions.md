# Tags and revisions

Tag pattern: `<program version>[-<qualifier>]...-r<N>`

| Part | Meaning | Example |
| --- | --- | --- |
| program version | the main program the image exists for | `2026.4` (GROMACS), `26.0` (AmberTools) |
| qualifier | choice between images of the same version: hardware, toolchain, variant | `cuda12.9.1`, `auto`, `adfr` |
| `-rN` | packaging revision of the same version and qualifiers | `-r1`, `-r2` |

A published tag is never changed: if anything inside the image differs, the next revision gets a new tag. Rolling names such as `latest` are not used for citation.
