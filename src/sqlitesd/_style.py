from __future__ import annotations

from abc import ABC
from copy import copy
from dataclasses import dataclass, replace
from types import EllipsisType
from typing import Literal, Self

from ._util import (_check, _check_choice, _check_color, _check_ge_0,
                    _check_gt_0, _check_str)


__all__ = ()


type Decoration = Literal['bold','italic','underline','overline','none']
"""
Formatting characteristics for titles.
"""

type Align = Literal['left','center','right']
"""
Alignment for multi-line titles.  The group of lines is always centered with
respect to the container, but within the group lines are left aligned, right
aligned, or centered.
"""

type BorderStyle = Literal['solid','dashed','dotted','rounded','none']
"""
Cluster border appearance and shape.  Solid, dashed, and dotted borders are
always rectangular, while rounded borders are solid.  If the cluster has a
visible background, the background will have the same shape as the border.
"""

type RankDir = Literal['TB','LR','BT','RL']
"""
Table layout direction:

* ``TB`` --- Top to bottom
* ``LR`` --- Left to right
* ``BT`` --- Bottom to top
* ``RL`` --- Right to left

The default :class:`DiagramStyle` layout direction is ``LR``, meaning parent
tables are usually to the left of child tables.
"""

type ColumnSpec = Literal['all','keys','refkeys','primarykeys','none']
"""
Which columns to show for tables:

* ``all`` --- All columns (the default)
* ``keys`` --- Columns that have **PK**, **FK**, or **U** key tags
* ``refkeys`` --- Columns that have **PK** or **FK** key tags
* ``primarykeys`` --- Columns that have **PK** key tags
* ``none`` -- Show no columns; only table names appear in the diagram
"""

type EdgePath = Literal['free','orthogonal']
"""
The permitted shape of foreign key edges. ``free`` paths may be complex curves.
``orthogonal`` paths consist only of horizontal and vertical line segments.
"""

type EdgeCue = Literal['arrow','crow']
"""
How edge endpoints are used to communicate characteristics of a foreign key
reference.
"""

type Pad = float | tuple[float,float]
"""
Empty space surrounding all diagram elements in inches.  If given as one value,
that number specifies padding on all sides.  If given as a pair, the first
number specifies padding on the left and right sides, while second specifies
padding on the top and bottom.
"""

class Style(ABC):
    """
    A style is a set of presentation property values giving an application
    control of fonts, colors, borders, margins, padding and other visual
    aspects of a diagram.

    There are :class:`Style` subclasses specific to titles, clusters,
    subschemas, and the diagram itself.  The first initializer argument of each
    subclass is ``base``, an optional style of the same type from which the
    constructed style inherits.

    The default value of a style property is taken from the diagram's
    :class:`Stylesheet` when the diagram is constructed.

    Colors
    ~~~~~~

    Color values are specified as strings, which are either

        * Names such as "red" or "khaki".  The set of color names available are
          those in Graphviz's `X11 color scheme
          <https://graphviz.org/doc/info/colors.html#x11>`_.

        * Three, six, or eight digit hex literals such as "#fa7", "#31B9EF", or
          "#55a0cf66".  Three and six digit literals specify RGB components;
          eight digit literals specify RGBA components.

    Fonts
    ~~~~~

    The set of font faces available is determined by the Graphviz installation.
    The following conservative list is safe: "serif", "sans-serif",
    "monospace", "Times-Roman", "Helvetica" and "Courier".

    Fortunately, Graphviz supports font stacks.  So, one can write

    .. code-block:: python

        style = TitleStyle(face='Charter, Cambria, serif')
    """

    def _inherit(self, base) -> None:
        for name, value in base.__dict__.items():
            if not hasattr(self, name):
                setattr(self, name, value)

    def _replace(self, style:Self|None) -> Self:
        if style is None:
            return self
        result = copy(self)
        for name, value in style.__dict__.items():
            setattr(result,name,value)
        return result


class TitleStyle(Style):

    _face       : str
    _size       : int
    _color      : str
    _decoration : Decoration
    _align      : Align

    def __init__(self, base:TitleStyle|None=None, *,
            face       : str|None        = None,
            size       : int|None        = None,
            color      : str|None        = None,
            decoration : Decoration|None = None,
            align      : Align|None      = None):

        _check_str(face,"face",noneok=True)
        _check_gt_0(size,"size",int|None)
        _check_color(color,"color",noneok=True)
        _check_choice(decoration,"decoration",Decoration,noneok=True)
        _check_choice(align,"align",Align,noneok=True)

        if face       is not None: self._face       = face
        if size       is not None: self._size       = size
        if color      is not None: self._color      = color
        if decoration is not None: self._decoration = decoration
        if align      is not None: self._align      = align

        if base is not None:
            self._inherit(base)


class ClusterStyle(Style):

    _bgcolor      : str
    _border_style : BorderStyle
    _border_width : float
    _border_color : str
    _margin       : float

    def __init__(self, base:ClusterStyle|None=None, *,
            bgcolor      : str|None         = None,
            border_style : BorderStyle|None = None,
            border_width : float|None       = None,
            border_color : str|None         = None,
            margin       : float|None       = None):

        _check_color(bgcolor,"bgcolor",noneok=True)
        _check_choice(border_style,"border_style",BorderStyle,noneok=True)
        _check_ge_0(border_width,"border_width",float|int|None)
        _check_color(border_color,"border_color",noneok=True)
        _check_ge_0(margin,"margin",float|int|None)

        if bgcolor      is not None: self._bgcolor      = bgcolor
        if border_style is not None: self._border_style = border_style
        if border_width is not None: self._border_width = border_width
        if border_color is not None: self._border_color = border_color
        if margin       is not None: self._margin       = margin

        if base is not None:
            self._inherit(base)


class SubschemaStyle(Style):

    _bgcolor : str | None

    def __init__(self, base:SubschemaStyle|None=None, *,
            bgcolor : str|None = None):

        _check_color(bgcolor,"bgcolor",noneok=True)

        if bgcolor is not None: self._bgcolor = bgcolor

        if base is not None:
            self._inherit(base)


class DiagramStyle(Style):

    _rankdir           : RankDir
    _separation        : float
    _show_indexed      : bool
    _full_indicia      : bool
    _column_spec       : ColumnSpec
    _bgcolor           : str
    _border_width      : int
    _border_color      : str
    _tablename_face    : str
    _tablename_size    : int
    _tablename_color   : str
    _tablename_bgcolor : str
    _tableinfo_face    : str
    _tableinfo_bgcolor : str
    _colname_size      : int
    _colname_color     : str
    _coltype_face      : str
    _coltype_color     : str
    _indicator_size    : int
    _pk_color          : str
    _fk_color          : str
    _u_color           : str
    _g_color           : str
    _n_color           : str
    _d_color           : str
    _r_color           : str
    _edge_path         : EdgePath
    _edge_cue          : EdgeCue
    _edge_width        : float
    _edge_color        : str
    _pad               : Pad

    def __init__(self, base:DiagramStyle|None=None, *,
            rankdir          : RankDir|None     = None,
            separation       : float|None       = None,
            show_indexed     : bool|None        = None,
            full_indicia     : bool|None        = None,
            column_spec      : ColumnSpec|None  = None,
            bgcolor          : str|None         = None,
            border_width     : int|None         = None,
            border_color     : str|None         = None,
            tablename_face   : str|None         = None,
            tablename_size   : int|None         = None,
            tablename_color  : str|None         = None,
            tablename_bgcolor: str|None         = None,
            tableinfo_face   : str|None         = None,
            tableinfo_bgcolor: str|None         = None,
            colname_size     : int|None         = None,
            colname_color    : str|None         = None,
            coltype_face     : str|None         = None,
            coltype_color    : str|None         = None,
            indicator_size   : int|None         = None,
            pk_color         : str|None         = None,
            fk_color         : str|None         = None,
            u_color          : str|None         = None,
            g_color          : str|None         = None,
            n_color          : str|None         = None,
            d_color          : str|None         = None,
            r_color          : str|None         = None,
            edge_path        : EdgePath|None    = None,
            edge_cue         : EdgeCue|None     = None,
            edge_width       : float|None       = None,
            edge_color       : str|None         = None,
            pad              : float|tuple[float,float]|None = None):

        _check_choice(rankdir,"rankdir",RankDir,noneok=True)
        _check_gt_0(separation,"separation",float|int|None)
        _check(show_indexed,"show_indexed",bool|None)
        _check(full_indicia,"full_indicia",bool|None)
        _check_choice(column_spec,"column_spec",ColumnSpec,noneok=True)
        _check_color(bgcolor,"bgcolor",noneok=True)
        _check_ge_0(border_width,"border_width",int|None)
        _check_color(border_color,"border_color",noneok=True)
        _check_str(tablename_face,"tablename_face",noneok=True)
        _check_gt_0(tablename_size,"tablename_size",int|None)
        _check_color(tablename_color,"tablename_color",noneok=True)
        _check_color(tablename_bgcolor,"tablename_bgcolor",noneok=True)
        _check_str(tableinfo_face,"tableinfo_face",noneok=True)
        _check_color(tableinfo_bgcolor,"tableinfo_bgcolor",noneok=True)
        _check_gt_0(colname_size,"colname_size",int|None)
        _check_color(colname_color,"colname_color",noneok=True)
        _check_str(coltype_face,"coltype_face",noneok=True)
        _check_color(coltype_color,"coltype_color",noneok=True)
        _check_gt_0(indicator_size,"indicator_size",int|None)
        _check_color(pk_color,"pk_color",noneok=True)
        _check_color(fk_color,"fk_color",noneok=True)
        _check_color(u_color,"u_color",noneok=True)
        _check_color(g_color,"g_color",noneok=True)
        _check_color(n_color,"n_color",noneok=True)
        _check_color(d_color,"d_color",noneok=True)
        _check_color(r_color,"r_color",noneok=True)
        _check_choice(edge_path,"edge_path",EdgePath,noneok=True)
        _check_choice(edge_cue,"edge_cue",EdgeCue,noneok=True)
        _check_ge_0(edge_width,"edge_width",float|int|None)
        _check_color(edge_color,"edge_color",noneok=True)
        match pad:
            case (xpad, ypad):
                _check_ge_0(xpad,"pad x",float|int)
                _check_ge_0(ypad,"pad y",float|int)
            case (_,), (_, _, *_):
                raise ValueError("pad must be a single value or a pair")
            case _:
                _check_ge_0(pad,"pad",float|int|None)

        if rankdir           is not None: self._rankdir        = rankdir
        if separation        is not None: self._separation     = separation
        if show_indexed      is not None: self._show_indexed   = show_indexed
        if full_indicia      is not None: self._full_indicia   = full_indicia
        if column_spec       is not None: self._column_spec    = column_spec
        if bgcolor       is not None: self._bgcolor    = bgcolor
        if border_width      is not None: self._border_width   = border_width
        if border_color      is not None: self._border_color   = border_color
        if tablename_face    is not None: self._tablename_face = tablename_face
        if tablename_size    is not None: self._tablename_size = tablename_size
        if tablename_color   is not None:
            self._tablename_color = tablename_color
        if tablename_bgcolor is not None:
            self._tablename_bgcolor = tablename_bgcolor
        if tableinfo_face    is not None: self._tableinfo_face = tableinfo_face
        if tableinfo_bgcolor is not None:
            self._tableinfo_bgcolor = tableinfo_bgcolor
        if colname_size      is not None: self._colname_size   = colname_size
        if colname_color     is not None: self._colname_color  = colname_color
        if coltype_face      is not None: self._coltype_face   = coltype_face
        if coltype_color     is not None: self._coltype_color = coltype_color
        if indicator_size    is not None: self._indicator_size = indicator_size
        if pk_color          is not None: self._pk_color       = pk_color
        if fk_color          is not None: self._fk_color       = fk_color
        if u_color           is not None: self._u_color        = u_color
        if g_color           is not None: self._g_color        = g_color
        if n_color           is not None: self._n_color        = n_color
        if d_color           is not None: self._d_color        = d_color
        if r_color           is not None: self._r_color        = r_color
        if edge_path         is not None: self._edge_path      = edge_path
        if edge_cue          is not None: self._edge_cue       = edge_cue
        if edge_width        is not None: self._edge_width     = edge_width
        if edge_color        is not None: self._edge_color     = edge_color
        if pad               is not None: self._pad            = pad

        if base is not None:
            self._inherit(base)


@dataclass(eq=False, slots=True, frozen=True)
class Stylesheet:
    """
    A collection of style defaults.

    Stylesheet styles define values for every style property.  When
    :func:`schema_diagram` requires a property value for an element, it takes
    it from a stylesheet if no value was provided through a style.

    :param diagram_title_style: Diagram title defaults.

    :param cluster_title_style: :class:`Cluster` title defaults.

    :param subschema_title_style: :class:`Subschema` title defaults.

    :param cluster_style: :class:`Cluster` style defaults.

    :param subschema_style: :class:`Subschema` style defaults.

    :param subschema_colors: A palette of colors used for default
        :class:`Subschema` background colors.  :func:`schema_diagram` rotates
        through these colors as it encounters subschemas without styled
        backgrounds.

    :param diagram_style: Diagram style defaults.
    """
    diagram_title_style   : TitleStyle
    cluster_title_style   : TitleStyle
    subschema_title_style : TitleStyle
    cluster_style         : ClusterStyle
    subschema_style       : SubschemaStyle
    subschema_colors      : tuple[str,...]
    diagram_style         : DiagramStyle
