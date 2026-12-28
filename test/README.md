## Organization

### Test support

| File | Description
| - | -
| [main.py](main.py) | Command line test runner
| [utility.py](utility.py) | Location of test databases and exception predicate

Tests are run by executing [main.py](main.py) from the command line.

```bash
$ python3 test/main.py
```

Use option `-h` to see usage.

### Test definition

| File | Functional Area
| - | -
| [commandreal.py](command.py) | Command line output options tested through real command line invocation (running python -m sqlitesd as a subprocess)
| [commandmock.py](arguments.py) | Command line options tested through a mock schema_diagram()
| [schema.py](schema.py) | Loading scripts, database files and connection schemas
| [diagram.py](diagram.py) | Checking DOT statements and table labels produced by schema_diagram()

## Requirements

The interpreter must be able to import sqlitesd and gvdot.  To test a
source checkout with gvdot installed, set `PYTHONPATH=src`.  Use a Python
interpreter with assertions enabled.  The command line tests require the
Graphviz dot program with SVG and PNG support.

## Coverage

To measure statement and branch coverage with coverage.py from the project
root, keeping the data in test/:

```bash
$ export PYTHONPATH=src COVERAGE_FILE=test/.coverage
$ python3 -B -m coverage run --branch --include 'src/sqlitesd/*.py' test/main.py
$ python3 -B -m coverage report -m --precision=2
```

The subprocesses run without coverage measurement.  The entry point test
also runs the package with --help in the test interpreter.

The following paths are left uncovered.  No coverage exclusions are needed
to run the tests.

* In _diagram.py, Group._set_attrs() is abstract.  Each concrete group
  supplies its own implementation.
* Every built-in stylesheet supplies a background color.  Passing None for
  bgcolor inherits the color, so even a transparent background produces
  a DOT bgcolor attribute.
* The group validation step always returns a tuple, including when groups
  is None.
  Consequently, `groups is not None` is always true.
* In _style.py, the second sequence pattern for pad matches a pair of
  sequences.  The preceding case already matches every pair.  Invalid
  lengths reach the general numeric validation instead.
