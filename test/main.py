from __future__ import annotations

import sys
import io
import re
import inspect
import textwrap
import traceback
from types import FunctionType, ModuleType
from argparse import ArgumentParser
from gvdot import ProcessException

# Modules defining tests
import commandreal
import commandmock
import schema
import diagram

_Case = tuple[str,FunctionType]

def _get_cases(module:ModuleType) -> list[_Case]:
    mname = module.__name__
    result = []
    for name in dir(module):
        if name.startswith("test_"):
            value = getattr(module,name)
            if isinstance(value,FunctionType):
                if getattr(value,'__module__',None) == mname:
                    tname = name.removeprefix("test_")
                    result.append((mname + ":" + tname,value))
    return result


class _CapturedOutput():
    __slots__ = "buffer", "save_stdout", "save_stderr"

    def __init__(self):
        self.buffer = io.StringIO()

    def __enter__(self):
        sys.stdout.flush()
        sys.stderr.flush()
        self.save_stdout = sys.stdout
        self.save_stderr = sys.stderr
        buffer = self.buffer
        buffer.seek(0)
        buffer.truncate()
        sys.stdout = buffer
        sys.stderr = buffer

    def __exit__(self, exc_type, exc_value, traceback):
        sys.stdout = self.save_stdout
        sys.stderr = self.save_stderr

    def value(self):
        return self.buffer.getvalue()


def _exception_to_str(ex:BaseException) -> str:
    return f"{ex.__class__.__name__}: {ex}"


def _run(cases:list[_Case], failstop:bool, showoutput:bool):

    print()
    print(f"Running {len(cases)} tests")
    print()

    namewd = 2 + max(len(case[0]) for case in cases)
    correct = 0
    captured_output = _CapturedOutput()

    for name, fn in cases:
        print("    " + name.ljust(namewd,'.'),end='',flush=True)
        try:
            with captured_output:
                fn()
            print("OK")
            correct += 1
            if showoutput and (output := captured_output.value()):
                print()
                print("Test Output:")
                print()
                print(textwrap.indent(output.rstrip(),"    "))
                print()
        except Exception as failure:
            print("FAILED")
            print()
            if (docstr := inspect.getdoc(fn)):
                print("Test Description:")
                print()
                print(textwrap.indent(docstr.rstrip(),"    "))
                print()
            if (output := captured_output.value()):
                print("Test Output:")
                print()
                print(textwrap.indent(output.rstrip(),"    "))
                print()
            print("Test Exception:")
            print()
            print(f"    {_exception_to_str(failure)}")
            print()
            if isinstance(failure,ProcessException):
                for line in failure.stderr.splitlines():
                    print(f"    {line}")
                if failure.stderr:
                    print()
            for frame in traceback.format_tb(failure.__traceback__)[1:]:
                print(textwrap.indent(frame.rstrip(),"    "))
            cause = failure.__cause__
            while cause is not None:
                print()
                print("Caused By:")
                print()
                print(f"    {_exception_to_str(cause)}")
                print()
                for frame in traceback.format_tb(cause.__traceback__)[1:]:
                    print(textwrap.indent(frame.rstrip(),"    "))
                cause = cause.__cause__
            print()
            if failstop:
                sys.exit(1)

    print()
    print(f"{correct} out of {len(cases)} tests succeeded")
    print()

    if correct < len(cases):
        sys.exit(1)


def _main():

    parser = ArgumentParser(
        description="Test sqlitesd")

    parser.add_argument("pattern", nargs='?', default=None,
        help="Only run tests with names containing this regex")

    parser.add_argument("-exclude", metavar="PATTERN",
        help="Exclude tests with names containing this regex")

    parser.add_argument("-reverse", action="store_true",
        help="Run tests in reverse order")

    parser.add_argument("-failstop", action="store_true",
        help="Stop immediately on failure")

    parser.add_argument("-showoutput", action="store_true",
        help="Show output even in case of success")

    args = parser.parse_args()

    cases = []
    cases.extend(_get_cases(commandreal))
    cases.extend(_get_cases(commandmock))
    cases.extend(_get_cases(schema))
    cases.extend(_get_cases(diagram))

    if (pattern := args.pattern) is not None:
        cases = [ case for case in cases
                  if re.search(pattern,case[0]) ]

    if (exclude := args.exclude) is not None:
        cases = [ case for case in cases
                  if not re.search(exclude,case[0]) ]

    if not cases:
        print("No tests match the pattern.")
        return

    if args.reverse:
        cases = list(reversed(cases))

    _run(cases,args.failstop,args.showoutput)


if __name__ == '__main__':
    _main()
