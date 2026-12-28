import re
import typing
from collections.abc import Callable, Iterable

__all__ = ()

#
# Validate arguments.
#

def _check(value, name:str, type):
    if not isinstance(value,type):
        raise ValueError(f"{name} must be a {type}")


def _check_ge_0(value, name:str, type):
    if not isinstance(value,type):
        raise ValueError(f"{name} must be a {type}")
    if value is not None and not (value >= 0):
        raise ValueError(f"{name} must be >= 0")


def _check_gt_0(value, name:str, type):
    if not isinstance(value,type):
        raise ValueError(f"{name} must be a {type}")
    if value is not None and not (value > 0):
        raise ValueError(f"{name} must be > 0")


def _check_str(value, name:str, noneok=False):
    if noneok and value is None: return
    if not isinstance(value,str):
        raise ValueError(f"{name} must be a str")
    if not value:
        raise ValueError(f"{name} must not be empty")


def _check_choice(value, name:str, literal, noneok=False):
    if noneok and value is None: return
    if value not in (allowed := typing.get_args(literal.__value__)):
        raise ValueError(f"{name} must be one of {allowed}")


_COLOR_RE = re.compile("|".join((
    r"[a-z][a-z0-9]*",
    r"#[a-fA-F0-9]{3}",
    r"#[a-fA-F0-9]{6}",
    r"#[a-fA-F0-9]{8}")))

def _check_color(value, name:str, noneok=False):
    if noneok and value is None: return
    if not isinstance(value,str) or not _COLOR_RE.fullmatch(value):
        raise ValueError(f"{name} it not a Graphviz color")


def _check_iter[T](iter:Iterable[T]|None,
                   fn:Callable[[T],None]) -> tuple[T,...]:
    if iter is None: return ()
    def check(x):
        fn(x)
        return x
    return tuple(map(check,iter))
