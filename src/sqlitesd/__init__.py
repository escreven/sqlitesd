"""
Generate SQLite schema diagrams.
"""

__version__ = "0.1.1dev1"

__all__ = (
    "Source", "ScriptError",
    "Title", "Group", "Cluster", "Subschema", "SameRank",
    "Reference", "schema_diagram",
    "Location", "Decoration", "Align", "BorderStyle", "RankDir", "ColumnSpec",
    "EdgePath", "EdgeCue", "Pad",
    "Style", "TitleStyle", "ClusterStyle", "SubschemaStyle", "DiagramStyle",
    "Stylesheet"
)

from ._schema import Source, ScriptError

from ._diagram import (
    Title, Group, Cluster, Subschema, SameRank,
    Reference, schema_diagram,
)

from ._style import (
    Location, Decoration, Align, BorderStyle, RankDir, ColumnSpec,
    EdgePath, EdgeCue, Pad,
    Style, TitleStyle, ClusterStyle, SubschemaStyle, DiagramStyle,
    Stylesheet
)
