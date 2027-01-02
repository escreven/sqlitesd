from __future__ import annotations

import html
from abc import ABC, abstractmethod
from collections.abc import Iterable
from typing import Literal

from gvdot import Block, Dot, Markup
from gvdot.markup import BR, HR, TD, TR, Bold, Entity, Font, Italic, Overline
from gvdot.markup import Span, TextContent, TextOrTableContent, Underline
from gvdot.markup import Table as HtmlTable
from gvdot.markup import with_line_breaks

from ._schema import Source, _ForeignKey, _Schema, _Table, _fold_name
from ._schema import _load_schema
from ._style import Stylesheet, ClusterStyle, DiagramStyle
from ._style import SubschemaStyle, TitleStyle
from ._check import _check, _check_choice, _check_iter
from .stylesheets import light

__all__ = ()

##############################################################################
#                                  ADORNMENTS
##############################################################################

class Title:
    """
    A visible label for a diagram, cluster, or subschema.

    :param content: The label content.  Normally this is simply a string, but
        it can be Graphviz HTML markup managed by gvdot.  If the content is a
        :type:`str`, and it consists of multiple text items separated by
        newlines, each text item will appear on a separate line in the diagram.

    :param location: Where to put the label, either 't' for top or 'b' for
        bottom.

    :param style: Optional styling for the title.
    """
    __slots__ = "_content", "_location", "_style"

    _content  : TextOrTableContent
    _location : Location
    _style    : TitleStyle|None

    def __init__(self, content:TextOrTableContent, *,
                 location:Location='t', style:TitleStyle|None=None):

        _check(content,"content",TextOrTableContent.__value__)
        _check_choice(location,"location",Location)

        self._content  = content
        self._location = location
        self._style    = style


    def _markup(self, content:TextOrTableContent,
                default:TitleStyle) -> TextOrTableContent:

        style = default.refine(self._style)

        if isinstance(content,str):
            content = with_line_breaks(content,align=style.align)

        match style.decoration:
            case "bold"      : content = Bold(content)
            case "italic"    : content = Italic(content)
            case "underline" : content = Underline(content)
            case "overline"  : content = Overline(content)

        return Font(content, color=style.color,
                    face=style.face, point_size=style.size)


type Location = Literal['t','b']
"""
Where to place a title with respect to its container, either 't' (top) or 'b'
(bottom).
"""

class Group(ABC):
    """
    A collection of tables used to improve layout or call attention to a
    logical connection between tables.  A table can be a direct member of at
    most one group, and every table in a group must exist in the schema.
    :class:`Cluster` and :class:`Subschema` groups can have both table and
    :class:`Group` members.
    """
    __slots__ = "_members"
    _members : tuple[Group|str,...]

    @abstractmethod
    def _set_attrs(self, block:Block, cx:_GroupContext
                   ) -> None: ... # pragma: no cover

    def _add_to(self, parent:Block, cx:_GroupContext) -> None:

        block = parent.subgraph()
        self._set_attrs(block,cx)

        schema  = cx.schema
        include = cx.include
        placed  = cx.placed
        for member in self._members:
            if isinstance(member,str):
                if (table := schema.tables.get(_fold_name(member))) is None:
                    raise ValueError(
                        f"Group member {member} is not a schema table")
                if table not in include:
                    continue
                if table in placed:
                    raise ValueError(f"Table {member} in multiple groups")
                block.node(table.name)
                placed.add(table)
            else:
                member._add_to(block,cx)


def _check_member(member):
    match member:
        case str():
            if not member:
                raise ValueError(f"Member {member} must not be empty")
        case Group():
            pass
        case _:
            raise ValueError(f"Member {member} is not a str or Group")


class _GroupContext:
    __slots__ = ("schema", "include", "placed", "stylesheet",
                 "subschema_colors", "subschema_index")

    def __init__(self, schema:_Schema, include:set[_Table],
                 stylesheet:Stylesheet):
        self.schema           = schema
        self.include          = include
        self.placed           = set[_Table]()
        self.stylesheet       = stylesheet
        self.subschema_colors = stylesheet.subschema_colors
        self.subschema_index  = 0


class Cluster(Group):
    """
    A group whose members are placed together.  By default, a cluster has no
    visible manifestation other than the effect it has on the diagram layout,
    but it can be given a title, a border, and a background color.

    :param members: Table names and nested groups.

    :param style: Optional styling for the cluster.

    :param title: An optional cluster title.
    """
    __slots__ = "_style", "_title"

    _style : ClusterStyle|None
    _title : Title|None

    def __init__(self, *members:str|Group,
                 style:ClusterStyle|None=None,
                 title:Title|None=None):

        members = _check_iter(members,_check_member)
        _check(style,"style",ClusterStyle|None)
        _check(title,"title",Title|None)

        self._members  = members
        self._style = style
        self._title = title

    def _set_attrs(self, block:Block, cx:_GroupContext) -> None:

        style = cx.stylesheet.cluster_style.refine(self._style)

        block.graph(cluster=True, peripheries=0, style="solid",
                    margin=style.margin, bgcolor=style.bgcolor)

        border_style   = style.border_style
        border_rounded = style.border_rounded

        if border_style != 'none' or border_rounded:
            border_width = style.border_width
            if border_style == 'none':
                border_style = 'solid,rounded'
                border_width = 0
            elif border_rounded:
                border_style += ",rounded"
            block.graph(penwidth=border_width, pencolor=style.border_color,
                        style=border_style, peripheries=1)

        if (title := self._title) is not None:
            block.graph(label=title._markup(
                title._content, cx.stylesheet.cluster_title_style),
                labelloc=title._location)


class Subschema(Group):
    """
    A group whose members are placed together in a shaded area with rounded
    corners.

    :param members: Table names and nested groups.

    :param style: Optional styling for the subschema.  If no background color
        is specified by the style or stylesheet, colors are assigned cyclically
        from the stylesheet's subschema colors.

    :param title: An optional subschema title.

    While clusters can be styled to have the same appearance as subschemas,
    :class:`Subschema` is a convenient shortcut.
    """
    __slots__ = "_style", "_title"

    _style : SubschemaStyle|None
    _title : Title|None

    def __init__(self, *members:str|Group,
                 style:SubschemaStyle|None=None,
                 title:Title|None=None):

        members = _check_iter(members,_check_member)
        _check(style,"style",SubschemaStyle|None)
        _check(title,"title",Title|None)

        self._members  = members
        self._style = style
        self._title = title

    def _set_attrs(self, block:Block, cx:_GroupContext) -> None:

        style = cx.stylesheet.subschema_style.refine(self._style)

        if style.bgcolor is None:
            colors = cx.subschema_colors
            bgcolor = colors[cx.subschema_index % len(colors)]
            cx.subschema_index += 1
        else:
            bgcolor = style.bgcolor

        block.graph(cluster=True, peripheries=1, style="rounded",
                    penwidth=0, margin=20.0, bgcolor=bgcolor)

        if (title := self._title) is not None:
            block.graph(label=title._markup(
                title._content, cx.stylesheet.subschema_title_style),
                labelloc=title._location)


class SameRank(Group):
    """
    A group of tables placed on the same rank.  Ranks are columns in a
    left-to-right or left-to-right layout, and rows otherwise.

    :param members: Table names.
    """
    __slots__ = ()

    #
    # NOTE: For SameRank members can only be table names since "rank=same"
    # can't be overridden in a subgraph.
    #

    def __init__(self, *members:str):
        for member in members:
            match member:
                case str() if member:
                    pass
                case Group():
                    raise ValueError(
                        "SameRank members cannot be groups")
                case _:
                    raise ValueError(
                        "SameRank members must be table name strings")
        self._members = members

    def _set_attrs(self, block:Block, stylesheet:Stylesheet) -> None:
        block.graph(rank="same", cluster=False)


##############################################################################
#                                GENERATION
##############################################################################


class Reference:
    """
    An additional foreign key reference.

    :param from_table: The name of the referencing (child) table.

    :param from_cols: The referencing column names.

    :param to_table: The name of the referenced (parent) table.

    :raises ValueError: ``from_cols`` is empty.

    While in a database schema a foreign key constraint can include referenced
    column names, those names don't appear in the diagram, and therefore are
    not needed for :class:`Reference` objects.
    """

    _from_table : str
    _from_cols  : tuple[str,...]
    _to_table   : str

    def __init__(self, from_table:str, from_cols:Iterable[str], to_table:str):
        if not (from_cols := tuple(from_cols)):
            raise ValueError("There must be at least one referencing column")
        self._from_table = from_table
        self._from_cols = from_cols
        self._to_table = to_table

    def _add_to_schema(self, schema:_Schema):

        def lookup[T](d:dict[str,T], name:str, what:str, scope:str) -> T:
            try:
                return d[_fold_name(name)]
            except KeyError:
                raise RuntimeError(f"{what} {name!r} is not in {scope}")

        from_table = lookup(schema.tables, self._from_table,
                            "Table", "the schema")

        from_cols = tuple(
            lookup(from_table.columns, from_col, "Column", self._from_table)
            for from_col in self._from_cols)

        to_table = lookup(schema.tables, self._to_table,
                          "Table", "the schema")

        from_table.references.append(_ForeignKey(
            from_table=from_table, from_cols=from_cols,
            to_table=to_table))
        for col in from_cols:
            col.fk = True


def _table_markup(table:_Table, style:DiagramStyle) -> Markup:

    show_indexed      = style.show_indexed
    full_indicia      = style.full_indicia
    column_spec       = style.column_spec
    border_width      = style.border_width
    border_color      = style.border_color
    tablename_face    = style.tablename_face
    tablename_size    = style.tablename_size
    tablename_color   = style.tablename_color
    tablename_bgcolor = style.tablename_bgcolor
    tableinfo_face    = style.tableinfo_face
    tableinfo_bgcolor = style.tableinfo_bgcolor
    colname_size      = style.colname_size
    colname_color     = style.colname_color
    coltype_face      = style.coltype_face
    coltype_color     = style.coltype_color
    indicator_size    = style.indicator_size
    pk_color          = style.pk_color
    fk_color          = style.fk_color
    u_color           = style.u_color
    g_color           = style.g_color
    n_color           = style.n_color
    d_color           = style.d_color
    r_color           = style.r_color

    html_table = HtmlTable(
        cellspacing=0, cellborder=0, border=border_width, color=border_color,
        bgcolor=tablename_bgcolor if column_spec == 'none' else tableinfo_bgcolor)

    html_table.add(TR(
        TD(Font(table.name, point_size=tablename_size,
                color=tablename_color, face=tablename_face),
           colspan=(1 if column_spec == "none" else 5 if show_indexed else 4),
           bgcolor=tablename_bgcolor)))

    if column_spec == "none":
        return html_table

    def indicate(indicia:list[TextContent], text:str, color:str, present:bool):
        if present and (not indicia or full_indicia):
            if indicia: indicia.append(
                Font(Entity("middot"), point_size=indicator_size))
            indicia.append(Font(Bold(text), color=color,
                                point_size=indicator_size))

    first_row = True
    for col in table.columns.values():

        match column_spec:
            case 'keys' if not (col.pk or col.fk or col.unique): continue
            case 'refkeys' if not (col.pk or col.fk): continue
            case 'primarykeys' if not col.pk: continue

        if first_row:
            html_table.add(HR())
            first_row = False

        tags = []
        indicate(tags, "PK", pk_color, col.pk)
        indicate(tags, "FK", fk_color, col.fk)
        indicate(tags, "U",  u_color,  not col.pk and col.unique)
        if not tags: tags.append(Font(" ",point_size=indicator_size))

        traits = []
        indicate(traits, "R", r_color, col.rowid)
        indicate(traits, "G", g_color, col.generated)
        indicate(traits, "D", d_color, col.default is not None)
        indicate(traits, "?", n_color, col.nullable)
        if not traits: traits.append(Font(" ",point_size=indicator_size))

        if full_indicia:
            tag   = Span(*tags)
            trait = Span(*reversed(traits))
        else:
            tag   = tags[0]
            trait = traits[0]

        coltype = col.type
        if not coltype: coltype = " "

        tr = TR()

        if show_indexed:
            tr.add(TD(Font(
                Entity(8982) if col.indexed else " ",
                point_size=9)))

        tr.add(
            TD(tag, align="left"),
            TD(Font(col.name + " ", point_size=colname_size), align="left"),
            TD(Font(coltype, face=coltype_face, point_size=8,
                    color=coltype_color),
               align="left"),
            TD(trait, align="left"))

        html_table.add(tr)

    return Font(html_table, face=tableinfo_face, color=colname_color)


_base_theme = Dot()
_base_theme.graph(nodesep=0.5)
_base_theme.edge_default(dir="both")
_base_theme.node_default(shape="plain")
_base_theme.edge_role("identifying", style="solid")
_base_theme.edge_role("nonidentifying", style="dashed")

_arrow_theme = Dot().use_theme(_base_theme)
_arrow_theme.edge_role("mandatory", arrowtail="normal")
_arrow_theme.edge_role("optional", arrowtail="onormal")
_arrow_theme.edge_role("maxone", arrowhead="nonetee")
_arrow_theme.edge_role("maxstar", arrowhead="none")

_crow_theme = Dot().use_theme(_base_theme)
_crow_theme.edge_role("mandatory", arrowtail="none")
_crow_theme.edge_role("optional", arrowtail="odot")
_crow_theme.edge_role("maxone", arrowhead="nonetee")
_crow_theme.edge_role("maxstar", arrowhead="crow")

def schema_diagram(source:Source, *,
                   title:Title|None=None,
                   groups:Iterable[Group]|None=None,
                   tables:Iterable[str]|None=None,
                   style:DiagramStyle|None=None,
                   stylesheet:Stylesheet|None=None,
                   additional_refs:Iterable[Reference]|None=None,
                   ) -> Dot:
    """
    Generate a SQLite database schema diagram.

    :param source: The source of the schema definition.

    :param title: An optional diagram title.

    :param groups: Possibly nested groups of tables.  Groups affect layout and
        some types of groups may be styled.  By default, there are no groups.

    :param tables: Tables to include in the diagram.  By default, all tables
        are included.  While all tables in groups must exist in the schema, it
        is not an error if a group contains a table that is not included in
        ``tables``.

    :param style: Optional styling for the diagram.

    :param stylesheet: A collection of style defaults.  If not given,
        :func:`schema_diagram` uses the predefined stylesheet ``light``.

    :param additional_refs: Additional foreign key references to include in the
        diagram.

    :return: A gvdot :class:`~gvdot.Dot` object.

    :raises ValueError: An argument is invalid, a ``source`` schema does not
        exist, a table in ``tables`` does not exist, or a table belongs to
        multiple groups.

    :raises TypeError: A non-iterable is supplied for ``groups``,
        ``tables``, or ``additional_refs``.

    :raises OSError: A SQL script cannot be opened or read.

    :raises ScriptError: A DDL statement in a SQL script failed.

    :raises sqlite3.Error: SQLite cannot open the database or read its schema.

    :raises RuntimeError: A foreign key defined in the loaded schema refers to
        a missing table, or an additional reference names a missing table or
        column.
    """

    if not stylesheet:
        stylesheet = light

    _check(title,"title",Title|None)
    _check(style,"style",DiagramStyle|None)
    _check(stylesheet,"stylesheet",Stylesheet)

    groups = _check_iter(groups, lambda group:
                         _check(group, "group", Group))

    if tables is not None:
        tables = _check_iter(tables, lambda table:
                            _check(table, "table", str))

    additional_refs = _check_iter(additional_refs, lambda ref:
                                  _check(ref, "reference", Reference))

    schema = _load_schema(source)

    for ref in additional_refs:
        ref._add_to_schema(schema)

    style = stylesheet.diagram_style.refine(style)

    dot = Dot(directed=True, multigraph=True).use_theme(
        _crow_theme if style.edge_cue == 'crow' else _arrow_theme)

    dot.edge_default(penwidth=style.edge_width,
                     color=style.edge_color)

    if style.edge_path == 'orthogonal':
        dot.graph(splines="ortho")

    dot.graph(rankdir=style.rankdir, bgcolor=style.bgcolor,
              nodesep=style.separation, ranksep=style.separation,
              pad=(f"{style.pad[0]},{style.pad[1]}"
                   if isinstance(style.pad,tuple) else
                   style.pad))

    if title is not None:
        dot.graph(label=title._markup(
            title._content, stylesheet.diagram_title_style),
            labelloc=title._location)

    if tables is None:
        include = set(schema.tables.values())
    else:
        include = set()
        for name in tables:
            if (table := schema.tables.get(_fold_name(name))) is None:
                raise ValueError(f"Specified table {name} is not in schema")
            include.add(table)

    if groups:
        cx = _GroupContext(schema,include,stylesheet)
        for group in groups:
            group._add_to(dot,cx)

    for table in schema.tables.values():
        if table not in include: continue
        dot.node(table.name, label=_table_markup(table,style))

    for table in schema.tables.values():
        if table not in include: continue
        for fk in table.references:
            if fk.to_table not in include: continue
            tooltip = html.escape(
                f"{table.name}({", ".join(col.name for col in fk.from_cols)})")
            dot.edge(fk.to_table.name, table.name, role=(
                ("mandatory" if fk.mandatory() else "optional"),
                ("identifying" if fk.identifying() else "nonidentifying"),
                ("maxone" if fk.maxone() else "maxstar")),
                tooltip=tooltip)

    return dot
