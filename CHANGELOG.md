## Unreleased

#### Added
- Tests for border_style validation and `border_style='rounded'` backward
  compatibility.

#### Changed
- Small edit to command line help.

## 1.0.1 - 2027-01-01

#### Changed
- Bump gvdot dependency to 1.8.0.
- `border_rounded` is now a separate `CusterStyle` property, and `'rounded'`
  has been removed from the `BorderStyle` type.  For compatibility, `'rounded'`
  as a value for `border_style` is still permitted at runtime, but should not
  be used going forward.

## 1.0.0 - 2026-12-30

#### Changed
- Adjusted stylesheet colors.
- Script ALTER TABLE statements are now executed.
- Now using gvdot's GitHub render bug work around in notebooks that need it

## 0.3.0 - 2026-12-28

#### Added
- Support for SQLite scripts read from standard input by the CLI.
- Support for script files with the `.ddl` extension.
- `ScriptFile` and `ScriptText` schema sources.
- Public access to style property values.
- `Style.refine()` for combining styles.
- `coltype_face` property of `DiagramStyle`.
- Test suite and GitHub Actions workflows for integration testing and PyPI
  release verification across Linux, macOS, and Windows.

#### Changed
- Renamed `DiagramStyle` properties `detail_face`, `detail_bgcolor`, and
  `type_color` to `tableinfo_face`, `tableinfo_bgcolor`, and `coltype_color`,
  respectively.
- Removed the `DiagramStyle.type_size` property.
- CLI table and column name arguments now conform more closely to SQLite
  identifier syntax.
- The `REFERENCES` keyword is now required in `--add-reference` arguments.
- Improved API documentation, including descriptions of value types and
  exceptions.

#### Fixed
- Explicit UTF-8 decoding of SQL script files, including support for a
  byte order mark.
- Validation of invalid padding sequences.
- Removed spurious import of `curses.ascii.isspace`.

## 0.2.1 - 2026-12-21

#### Added
- Documentation link in pyproject.toml.

## 0.2.0 - 2026-12-21

#### Added
- Documentation, including an illustrated overview, command-line reference, and
  API reference.
- `None` allowed as the `stylesheet` argument to `schema_diagram()`, selecting
  the default stylesheet.

#### Changed
- Made `Style.replace()` private.
- Improved command-line help text and organization.
- Removed the `GroupMember` type alias from the public API.

#### Fixed
- Exported the `EdgePath`, `EdgeCue`, and `Pad` type aliases.
- Rendering of columns with no declared data type.

## 0.1.0 - 2026-12-19

First release.
