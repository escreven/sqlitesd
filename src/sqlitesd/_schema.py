from __future__ import annotations

from collections.abc import Iterator
import os
import re
import sqlite3
from collections import defaultdict
from contextlib import closing
from dataclasses import dataclass
from os import PathLike, fsdecode
from pathlib import Path
from sqlite3 import Connection, complete_statement
from typing import Any


__all__ = ()


type Source = (Connection | tuple[Connection,str] | str | PathLike |
               ScriptFile | ScriptText)
"""
A schema definition source.  A source can be

    1.  An open SQLite connection.  By default, the diagrammer depicts schema
        "main".  If given as a pair, the second element is the name of the
        schema to depict.

    2.  An existing SQLite database file specified as a string or PathLike
        object without extension ``.sql`` or ``.ddl``.  The diagrammer opens
        the database file in read-only mode and depicts its "main" schema.

    3.  A SQLite script file specified as a string or PathLike object with
        extension ``.sql`` or ``.ddl``, or as a :class:`ScriptFile`.  The
        diagrammer reads the script and processes it as described below.

    4.  A :class:`ScriptText` object.  The diagrammer processes the script text
        as described below.

A script can be any input accepted by the SQLite3 CLI including comments, dot
commands, and arbitrary SQL statements.  The diagrammer extracts all CREATE,
DROP and ALTER TABLE statements from the script, executes those statements in a
SQLite ``:memory:`` database, then depicts the resulting schema.
"""

class ScriptFile:
    """
    Identify a file as a SQLite script regardless of extension.
    """
    def __init__(self, file: str | PathLike):
        self._file: str | PathLike = file


class ScriptText:
    """
    Literal SQLite script text.
    """
    def __init__(self, text: str):
        self._text: str = text


class ScriptError(RuntimeError):
    """
    A SQLite script is incorrectly formatted or a script statement failed.

    .. attribute:: lineno
        :type: int

        The script line number of the error.

    .. attribute:: description
        :type: str

        A description of the error.
    """
    lineno      : int
    description : str

    def __init__(self, lineno:int, description:str):
        self.lineno = lineno
        self.description = description

    def __str__(self):
        return (f"Script error for statement on line {self.lineno}: "
                f"{self.description}")

#
# Yield DDL statements from a SQLite script.
#

_PREAMBLE_RE = re.compile(
    r'''('''
    r'''(?:\s+)|'''                     # Whitespace
    r'''(?:--.*?(\n|\Z))|'''            # -- style comment
    r'''(?:/[*].*?[*]/)|'''             # C-style comment
    r'''(?:^[.].*?(\n|\Z))|'''          # .command
    r'''(?:^#.*?(\n|\Z))'''             # hash comment
    r''')+''',
    re.MULTILINE | re.DOTALL)

_DDL_RE = re.compile(r"(?:drop|create|alter)\W", re.I)

def _ddl_statements(script:str) -> Iterator[tuple[int,str]]:

    lineno     = 1
    index      = 0
    end        = len(script)

    while index < end:

        if (match := _PREAMBLE_RE.match(script,index)) is not None:
            next = match.end()
            lineno += script.count('\n', index, next)
            index = next

        brk = index

        while brk < end:
            brk = script.find(';',brk,end)
            brk = end if brk < 0 else brk + 1
            statement = script[index:brk]
            if brk == end or complete_statement(statement):
                if _DDL_RE.match(statement):
                    yield lineno, statement
                lineno += statement.count('\n')
                index = brk
                break

#
# We only load the schema information we need for the diagrammer.  All
# properties are straightforward, except perhaps for these:
#
#    keys:     Tuples of columns which are either the table primary key or over
#              which there exists a complete unique index.
#
#    fk:       The column is a "from column" in at least one foreign key
#
#    indexed:  The column is a primary key column or included in at least one
#              index.  It isn't necessarily the leading column, and the index
#              may be partial.
#
#    unique:   The column is a primary key column or included in a unique
#              index.  Values within the column might not be unique if the
#              including unique indexes are composite or partial.
#

@dataclass(eq=False)
class _Schema:
    tables : dict[str,_Table]

@dataclass(eq=False)
class _Table:
    name       : str
    columns    : dict[str,_Column]
    references : list[_ForeignKey]
    keys       : list[tuple[_Column,...]]

@dataclass(eq=False)
class _Column:
    table     : _Table
    name      : str
    type      : str
    nullable  : bool
    default   : Any
    generated : bool
    rowid     : bool
    pk        : bool
    fk        : bool = False
    indexed   : bool = False
    unique    : bool = False

@dataclass(eq=False)
class _ForeignKey:
    from_table: _Table
    to_table  : _Table
    from_cols : tuple[_Column,...]

    def mandatory(self) -> bool:
        return not any(col.nullable for col in self.from_cols)

    def identifying(self) -> bool:
        return all(col.pk for col in self.from_cols)

    def maxone(self) -> bool:
        from_table = self.from_table
        from_cols = self.from_cols
        if any(all(kcol in from_cols for kcol in key)
               for key in from_table.keys): return True
        return False


#
# SQLite uses ASCII case-insensitive table and column names.  Table and column
# dictionary keys are always ASCII downcased strings.
#

def _fold_name(name: str) -> str:
    return name.translate(_ASCII_LOWER)

_ASCII_LOWER = str.maketrans(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "abcdefghijklmnopqrstuvwxyz",
)


#
# Load the definition of the named schema from the database connection.  The
# caller should wrap the call in a savepoint if another process might update
# the same database concurrently.
#

def _load_inner(conn:Connection, schema_name:str) -> _Schema:

    def query(sql:str, **parameters) -> list[tuple]:
        cursor = conn.cursor()
        try:
            cursor.execute(sql,parameters)
            return cursor.fetchall()
        finally:
            cursor.close()

    #
    # Verify the schema exists.
    #

    if not query("""
            select 1 from pragma_database_list()
            where lower(name) = lower(:schema_name)""",
            schema_name=schema_name):
        raise ValueError(f"Connection has no schema named {schema_name!r}")

    #
    # Load initial table definitions.
    #

    tables:dict[str,_Table] = {
        _fold_name(name):
        _Table(name=name, columns={}, references=[], keys=[])
        for (name,) in query("""
            select name from pragma_table_list()
            where type = 'table' and lower(schema)=lower(:schema_name)
              and not name glob 'sqlite_*'
            order by name""",
            schema_name=schema_name)
    }

    #
    # Load table columns.  Primary keys that alias rowid can never be null,
    # even if they lack a "not null" declaration.  (Normally that is true of
    # all primary key columns, but not for SQLite.)
    #

    for table in tables.values():

        pk_is_rowid = not query("""
            select 1
            from pragma_index_list(:table_name,:schema_name)
            where origin = 'pk'""",
            table_name=table.name, schema_name=schema_name)

        for name, type, notnull, default, pk, hidden in query("""
                select name, type, "notnull", dflt_value, pk, hidden
                  from pragma_table_xinfo(:table_name,:schema_name)""",
                table_name=table.name, schema_name=schema_name):

            column = _Column(
                name=name, table=table, type=type,
                nullable=not (notnull or pk and pk_is_rowid),
                pk=bool(pk), default=default, generated=(hidden in (2,3)),
                rowid=pk and pk_is_rowid)

            if pk:
                column.indexed = True
                column.unique = True

            table.columns[_fold_name(name)] = column

        if (primary := tuple(col for col in table.columns.values() if col.pk)):
            table.keys.append(primary)

    #
    # Load foreign keys.
    #

    for table in tables.values():

        group:dict[int,list[tuple[str,str]]] = defaultdict(list)

        for id, to_table, from_col in query("""
                select id, "table", "from"
                from pragma_foreign_key_list(:table_name,:schema_name)
                """, table_name=table.name, schema_name=schema_name):
            group[id].append((to_table,from_col))

        for id, refs in group.items():

            try:
                to_table = tables[_fold_name(refs[0][0])]
            except KeyError:
                raise RuntimeError(
                    f"Dangling foreign key from {table.name} to {refs[0][0]}")

            from_cols = tuple(table.columns[_fold_name(ref[1])]
                              for ref in refs)

            table.references.append(
                _ForeignKey(from_table=table, to_table=to_table,
                            from_cols=from_cols))

            for from_col in from_cols:
                from_col.fk = True

    #
    # Process indexes.
    #

    for table in tables.values():

        for index_name, unique, partial in query("""
                select name, "unique", partial
                from pragma_index_list(:table_name,:schema_name)""",
                table_name=table.name, schema_name=schema_name):

            icols = []
            expression = False
            for (col_name,) in query("""
                    select name
                    from pragma_index_xinfo(:index_name,:schema_name)
                    where key = 1""",
                    index_name=index_name, schema_name=schema_name):
                if col_name is None:
                    expression = True
                else:
                    column = table.columns[_fold_name(col_name)]
                    column.indexed = True
                    if unique: column.unique = True
                    icols.append(column)

            if unique and not partial and not expression:
                table.keys.append(tuple(icols))

    return _Schema(tables=tables)

#
# Load a schema wrapped in a savepoint with default text and row factories.
#

def _load_with_savepoint(conn:Connection, schema_name:str):
    conn.execute("savepoint _sqlitesd").close()
    save_text_factory = conn.text_factory
    save_row_factory = conn.row_factory
    try:
        conn.text_factory = str
        conn.row_factory = None
        result = _load_inner(conn, schema_name)
    finally:
        conn.row_factory = save_row_factory
        conn.text_factory = save_text_factory
        conn.execute("release _sqlitesd").close()
    return result

#
# Load a schema from the specified source.
#

def _load_schema(source:Source) -> _Schema:

    script:str|None = None

    match source:
        case Connection() as conn:
            return _load_with_savepoint(conn, "main")

        case (Connection() as conn, str() as schema_name):
            return _load_with_savepoint(conn, schema_name)

        case str() | PathLike():
            filepath = Path(source)
            if filepath.suffix in ('.sql', '.ddl'):
                script = filepath.read_text(encoding="utf-8-sig")

        case ScriptFile():
            script = Path(source._file).read_text(encoding="utf-8-sig")

        case ScriptText():
            script = source._text

        case _:
            raise ValueError(f"Invalid source {source!r}")

    if script is not None:
        #
        # We are loading from a script.  Extract the DDL statements (DROP and
        # CREATE) and execute them in a :memory: database, then load that
        # database's schema.
        #

        with closing(sqlite3.connect(":memory:")) as conn:

            for lineno, text in _ddl_statements(script):
                try:
                    conn.execute(text).close()
                except Exception as ex:
                    raise ScriptError(lineno,str(ex))

            return _load_inner(conn, "main")
    else:
        #
        # We are loading from a database file.  We want to open the database in
        # read-only mode, which means we need to use a URI.  (Hard to
        # understand why SQLite doesn't just have that as an option.)
        #
        # Assembly the URI, escaping the database file name.  (While we could
        # use urlib.parse.quote, better to follow the directions in the SQLite
        # documentation.)
        #
        # NOTE: pragma: no cover is required on the if statements below because
        # we measure branch coverage and on Windows the branches are always
        # taken.  (The branches are sometimes taken on Posix because there is a
        # Windows filename test that runs even on on Posix.)
        #

        database = fsdecode(filepath)
        database = database.replace("%","%25")
        database = database.replace("?","%3f")
        database = database.replace("#","%23")

        if os.name == 'nt': # pragma: no cover
            database = database.replace("\\","/")

        database = re.sub("//+","/",database)

        if os.name == 'nt': # pragma: no cover
            if re.match("^[a-zA-Z]:",database):
                database = "/" + database

        uri = f"file:{database}?mode=ro"

        #
        # NOTE: The sqlite3 module autocommit option has a non-obvious meaning.
        # When True, sqlite3 ignores transaction management, falling back to
        # SQLite's default behavior.  (Even Connection.commit() and .rollback()
        # do nothing.)  That's what we want.
        #

        with closing(sqlite3.connect(uri, uri=True, autocommit=True)) as conn:
            return _load_with_savepoint(conn, "main")
