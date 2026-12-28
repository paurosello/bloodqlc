# Measurements after the changes

The generated Crypt session used Crypt’s system SQLite wrapper. TodoBackend and Authors used Blood SQLite. See the [comparison and methodology](../README.md) for the sampling order, controls, sync traces and changes between versions.

- [File-backed applications](file/README.md)
- [In-memory applications](memory/README.md)
- [Warm Authors](session/README.md)
- [First use](first/README.md)
- [Portable Authors](portable/README.md)

Each directory includes all raw timed batches for the corresponding table. Use the [Authors](../../README.md#reproduce) or [application](../../anomalyco/README.md#reproduce) reporting commands with these CSV paths to check the samples again.
