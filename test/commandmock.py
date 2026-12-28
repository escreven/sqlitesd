from __future__ import annotations
import io
import sys
from contextlib import chdir
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock, patch
from gvdot import ProcessException
from sqlitesd import Cluster, SameRank, ScriptText, Subschema
from sqlitesd.__main__ import _main
from sqlitesd.stylesheets import dark_coal, light


#
# Note that argparse exits with status code 2 when it detects a use error.
#

def _run(*args:str, input:bytes=b'', status:int|None=None,
         error:str='', failure:Exception|None=None) -> tuple[MagicMock,bytes]:
    #
    # We use TextIOWrapper around BytesIO for stdin and stdout because we
    # handle BOM at the beginning of input and output can be binary.
    #

    stdin = io.TextIOWrapper(io.BytesIO(input), encoding='utf-8')
    stdout = io.TextIOWrapper(io.BytesIO(), encoding='utf-8', newline='')
    stderr = io.StringIO()

    with (TemporaryDirectory() as directory,
          chdir(directory),
          patch.object(sys,'argv',['sqlitesd', *args]),
          patch.object(sys,'stdin',stdin),
          patch.object(sys,'stdout',stdout),
          patch.object(sys,'stderr',stderr),
          patch('sqlitesd.__main__.schema_diagram') as diagram):

        assert isinstance(diagram, MagicMock)

        diagram.side_effect = failure

        dot = diagram.return_value
        dot.__str__.return_value = 'digraph {}'
        dot.to_svg.return_value = '<svg/>'
        dot.to_rendered.return_value = b'\x89PNG'

        try:
            _main()
        except SystemExit as ex:
            assert ex.code == status, (args, ex.code, stderr.getvalue())
        else:
            assert status is None, args

        stdout.flush()
        output = stdout.buffer.getvalue()
        message = stderr.getvalue()

        if error:
            assert error in message, (args,message)
        else:
            assert not message, message

        if status is None:
            diagram.assert_called_once()
        elif status in (0,2):
            diagram.assert_not_called()

        return diagram, output


def test_help():
    """
    The command line includes a descriptive help option.
    """
    _, output = _run('--help',status=0)
    for text in (b'SOURCE', b'--title TITLE [LOCATION]', b'--add-reference',
                 b'--subschema TABLES [TITLE [LOCATION]]'):
        assert text in output, output


def test_defaults():
    """
    By default, a diagram uses the light stylesheet, includes all tables, has
    not title, groups, or additional references.  Edges have free paths and
    arrow cues.  Index marks are not shown, and neither are full indicia.  The
    diagram is saved to the current directory as an SVG file.
    """
    diagram, output = _run('db/person.sql')

    assert not output
    assert diagram.call_args.args == ('db/person.sql',)

    kwargs = diagram.call_args.kwargs

    assert kwargs['stylesheet'] is light

    for name in ('tables','title','groups','additional_refs'):
        assert kwargs[name] is None

    style = kwargs['style']

    assert style.edge_path == 'free' and style.edge_cue == 'arrow'
    assert not style.show_indexed and not style.full_indicia

    diagram.return_value.save.assert_called_once_with(
        'person.svg',format=None,exclusive=True)


def test_style():
    """
    A diagram can be styled (to a degree) through the command line.
    """
    diagram, _ = _run(
        'db/a.db',
        '-e','dark:coal',
        '-d','tb',
        '-p','ORTHOGONAL', '-q','Crow',
        '-x','-u',
        '-n','Keys',
        '-m','0.7712',
        '-t','Example','B')

    kwargs = diagram.call_args.kwargs

    assert kwargs['stylesheet'] is dark_coal

    style = kwargs['style']
    assert style.rankdir == 'TB' and style.edge_path == 'orthogonal'
    assert style.edge_cue == 'crow' and style.column_spec == 'keys'
    assert style.show_indexed and style.full_indicia
    assert style.pad == 0.7712

    title = kwargs['title']
    assert title._content == 'Example' and title._location == 'b'

    diagram.return_value.save.assert_called_once_with(
        'a.svg',format=None,exclusive=True)


def test_2d_pad():
    """
    Padding can be specified as two components.
    """
    diagram, _ = _run('db/a.db', '-m','1, 0.5')

    kwargs = diagram.call_args.kwargs
    style = kwargs['style']
    assert style.pad == (1,0.5)

    diagram.return_value.save.assert_called_once_with(
        'a.svg',format=None,exclusive=True)


def test_format():
    """
    Output format can be specified on the command line.
    """
    diagram, _ = _run('db/a.db','-f','XYZ')

    diagram.return_value.save.assert_called_once_with(
        'a.xyz',format='xyz',exclusive=True)


def test_yes():
    """
    The --yes option saves with gvdot's exclusive option disabled.
    """
    diagram, _ = _run('db/a.db','-y')

    diagram.return_value.save.assert_called_once_with(
        'a.svg',format=None,exclusive=False)


def test_identifiers():
    """
    SQLite identifiers, including quoted identifiers, are recognized.
    REFERENCES keyword is recognized without regard to case.
    """
    diagram, _ = _run(
        'some.db','-o','-',
        '-l',' order , "order line", [a,b], `a``b`, "a""b", Å$2 ',
        '-r','[order line] ( order_id, "line no" ) ReFerEnces order',
        '-r','x(y) references z')

    kwargs = diagram.call_args.kwargs

    assert kwargs['tables'] == ['order','order line','a,b','a`b','a"b','Å$2']

    refs = kwargs['additional_refs']
    assert [(r._from_table,r._from_cols,r._to_table) for r in refs] == [
        ('order line',('order_id','line no'),'order'),
        ('x',('y',),'z') ]


def test_groups():
    """
    Top-level groups retain command line order.  For equal sets the
    subschema contains the cluster which contains the rank constraint.
    """
    diagram, _ = _run(
        'some.db','-o','-',
        '-s','x',
        '-k','a,b',
        '-c','B,A',
        '-s','a,b','Pair',
        '-c','c,d,e',
        '-k','D,E')

    first, second, third = diagram.call_args.kwargs['groups']

    assert isinstance(first,Subschema)
    assert first._title is None
    assert first._members == ('x',)

    assert isinstance(second,Subschema)
    assert second._title
    assert second._title._content == 'Pair'
    assert second._title._location == 't'

    cluster, = second._members
    assert isinstance(cluster,Cluster)

    rank, = cluster._members
    assert isinstance(rank,SameRank) and rank._members == ('a','b')

    assert isinstance(third,Cluster)
    rank, table = third._members

    assert isinstance(rank,SameRank)
    assert rank._members == ('D','E') and table == 'c'


def test_bad_groups():
    """
    Groups cannot be duplicated, groups have a strict hierarchy, and same-rank
    group members cannot be other groups.
    """
    for args, error in (
            (('-c','a,b','-c','B,A'), 'Duplicate cluster'),
            (('-s','a,b','-k','b,c'), 'conflict'),
            (('-k','a,b','-c','a'),   'cannot be groups')):
        _run('some.db',*args,status=1,error=error)


def test_bad_arguments():
    """
    Command line argument values are checked.
    """
    for args, error in (
            (('-l','a,'), 'a table name'),
            (('-l','[]'), 'non-empty table'),
            (('-l','a b'), 'a comma'),
            (('-r','a b'), 'after the child table'),
            (('-r','a()'), 'a column name'),
            (('-r','a(b'), 'after a column'),
            (('-r','a(b) referencesX c'), 'REFERENCES keyword'),
            (('-r','a(b) references c(d)'), 'end of the reference'),
            (('-t','A','B','C'), 'expected TITLE'),
            (('-t','A','left'), 'LOCATION must be'),
            (('-s','a','A','B','C'), 'expected TABLES'),
            (('-e','missing'), 'stylesheet name'),
            (('-m','1,2,3'), 'expected a number'),
            (('-d','XX'), 'invalid choice'),
            (('--tabl','x'), 'unrecognized arguments')):
        _run('some.db',*args,status=2,error=error)
    _run('-',status=1,error='OUTPUT must be specified')
    _run('some.db','-m','-1',status=1,error='pad')


def test_bom():
    """
    Utf8 input with a byte order mark is permitted.
    """
    diagram, output = _run('-','-o','-', input='\ufeff-- café'.encode())
    source, = diagram.call_args.args
    assert isinstance(source,ScriptText) and source._text == '-- café'
    assert output == b'<svg/>'


def test_stdio():
    """
    The schema definition can be read from standard input as a script.  The
    diagram result can be written to standard output.
    """
    for options, expected in (
            ((),           b'<svg/>'),
            (('-f','gv'),  b'digraph {}'),
            (('-f','png'), b'\x89PNG')):

        diagram, output = _run('-','-o','-',*options,
                               input='-- A Schema'.encode())

        source, = diagram.call_args.args
        assert isinstance(source,ScriptText) and source._text == '-- A Schema'

        assert output == expected
        diagram.return_value.save.assert_not_called()

        if expected == b'<svg/>':
            (diagram.return_value.to_svg
             .assert_called_once_with())
        elif expected == b'digraph {}':
            (diagram.return_value.__str__
             .assert_called_once_with())
        elif expected == b'\x89PNG':
            (diagram.return_value.to_rendered
             .assert_called_once_with(format='png'))
        else:
            assert False, expected



def test_overwrite():
    """
    Overwriting an existing file requires either an interactive confirmation or
    the --yes option.
    """
    with TemporaryDirectory() as directory:

        path = Path(directory)/'out.gv'
        args = ('-o',str(path))

        def require_write(diagram:MagicMock):
            diagram.assert_called_once()
            assert path.read_text() == 'digraph {}'
            path.write_text('canary')

        def require_skip(diagram:MagicMock):
            diagram.assert_called_once()
            assert path.read_text() == 'canary'

        diagram, _ = _run('some.db',*args)
        require_write(diagram)

        diagram, _ = _run('some.db',*args,error='Overwrite')
        require_skip(diagram)

        diagram, _ = _run('some.db',*args,input=b'n\n', error='Overwrite')
        require_skip(diagram)

        diagram, _ = _run('some.db',*args,input=b'y\n', error="Overwrite")
        require_write(diagram)

        diagram, _ = _run('some.db',*args,'--yes')
        require_write(diagram)

        diagram, _ = _run('-',*args,input=b'-- SQL',
                          error='would overwrite', status=1)
        require_skip(diagram)

        diagram, _ = _run('-',*args,'--yes',input=b'-- SQL')
        require_write(diagram)



def test_errors():
    """
    Exceptions are propagated.
    """
    _run('some.db',failure=OSError('unreadable'),status=1,error='unreadable')
    _run('some.db',failure=ProcessException('dot',1,'bad graph\n'),
         status=1,error='bad graph')
