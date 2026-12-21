## Unreleased

## 0.2.1 - 2026-12-21

## Added
- Documentation link in pyproject.toml.

## 0.2.0 - 2026-12-21

## Added
- Documentation, including an illustrated overview, command-line reference, and
  API reference.
- `None` allowed as the `stylesheet` argument to `schema_diagram()`, selecting
  the default stylesheet.

## Changed
- Made `Style.replace()` private.
- Improved command-line help text and organization.
- Removed the `GroupMember` type alias from the public API.

## Fixed
- Exported the `EdgePath`, `EdgeCue`, and `Pad` type aliases.
- Rendering of columns with no declared data type.

## 0.1.0 - 2026-12-19

First release.
