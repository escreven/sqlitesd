from __future__ import annotations
import sqlite3
from contextlib import closing
from utility import DB, expect_ex
from sqlitesd import ScriptError, ScriptFile, ScriptText
from sqlitesd._schema import _load_schema


def test_sources():
    """
    Schemas can be loaded from databases, script files, and script texts.
    """
    script = DB/"onetable.sql"
    for source in (DB/"onetable.db", str(script), ScriptFile(script),
                   ScriptText(script.read_text())):

        tables = _load_schema(source).tables
        assert list(tables) == ['example']

        table = tables['example']
        assert table.name == 'example'

        for name, col in table.columns.items():
            assert col.table is table and col.name == name

        assert [(c.name,c.type,c.nullable,c.pk,c.rowid,c.fk,c.unique,c.indexed)
                for c in table.columns.values()] == [
            ('one',   'INTEGER',False,True, True, False,True, True),
            ('two',   'INTEGER',False,False,False,True, False,False),
            ('three', 'TEXT',   True, False,False,False,True, True),
            ('four',  'TEXT',   True, False,False,False,False,False),
            ('five',  'TEXT',   True, False,False,False,False,False),
            ('six',   'TEXT',   True, False,False,True, True, True)]

        assert table.columns['four'].default == "'some value'"

        assert [c.name for c in table.columns.values()
                if c.generated] == ['five']

        assert len(table.references) == 2
        for ref in table.references:
            assert ref.from_table is ref.to_table is table


def test_composite_keys():
    """
    Keys can be composite.
    """
    for file in ('registration.db','registration.sql'):
        tables = _load_schema(DB/file).tables
        table = tables['satisfier']
        assert tuple(table.columns.values()) in table.keys
        assert len(table.references) == 2
        refs = {ref.to_table.name: ref for ref in table.references}
        ref = refs['prerequisite']
        assert ref.from_table is table
        assert ref.to_table is tables['prerequisite']
        assert ref.from_cols == (table.columns['course_id'],
                                 table.columns['prereq_no'])
        assert refs['course'].from_cols == (table.columns['satisfier_id'],)
        assert all(c.pk and c.fk and not c.rowid
                   for c in table.columns.values())


def test_indexes():
    """
    A partial unique index or one including an expression marks its
    columns as indexed and unique, but does not establish a key.
    """
    tables = _load_schema(DB/"uref.sql").tables
    for name in ('child1','child2'):
        table = tables[name]
        for column in ('parent_a','parent_c'):
            col = table.columns[column]
            assert col.indexed and col.unique and col.fk
            assert ((col,) in table.keys) == (name == 'child1')
    person = _load_schema(DB/"person.sql").tables['person']
    for name in ('family_name','middle_name','given_name'):
        col = person.columns[name]
        assert col.indexed and not col.unique


def test_script():
    """
    Scripts may contain arbitrary whitespace, dot comments, script comments,
    SQL comments, and SQL statements of all kinds.  The final SQL statement
    need not end in a semicolon.
    """
    tables = _load_schema(DB/"challenging.sql").tables
    assert set(tables) == {'t1','t2'}
    table = tables['t1']
    assert list(table.columns) == ['a','b','c']
    assert table.columns['b'].unique
    ref, = table.references
    assert ref.to_table is tables['t2']
    assert ref.from_cols == (table.columns['a'],)


def test_script_error():
    """
    DDL statement errors in scripts are reported.
    """
    ex = expect_ex(ScriptError,lambda: _load_schema(DB/"bad.sql"))
    assert ex.lineno == 12 and ex.description
    assert str(ex) == f"Script error for statement on line 12: {ex.description}"


def test_attached():
    """
    Script ATTACH statements in scripts are not executed so DDL statements
    referencing the resulting schema fail.
    """
    ex = expect_ex(ScriptError,lambda: _load_schema(DB/"attached.sql"))
    assert ex.lineno == 9
    assert "attached" in ex.description


def test_alter():
    """
    ALTER statements in scripts are executed.
    """
    tables = _load_schema(DB/"alter.sql").tables
    assert set(tables) == {'final'}
    table = tables['final']
    cols = table.columns
    assert set(cols) == {'one', 'second', 'four'}
    assert not cols['second'].nullable
    assert cols['four'].type == 'decimal(6,2)'
    assert cols['four'].nullable


def test_connection():
    """
    Schemas can be loaded from connections, and loading a schema through a
    connection leaves the caller's transaction and factories unchanged.
    """
    with closing(sqlite3.connect(':memory:')) as conn:
        conn.executescript((DB/"person.sql").read_text())
        conn.execute("attach ? as Other", (str(DB/"onetable.db"),))
        conn.execute("begin")
        conn.row_factory = sqlite3.Row
        conn.text_factory = bytes
        assert (set(_load_schema(conn).tables) ==
                {'person','student','instructor'})
        assert conn.in_transaction
        assert conn.row_factory is sqlite3.Row and conn.text_factory is bytes
        assert list(_load_schema((conn,'OTHER')).tables) == ['example']
        ex = expect_ex(ValueError,lambda: _load_schema((conn,'absent')))
        assert 'absent' in str(ex)
        conn.execute("drop table person")
        ex = expect_ex(RuntimeError,lambda: _load_schema(conn))
        assert 'Dangling foreign key' in str(ex) and 'person' in str(ex)
        assert conn.row_factory is sqlite3.Row and conn.text_factory is bytes
        conn.rollback()
        assert 'person' in _load_schema(conn).tables


def test_bad_source():
    """
    Schema sources are validated.
    """
    expect_ex(ValueError,lambda: _load_schema(123))  #type:ignore
    expect_ex(sqlite3.OperationalError,lambda: _load_schema(DB/"absent.db"))


def test_uris():
    """
    Database URIs are formed correctly.
    """
    from unittest.mock import patch
    connect = sqlite3.connect
    with patch('sqlite3.connect') as open_db:
        for filename, uri in (
                (r'db/onetable.db', 'file:db/onetable.db?mode=ro'),
                (r'/etc/db/S%#?E.db', 'file:/etc/db/S%25%23%3fE.db?mode=ro')):
            with closing(connect(DB/"onetable.db")) as conn:
                open_db.return_value = conn
                assert list(_load_schema(filename).tables) == ['example']
                open_db.assert_called_once_with(uri,uri=True,autocommit=True)
                open_db.reset_mock()


def test_windows_uris():
    """
    Database URIs are formed correctly given Windows filenames.  (Courtesy of
    monkey patching, this test runs on all platforms.)
    """
    from unittest.mock import patch
    connect = sqlite3.connect
    with (patch('sqlitesd._schema.os') as platform,
          patch('sqlite3.connect') as open_db):
        platform.name = 'nt'
        for filename, uri in (
                (r'db\\onetable.db', 'file:db/onetable.db?mode=ro'),
                (r'C:\db\S%#?E.db', 'file:/C:/db/S%25%23%3fE.db?mode=ro')):
            with closing(connect(DB/"onetable.db")) as conn:
                open_db.return_value = conn
                assert list(_load_schema(filename).tables) == ['example']
                open_db.assert_called_once_with(uri,uri=True,autocommit=True)
                open_db.reset_mock()
