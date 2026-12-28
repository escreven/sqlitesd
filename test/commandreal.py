from __future__ import annotations
import os
import runpy
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from utility import DB, is_gv, is_svg, is_png


def _run(directory:str, *args:str, input:bytes=b'') -> bytes:

    #
    # Preserve relative PYTHONPATH entries with new directory.
    #

    env = os.environ.copy()
    if 'PYTHONPATH' in env:
        paths = env['PYTHONPATH'].split(os.pathsep)
        env['PYTHONPATH'] = os.pathsep.join(map(os.path.abspath,paths))

    #
    # Run as a real command line.
    #

    result = subprocess.run(
        [sys.executable, "-B", "-m", "sqlitesd", *args],
        cwd=directory, env=env, input=input, capture_output=True, timeout=60)

    assert result.returncode == 0, result.stderr.decode(errors='replace')
    return result.stdout


def test_default_output():
    """
    The default output file is in the working directory, even when the
    database or script is elsewhere.
    """
    with TemporaryDirectory() as directory:
        for source, options, output, is_fn in (
                ("onetable.db", (),           "onetable.svg", is_svg),
                ("order.sql",   ("-f","PNG"), "order.png",    is_png)):
            assert not _run(directory, str(DB/source), *options)
            result = Path(directory)/output
            assert result.exists()
            assert is_fn(result.read_bytes())


def test_explicit_output():
    """
    Format is inferred from the output filename or specified explicitly
    with -f.
    """
    with TemporaryDirectory() as directory:
        for output, options, is_fn in (
                ("result.gv", (),           is_gv),
                ("image",     ("-f","svg"), is_svg)):
            assert not _run(directory, str(DB/"person.sql"),
                            "--output", output, *options)
            result = Path(directory)/output
            assert result.exists()
            assert is_fn(result.read_bytes())


def test_standard_streams():
    """
    Scripts can be read from standard input and output can be directed to
    standard output.
    """
    script = (DB/"onetable.sql").read_bytes()
    with TemporaryDirectory() as directory:
        for options, is_fn in (
                ((),                 is_svg),
                (("-f","gv"),        is_gv),
                (("--format","png"), is_png)):
            result = _run(directory, "-", "-o", "-", *options, input=script)
            assert result
            assert is_fn(result)



def test_entry_point():
    """
    Also run the package in this interpreter so the module entry point
    is included in coverage measurement.
    """
    with patch.object(sys,'argv',['sqlitesd','--help']):
        try:
            runpy.run_module('sqlitesd',run_name='__main__')
        except SystemExit as ex:
            assert ex.code == 0
        else:
            raise AssertionError("Expected --help to exit")
