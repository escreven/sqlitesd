from __future__ import annotations
import re
from pathlib import Path
from typing import Callable


#
# Repository directory containing sample databases and scripts.
#

DB = Path(__file__).resolve().parents[1] / "db"

#
# Very approximate output format detection.
#

def is_gv(data:bytes) -> bool:
    return data.startswith(b"digraph {")

def is_svg(data:bytes) -> bool:
    return re.match(rb".*<svg.*</svg>", data, re.DOTALL) is not None

def is_png(data:bytes) -> bool:
    return data.startswith(b'\x89PNG')

#
# Raise an AssertionError iff fn() does not raise the given exception type.
# expect_ex() returns the exception raised.
#

def expect_ex[T:Exception](extype:type[T], fn:Callable,
                           moreinfo:Callable|None=None) -> T:
    try:
        fn()
    except Exception as ex:
        if not isinstance(ex,extype):
            raise AssertionError(
                f"Caught {ex.__class__.__name__}; "
                f"expected {extype.__name__}" +
                ("" if moreinfo is None else f"; {moreinfo()}")) from ex
        return ex

    raise AssertionError(f"No exception; expected {extype.__name__}" +
                         ("" if moreinfo is None else f"; {moreinfo()}"))
