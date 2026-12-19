#
# Verify README.md is in a deployable state.
#
# PyPI incorporates README.md into the pypi.org sqlitesd package description
# page as-is.  It doesn't correct relative GitHub links, so links in README.md
# must be absolute.  PyPI also doesn't support LaTeX in markdown.
#
# op.sh runs this script before declaring a release or deploying to [Test]PyPI.
#

import re
import sys
from pathlib import Path

link_re = re.compile(r"]\(\s*([^\s]+)\s*\)")
math_re = re.compile(r"\s\$([^\s][^$]*[^\s]|[^\s])\$|\$\$")

with open("README.md") as f:
    pypi_md = f.read()

for link in link_re.findall(pypi_md):
    if not link.startswith("https://"):
        print(f"README.md may contain link {link}",file=sys.stderr)
        print("Only absolute https:// links should be used",file=sys.stderr)
        sys.exit(1)

if match := math_re.search(pypi_md):
    print(f"README.md may contain LaTeX {match[0].strip()}",file=sys.stderr)
    print("PyPI does not support embedded LaTeX.",file=sys.stderr)
    sys.exit(1)
