from dataclasses import replace

from ._style import (Stylesheet, TitleStyle, ClusterStyle, DiagramStyle,
                     SubschemaStyle)

__all__ = [
    'light', 'dark',
    'light_white', 'light_linen', 'light_honey',
    'dark_black', 'dark_coal', 'dark_onyx',
]


_tablename_font_stack = (
    'Hiragino Maru Gothic ProN, Manjari, Arial Rounded MT, '
    'Calibri, source-sans-pro, ui-rounded, sans-serif')

_subschema_colors = (
    "#0000ff66",
    '#aa000066',
    "#00990066",
    "#8800bb66",
    "#0072aa66",
    "#bb990066",
)

_root_title_style = TitleStyle(
    face='Charter, Cambria, serif',
    align='center', decoration='none')

_light_diagram_title_style = TitleStyle(
    _root_title_style, size=18, color="black")

_light_cluster_title_style = TitleStyle(
    _root_title_style, size=16, color="black")

_light_subschema_title_style = TitleStyle(
    _root_title_style, size=16, face="sans-serif", color="white")

_dark_diagram_title_style = TitleStyle(
    _root_title_style, size=18, color="#cfcfcf")

_dark_cluster_title_style = TitleStyle(
    _root_title_style, size=16, color="#cfcfcf")

_dark_subschema_title_style = TitleStyle(
    _root_title_style, size=16, face="sans-serif", color="#c6c6c6")

_root_cluster_style = ClusterStyle(
    bgcolor="transparent", border_style="none",
    border_width=1.0, border_rounded=False, margin=8.0)

_light_cluster_style = ClusterStyle(
    _root_cluster_style, border_color="black")

_dark_cluster_style = ClusterStyle(
    _root_cluster_style, border_color="#cccccc")

_root_subschema_style = SubschemaStyle()
_root_subschema_style.bgcolor = None

_root_diagram_style = DiagramStyle(
    rankdir            = "LR",
    separation         = 0.5,
    show_indexed       = False,
    full_indicia       = False,
    column_spec        = "all",
    bgcolor            = "transparent",
    border_width       = 1,
    tablename_face     = _tablename_font_stack,
    tablename_size     = 13,
    tableinfo_face     = "sans-serif",
    colname_size       = 10,
    coltype_face       = "sans-serif",
    indicator_size     = 8,
    edge_path          = "free",
    edge_cue           = "arrow",
    edge_width         = 2.0,
    pad                = 0.0555)

_light_diagram_style = DiagramStyle(
    _root_diagram_style,
    border_color       = "black",
    tablename_color    = "#f8d287",
    tablename_bgcolor  = "#554444",
    tableinfo_bgcolor  = "#eeedec",
    colname_color      = "black",
    coltype_color      = "#333388",
    pk_color           = "#0f766e",
    fk_color           = "#9333ea",
    u_color            = "#c2700c",
    g_color            = "#c04b66",
    n_color            = "#4f46e5",
    d_color            = "#0284c7",
    r_color            = "#c04b66",
    edge_color         = "#554444")

_dark_diagram_style = DiagramStyle(
    _root_diagram_style,
    border_color       = "#9999aa",
    tablename_color    = "#dbad6d",
    tablename_bgcolor  = "#2b2c2d",
    tableinfo_bgcolor  = "#232425",
    colname_color      = "#cccccc",
    coltype_color      = "#aaaaff",
    pk_color           = "#128e84",
    fk_color           = "#b03dff",
    u_color            = "#e9860e",
    g_color            = "#e65a7a",
    n_color            = "#665bff",
    d_color            = "#029eef",
    r_color            = "#e65a7a",
    edge_color         = "#a7a7b8")

light = Stylesheet(
    diagram_title_style = _light_diagram_title_style,
    cluster_title_style = _light_cluster_title_style,
    subschema_title_style = _light_subschema_title_style,
    cluster_style = _light_cluster_style,
    subschema_style = _root_subschema_style,
    subschema_colors = _subschema_colors,
    diagram_style = _light_diagram_style,
)

dark = Stylesheet(
    diagram_title_style = _dark_diagram_title_style,
    cluster_title_style = _dark_cluster_title_style,
    subschema_title_style = _dark_subschema_title_style,
    cluster_style = _dark_cluster_style,
    subschema_style = _root_subschema_style,
    subschema_colors = _subschema_colors,
    diagram_style = _dark_diagram_style,
)

def _mod_stylesheet(existing:Stylesheet, **kwargs):
    return replace(existing, diagram_style=DiagramStyle(
        existing.diagram_style, **kwargs))

light_white = _mod_stylesheet(light,bgcolor="white")
light_linen = _mod_stylesheet(light,bgcolor="#edeae0")
light_honey = _mod_stylesheet(light,bgcolor="#f8e2b6")
dark_black  = _mod_stylesheet(dark,bgcolor="black")
dark_coal   = _mod_stylesheet(dark,bgcolor="#1d1d1d")
dark_onyx   = _mod_stylesheet(dark,bgcolor="#353839")

_STYLESHEET_TABLE = {
    'light' : light,
    'light:white' : light_white,
    'light:linen' : light_linen,
    'light:honey' : light_honey,
    'dark' : dark,
    'dark:black' : dark_black,
    'dark:coal' : dark_coal,
    'dark:onyx' : dark_onyx,
}
