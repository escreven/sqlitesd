## Organization

| File | Name |
| - | - |
| [test.yml](https://github.com/escreven/sqlitesd/blob/main/.github/workflows/test.yml) | Integration Test |
| [verify-pypi.yml](https://github.com/escreven/sqlitesd/blob/main/.github/workflows/verify-pypi.yml) | Verify PyPI |



## Overview

### Tests

Each workflow runs tests over the following matrix:

| Dimension | Values |
| - | - |
| OS | Ubuntu, Windows, macOS |
| Python | 3.12, 3.13, ..., 3.15 |

Integration Test and Verify PyPI run the sqlitesd [test
suite](https://github.com/escreven/sqlitesd/blob/main/test/README.md), preceded by
a Graphviz installation implemented by the custom [install-graphviz](
https://github.com/escreven/sqlitesd/blob/main/.github/actions/install-graphviz/action.yml)
action.

### Canaries

The workflows include "canary" jobs that test with Python 3.12 on Ubuntu before
testing the full matrix.  Almost certainly a large number of the remaining
tests will fail if any canary job fails; requiring the canaries to succeed
avoids wasting GitHub resources.  This is especially helpful for Verify PyPI
since there is a lag between when a release is uploaded to PyPI and it becomes
available to install in a GitHub runner.

> We avoid duplicating test steps between the canary and full matrix jobs
> by using a YAML `&test-steps` anchor.  That's why the canary specifications
> use a Python version matrix dimension with the single value 3.12 &mdash; that
> makes the anchored steps usable for the full matrix.

## Workflows

### Integration Test

The Integration Test workflow is run on pull requests and manually.  It
installs sqlitesd from the repo, and succeeds only if every test suite run
succeeds with 100% code coverage.

### Verify PyPI

Verify PyPI confirms that a sqlitesd release is successfully deployed.  The
workflow is run manually with two parameters: a repository (PyPI or TestPyPI)
and an expected release number.  It requires the corresponding release tag to
exist, installs `sqlitesd` from the specified repository, verifies the installed
package has the expected version, then runs the test suite.  Installation is
unpinned, with option `--all-releases=sqlitesd` specified if the expected version
is a release candidate.

## Summary

| Workflow | Matrix | When | sqlitesd From | Tests |
| - | - | - | - | - |
| Integration Test | Full | PR, Manual | GitHub | `test/main.py`[^1] |
| Verify PyPI | Full | Manual | [Test]PyPI | `test/main.py` |

[^1]: The Integration Test workflow requires the test suite to pass with 100%
    code and branch coverage.
