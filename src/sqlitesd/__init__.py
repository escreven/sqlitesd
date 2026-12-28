"""
Generate SQLite schema diagrams.
"""

__version__ = "0.2.2dev1"

__all__ = (
    "Source", "ScriptFile", "ScriptText", "ScriptError",
    "Title", "Group", "Cluster", "Subschema", "SameRank",
    "Reference", "schema_diagram",
    "Location", "Decoration", "Align", "BorderStyle", "RankDir", "ColumnSpec",
    "EdgePath", "EdgeCue", "Pad",
    "Style", "TitleStyle", "ClusterStyle", "SubschemaStyle", "DiagramStyle",
    "Stylesheet"
)

from ._schema import Source, ScriptFile, ScriptText, ScriptError

from ._diagram import (
    Title, Location, Group, Cluster, Subschema, SameRank,
    Reference, schema_diagram,
)

from ._style import (
    Decoration, Align, BorderStyle, RankDir, ColumnSpec,
    EdgePath, EdgeCue, Pad,
    Style, TitleStyle, ClusterStyle, SubschemaStyle, DiagramStyle,
    Stylesheet
)
