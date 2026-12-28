from collections.abc import Sequence
from curses.ascii import isspace
import re
import sys
import sqlite3
import argparse
from argparse import ArgumentError, ArgumentTypeError
from typing import get_args
from pathlib import Path
from gvdot import Dot, InvocationException, ProcessException, TimeoutException

from ._diagram import Group, Cluster, Reference, SameRank, Subschema, Title
from ._diagram import schema_diagram
from ._style import ColumnSpec, DiagramStyle, RankDir, Stylesheet
from ._schema import ScriptError, ScriptText, _fold_name
from .stylesheets import _STYLESHEET_TABLE, light

__all__ = ()

#
# Tokenizer for parsing table lists and foreign key references specified on the
# command line.
#

_IDENTIFIER = re.compile(
    r'[_a-zA-Z\u0080-\U0010ffff][_a-zA-Z$0-9\u0080-\U0010ffff]*|'
    r'(?:".*?")+|'
    r'(?:`.*?`)+|'
    r'\[.*?\]', re.DOTALL)

class _Scanner:
    text : str
    rest : str

    def __init__(self, text:str):
        self.text = text
        self.rest = text.lstrip()

    def consume(self, token:str) -> bool:
        if not self.rest.startswith(token):
            return False
        self.rest = self.rest[len(token):].lstrip()
        return True

    def keyword(self, keyword:str) -> bool:
        if ((match := _IDENTIFIER.match(self.rest)) and
            match[0].lower() == keyword
        ):
            self.rest = self.rest[len(keyword):].lstrip()
            return True
        else:
            return False

    def error(self, expected:str):
        pos = len(self.text) - len(self.rest) + 1
        raise ArgumentTypeError(
            f"expected {expected} at position {pos} in {self.text!r}")

    def name(self, kind:str) -> str:
        match = _IDENTIFIER.match(self.rest)
        if not match:
            self.error(f"a {kind} name")
        name = match[0]
        quote = name[0]
        if quote == '[':
            name = name[1:-1]
        elif quote in '"`':
            name = name[1:-1].replace(quote * 2, quote)
        if not name:
            self.error(f"a non-empty {kind} name")
        self.rest = self.rest[match.end():].lstrip()
        return name

#
# Parse a non-empty comma separated list of names.
#

def _names(scanner:_Scanner, kind:str) -> list[str]:
    result = [ scanner.name(kind) ]
    while scanner.consume(','):
        result.append(scanner.name(kind))
    return result

#
# Parse a --tables argument.
#

def _tables(text:str) -> list[str]:
    scanner = _Scanner(text)
    result = _names(scanner,"table")
    if scanner.rest:
        scanner.error("a comma or the end of the table list")
    return result

#
# Parse an --add-reference argument.
#

def _reference(text:str) -> Reference:
    scanner = _Scanner(text)
    child_table = scanner.name("table")
    if not scanner.consume('('):
        scanner.error("'(' after the child table")
    columns = _names(scanner,"column")
    if not scanner.consume(')'):
        scanner.error("',' or ')' after a column")
    if not scanner.keyword("references"):
        scanner.error("REFERENCES keyword")
    parent_table = scanner.name("table")
    if scanner.rest:
        scanner.error("the end of the reference")
    return Reference(child_table, columns, parent_table)


#
# Titles given on the command line are strings followed by an optional
# location.  Return a title object, validating argument values.
#

def _title(values:Sequence[str]) -> Title:
    if len(values) > 2:
        raise argparse.ArgumentTypeError("expected TITLE [LOCATION]")
    location = values[1].lower() if len(values) == 2 else 't'
    if location not in ('t', 'b'):
        raise argparse.ArgumentTypeError(
            "LOCATION must be t (top) or b (bottom)")
    return Title(values[0], location=location)

#
# We initially collect groups specifications on the command line as _GroupArg
# objects, then build potentially hiearchical group objects from that
# collection.  This allows users to specify child groups before or after
# parents.
#
# Group kind priorities mean that if "a,b" is given as a subschema, cluster,
# and same-rank group in any order, the result is a
# subschema->cluster->samerank hierarchy.
#

class _GroupArg:
    kind     : str
    tables   : list[str]
    title    : Title|None
    seqno    : int
    tableset : set[str]
    sortkey  : tuple[int,int]
    group    : Group

    def __init__(self, kind:str, tables:list[str], title:Title|None):
        self.kind   = kind
        self.tables = tables
        self.title  = title

_group_kind_priority = {
    'subschema' : 2,
    'cluster'   : 1,
    'samerank'  : 0,
}

def _build_groups(args:list[_GroupArg]) -> list[Group]:

    #
    # Sort the group args into descending tableset cardinality, descending
    # priority order.
    #

    for seqno, arg in enumerate(args):
        arg.seqno = seqno
        arg.tableset = { _fold_name(name) for name in arg.tables }
        arg.sortkey = (len(arg.tableset), _group_kind_priority[arg.kind])

    args = sorted(args, key=lambda arg: arg.sortkey, reverse=True)

    #
    # Loop invariants:
    #
    #     args[i+1:] have disjoint group objects
    #
    #     no two groups of args[i+1:] are identical
    #
    #     if args[i].tableset is a proper superset of args[j].tableset, i < j
    #
    #     if args[i].tableset == args[j].tableset and args[i].kind has
    #     higher priority than args[j].kind, i < j.
    #

    i = len(args) - 1
    while i >= 0:
        arg = args[i]
        members = []
        covered = set[str]()
        j = i + 1
        while j < len(args):
            other = args[j]
            if arg.tableset >= other.tableset:
                if arg.tableset == other.tableset and arg.kind == other.kind:
                    raise ArgumentError(None,
                        f"Duplicate {arg.kind} {{{', '.join(arg.tables)}}}")
                covered |= other.tableset
                members.append(other.group)
                del args[j]
            elif not arg.tableset.isdisjoint(other.tableset):
                raise ArgumentError(None,
                    f"{arg.kind} {{{', '.join(arg.tables)}}} and "
                    f"{other.kind} {{{', '.join(other.tables)}}} conflict")
            else:
                j += 1
        for name in arg.tables:
            if _fold_name(name) not in covered:
                members.append(name)
        if arg.kind == 'subschema':
            arg.group = Subschema(*members, title=arg.title)
        elif arg.kind == 'cluster':
            arg.group = Cluster(*members)
        else:
            assert arg.kind == 'samerank'
            arg.group = SameRank(*members)
        i -= 1

    #
    # Put the remaining top-level groups in original command line order.
    #

    args.sort(key=lambda arg: arg.seqno)

    return [ arg.group for arg in args ]

#
# An adornment is a title or a group specification.
#

class _Adornment(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        try:
            if self.dest == 'title':
                assert isinstance(values,Sequence)
                namespace.title = _title(values)
                return
            if self.dest == 'subschema':
                assert isinstance(values,Sequence)
                if len(values) > 3:
                    raise ArgumentTypeError(
                        "expected TABLES [TITLE [LOCATION]]")
                tables = _tables(values[0])
                title = _title(values[1:]) if len(values) > 1 else None
                group = _GroupArg('subschema', tables, title)
            elif self.dest == 'cluster':
                assert isinstance(values,str)
                group = _GroupArg('cluster', _tables(values), None)
            else:
                assert isinstance(values,str)
                group = _GroupArg('samerank', _tables(values), None)
            if namespace.groupargs is None:
                namespace.groupargs = []
            namespace.groupargs.append(group)
        except ArgumentTypeError as ex:
            raise ArgumentError(self, str(ex)) from ex

#
# The default argparse help format is hard to read for complicated command
# lines with lots of descriptive text.  Separating with blank lines and
# allowing use of the METAVAR color in epilogue helps greatly.
#

class _HelpFormatter(argparse.RawDescriptionHelpFormatter):

    def _format_args(self, action, default_metavar):
        # argparse has no nargs for a bounded range of values.
        if isinstance(action, _Adornment):
            return action.metavar
        return super()._format_args(action, default_metavar)

    def _format_action(self, action):
        return '\n' + super()._format_action(action)

    def _fill_text(self, text, width, indent):
        text = super()._fill_text(text, width, indent)

        theme = getattr(self, "_theme", None)
        color = getattr(theme, "label", "")
        reset = getattr(theme, "reset", "")

        return re.sub(
            r"`([^`\n]+)`",
            lambda m: f"{color}{m[1]}{reset}",
            text,
        )

#
# Return the CLI argument parser.
#

_EPILOGUE="""
`TITLE` can be any string.  If it consists of text separated by newlines, those
text items will be on separate lines in the diagram.

`LOCATION` is either t or b, meaning top or bottom.  The default is t (top).

`TABLES` is a string consisting of a comma-separated list of table names
including optional whitespace.

Table and column names in `TABLES` or `REFERENCE` arguments are SQLite
identifiers, including identifiers surrounded by double quotes, backticks, or
square brackets.  Examples:

    --tables 'order, "order line"'
    --add-reference '"order line" (order_id) references order'

Groups can be nested, with group membership determining the group hierarchy.
The group hierarchy is strict: a group must be disjoint from, a subset of, or a
superset of every other group.  So, '--samerank b,c' is compatible with
'--subschema a,b,c', but '--samerank c,d' is not.  Duplicate groups of the same
kind are not allowed.  Same-rank groups may not contain other groups.
"""

def _pad(text:str) -> float|tuple[float, float]:
    try:
        x, comma, y = text.partition(',')
        return (float(x), float(y)) if comma else float(x)
    except ValueError:
        raise ArgumentTypeError(
            "expected a number or two comma-separated numbers") from None

def _stylesheet(text:str) -> Stylesheet:
    if (result := _STYLESHEET_TABLE.get(text)) is None:
        raise ArgumentTypeError("expected a stylesheet name")
    return result

def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python3 -m sqlitesd",
        usage="%(prog)s SOURCE [options]",
        formatter_class=_HelpFormatter,
        add_help=False,
        description="Generate a SQLite schema diagram.",
        allow_abbrev=False,
        epilog=_EPILOGUE)

    parser.set_defaults(groupargs=None)

    parser.add_argument('source', metavar='SOURCE',
        help="""A SQLite database or script file, or - for standard input.
             Script files have extension .sql or .ddl; standard input must be
             a script.  The SOURCE positional argument should appear before any
             options.""")

    parser.add_argument('-h', '--help', action="help",
        help="""Show this message and exit.""")

    output = parser.add_argument_group("output")

    output.add_argument('-o', '--output',
        help="""Output file or - for standard output.  The output option must
             be given if SOURCE is standard input, otherwise the default is the
             SOURCE basename with the last extension replaced by FORMAT.""")

    output.add_argument('-f', '--format', type=str.lower,
        help="""Either an image output format such as svg, png or pdf, or gv
             for Graphviz DOT language. The default is svg when OUTPUT is not
             given or when writing to standard output and inferred from the
             OUTPUT filename otherwise.""")

    output.add_argument('-y', '--yes', action='store_true',
        help="""Overwrite an existing output file without requiring
             confirmation.""")

    style = parser.add_argument_group("styling")

    ssnames = list(_STYLESHEET_TABLE.keys())

    style.add_argument('-e', '--stylesheet', type=_stylesheet, default=light,
        metavar='STYLESHEET',
        help=f"""Select a stylesheet, one of {', '.join(ssnames)}.  "light" and
             "dark" have transparent backgrounds.  The default is "light".""")

    style.add_argument('-d', '--rankdir', type=str.upper,
        choices=get_args(RankDir.__value__),
        help="""Layout direction.  T, B, L, and R stand for top, bottom, left,
             and right respectively.  The default is LR (left parent tables
             toward right child tables).""")

    style.add_argument('-p', '--edge-path', type=str.lower,
        default='free',
        choices=('free','orthogonal'),
        help="""Foreign key edge path constraint. Free paths can be complex
             curves while orthogonal paths have only horizontal and vertical
             segments. The default is free.""")

    style.add_argument('-q', '--edge-cue', type=str.lower,
        default='arrow',
        choices=('arrow','crow'),
        help="""Foreign key edge parent/child cue. By default, arrowheads on
             the parent side indicate reference direction. Choice crow uses a
             traditional crow's foot or crossbar on the child side instead.""")

    style.add_argument('-x', '--show-indexed', action='store_true',
        help="""Mark indexed columns.""")

    style.add_argument('-u', '--full-indicia', action='store_true',
        help="""Show additional key tags and value traits.""")

    style.add_argument('-m', '--pad', type=_pad, metavar='X[,Y]',
        help="""Empty space surrounding all diagram elements measured in
             inches.  If given as one value, that number specifies padding on
             all sides.  If given as a pair, the first number specifies padding
             on the left and right sides, while second specifies padding on the
             top and bottom. The default is 0.0555 (four points).""")

    adorn = parser.add_argument_group("adornments")

    adorn.add_argument('-t', '--title', nargs='+', action=_Adornment,
        metavar='TITLE [LOCATION]',
        help="""Include a diagram title.""")

    groups = parser.add_argument_group("groups")

    groups.add_argument('-s', '--subschema', nargs='+', action=_Adornment,
        metavar='TABLES [TITLE [LOCATION]]',
        help="""Place tables together in an optionally titled shaded area.
             This option can be repeated to specify multiple subschemas.""")

    groups.add_argument('-c', '--cluster', action=_Adornment, metavar='TABLES',
        help="""Place tables together in the diagram. This option can be
             repeated to specify multiple clusters.""")

    groups.add_argument('-k', '--samerank', action=_Adornment, metavar='TABLES',
        help="""Place tables on the same rank.  This option can be repeated to
             specify multiple same-rank layout constraints.""")

    content = parser.add_argument_group("content")

    content.add_argument('-n', '--columns', type=str.lower,
        choices=get_args(ColumnSpec.__value__),
        help="""Columns to show.  By default, all columns are shown.""")

    content.add_argument('-l', '--tables', type=_tables,
        help="""Include only these tables.  By default, all tables
             are included.""")

    content.add_argument('-r', '--add-reference', action='append',
        type=_reference, metavar='REFERENCE',
        help="""Add a
             'child_table (column [, column]...) REFERENCES parent_table'
             foreign key reference to the diagram.  This option can be
             repeated to add more than one reference.""")

    return parser

#
# Write the schema diagram result, prompting the user or raising an exception
# in case of overwrite unless option --yes was given.
#

def _write(dot:Dot, output:str, format:str|None,
           yes:bool, canprompt:bool) -> None:

    if output == '-':
        if format == 'gv':
            sys.stdout.write(str(dot))
            return

        if format is None:
            format = 'svg'

        if format == 'svg':
            sys.stdout.write(dot.to_svg())
        else:
            sys.stdout.buffer.write(dot.to_rendered(format=format))
    else:
        path = Path(output)

        if not yes and path.exists():
            if not canprompt:
                raise RuntimeError(
                    f"would overwrite {path}; use --yes to force")
            print(f"Overwrite {output!r}? [y/N] ", file=sys.stderr,
                  end='', flush=True)
            response = sys.stdin.readline().strip().lower()
            if response not in ('y', 'yes'):
                return
            yes = True

        if format == 'gv' or format is None and path.suffix.lower() == '.gv':
            with path.open('w' if yes else 'x', encoding='utf-8') as file:
                file.write(str(dot))
        else:
            dot.save(output, format=format, exclusive=not yes)


def _main() -> None:

    parser = _parser()
    args = parser.parse_args()

    try:
        if args.source == "-":
            if args.output is None:
                raise ArgumentError(None,
                    "OUTPUT must be specified when SOURCE is standard input")
            source = ScriptText(sys.stdin.buffer.read().decode("utf-8-sig"))
        else:
            source = args.source

        style = DiagramStyle(
            rankdir=args.rankdir, edge_path=args.edge_path,
            edge_cue=args.edge_cue, show_indexed=args.show_indexed,
            full_indicia=args.full_indicia, column_spec=args.columns,
            pad=args.pad)

        if (output := args.output) is None:
            format = 'svg' if not args.format else args.format
            output = Path(args.source).with_suffix('.' + format).name

        groups = (None if args.groupargs is None else
                  _build_groups(args.groupargs))

        dot = schema_diagram(
            source, title=args.title, groups=groups,
            tables=args.tables, style=style, stylesheet=args.stylesheet,
            additional_refs=args.add_reference)

        _write(dot, output, args.format, args.yes, args.source != '-')

    #
    # Avoid tracebacks for the exceptions that are likely to be use or
    # configuration issues.
    #

    except ProcessException as ex:

        parser.exit(1, f"{parser.prog}: {ex}\n{ex.stderr.strip()}\n")

    except (OSError, ValueError, RuntimeError, sqlite3.Error,
            InvocationException, TimeoutException, ScriptError,
            ArgumentError) as ex:

        parser.exit(1, f"{parser.prog}: {ex}\n")


if __name__ == "__main__":
    _main()
