"""
Generate SQLite schema diagrams.
"""

__version__ = "0.1.0dev1"

__all__ = (
    "Source", "ScriptError",
    "Title", "Group", "Cluster", "Subschema", "SameRank",
    "Reference", "schema_diagram", "GroupMember",
    "Location", "Decoration", "Align", "BorderStyle", "RankDir", "ColumnSpec",
    "Style", "TitleStyle", "ClusterStyle", "SubschemaStyle", "DiagramStyle",
    "Stylesheet"
)

from ._schema import Source, ScriptError

from ._diagram import (
    Title, Group, Cluster, Subschema, SameRank,
    Reference, schema_diagram, GroupMember,
)

from ._style import (
    Location, Decoration, Align, BorderStyle, RankDir, ColumnSpec,
    Style, TitleStyle, ClusterStyle, SubschemaStyle, DiagramStyle,
    Stylesheet
)
