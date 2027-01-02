.. currentmodule:: sqlitesd

.. |br| raw:: html

   <br />

.. _reference-doc:

Programmatic Interface
======================

.. autofunction:: schema_diagram

    See also the :ref:`Dot object discussion <returned_dot_object>` in the
    Overview.

.. autotype:: sqlitesd._schema.Source

.. autoclass:: Reference
    :members:

.. autoclass:: ScriptFile
    :members:

.. autoclass:: ScriptText
    :members:

.. autoclass:: ScriptError
    :show-inheritance:
    :members:


Adornments
----------

.. autoclass:: Title
    :members:

.. autotype:: sqlitesd._diagram.Location

Groups
------

.. autoclass:: Group
    :members:

.. autoclass:: Cluster
    :show-inheritance:
    :members:

.. autoclass:: Subschema
    :show-inheritance:
    :members:

.. autoclass:: SameRank
    :show-inheritance:
    :members:


Styles
------

.. autoclass:: Style
    :members:

.. autoclass:: TitleStyle
    :show-inheritance:
    :members:

.. list-table::
    :header-rows: 0
    :align: center
    :class: wrap-table
    :width: 90%

    * - **face**
      - str
      - Font face of the title
    * - **size**
      - int
      - Font size of the title in points
    * - **color**
      - str
      - Text color of the title
    * - **decoration**
      - :type:`~sqlitesd._style.Decoration`
      - Text decoration of the title
    * - **align**
      - :type:`~sqlitesd._style.Align`
      - Alignment of lines in a multiline text title

.. autoclass:: ClusterStyle
    :show-inheritance:
    :members:

.. list-table::
    :header-rows: 0
    :align: center
    :class: wrap-table
    :width: 90%

    * - **bgcolor**
      - str
      - Background color of the cluster
    * - **border_style**
      - :type:`~sqlitesd._style.BorderStyle`
      - Style of the cluster border
    * - **border_width**
      - float
      - Width of the cluster border in points; can be zero
    * - **border_rounded**
      - bool
      - Cluster borders are rounded if true, rectangular if false
    * - **border_color**
      - str
      - Color of the cluster border
    * - **margin**
      - float
      - Space between the cluster boundary and its contents in points

.. autoclass:: SubschemaStyle
    :show-inheritance:
    :members:

.. list-table::
    :header-rows: 0
    :align: center
    :class: wrap-table
    :width: 90%

    * - **bgcolor**
      - str
      - Background color of the subschema

.. autoclass:: DiagramStyle
    :show-inheritance:
    :members:

.. list-table::
    :header-rows: 0
    :align: center
    :class: wrap-table
    :width: 90%

    * - **rankdir**
      - :type:`~sqlitesd._style.RankDir`
      - Layout direction from parent tables toward child tables
    * - **separation**
      - float
      - Minimum horizontal and vertical separation between tables in inches
    * - **show_indexed**
      - bool
      - Whether to mark indexed columns
    * - **full_indicia**
      - bool
      - Whether to show additional key tags and value traits
    * - **column_spec**
      - :type:`~sqlitesd._style.ColumnSpec`
      - Which table columns to show
    * - **bgcolor**
      - str
      - Background color of the diagram
    * - **border_width**
      - int
      - Width of table borders in points
    * - **border_color**
      - str
      - Color of table borders
    * - **tablename_face**
      - str
      - Font face of table names
    * - **tablename_size**
      - int
      - Font size of table names in points
    * - **tablename_color**
      - str
      - Text color of table names
    * - **tablename_bgcolor**
      - str
      - Background color of table name rows
    * - **tableinfo_face**
      - str
      - Font face of table information details
    * - **tableinfo_bgcolor**
      - str
      - Background color of table information area
    * - **colname_size**
      - int
      - Font size of column names in points
    * - **colname_color**
      - str
      - Default text color of table column details, including column names
    * - **coltype_face**
      - str
      - Font face of column types
    * - **coltype_color**
      - str
      - Text color of column types
    * - **indicator_size**
      - int
      - Font size of key tags and value traits in points
    * - **pk_color**
      - str
      - Color of primary key tags (PK)
    * - **fk_color**
      - str
      - Color of foreign key tags (FK)
    * - **u_color**
      - str
      - Color of unique key tags (U)
    * - **g_color**
      - str
      - Color of generated column traits (G)
    * - **n_color**
      - str
      - Color of nullable column traits (?)
    * - **d_color**
      - str
      - Color of default value traits (D)
    * - **r_color**
      - str
      - Color of ROWID alias traits (R)
    * - **edge_path**
      - :type:`~sqlitesd._style.EdgePath`
      - Routing of foreign key edges
    * - **edge_cue**
      - :type:`~sqlitesd._style.EdgeCue`
      - Notation used at the ends of foreign key edges
    * - **edge_width**
      - float
      - Width of foreign key edges in points
    * - **edge_color**
      - str
      - Color of foreign key edges
    * - **pad**
      - :type:`~sqlitesd._style.Pad`
      - Horizontal and vertical padding around the diagram in inches


Value Types
~~~~~~~~~~~

Types that are used for style property values.

.. autotype:: sqlitesd._style.Decoration
.. autotype:: sqlitesd._style.Align
.. autotype:: sqlitesd._style.BorderStyle
.. autotype:: sqlitesd._style.RankDir
.. autotype:: sqlitesd._style.ColumnSpec
.. autotype:: sqlitesd._style.EdgePath
.. autotype:: sqlitesd._style.EdgeCue

    See the :ref:`edge illustrations <edge_illustrations>` in the Overview.

.. autotype:: sqlitesd._style.Pad


Stylesheets
-----------

.. autoclass:: Stylesheet
    :members:

Predefined Stylesheets
~~~~~~~~~~~~~~~~~~~~~~

Module ``sqlitesd.stylesheets`` provides eight predefined stylesheets:

.. list-table::
    :header-rows: 1
    :align: center

    * - Symbol
      - Name
      - Description
    * - ``light``
      - ``light``
      - Light stylesheet with a transparent background
    * - ``light_white``
      - ``light:white``
      - Light stylesheet with a white background
    * - ``light_linen``
      - ``light:linen``
      - Light stylesheet with a pale linen background (``#edeae0``)
    * - ``light_honey``
      - ``light:honey``
      - Light stylesheet with a pale honey background (``#f8e2b6``)
    * - ``dark``
      - ``dark``
      - Dark stylesheet with a transparent background
    * - ``dark_black``
      - ``dark:black``
      - Dark stylesheet with a black background
    * - ``dark_coal``
      - ``dark:coal``
      - Dark stylesheet with a coal background (``#1d1d1d``)
    * - ``dark_onyx``
      - ``dark:onyx``
      - Dark stylesheet with an onyx background (``#353839``)

These stylesheets are :ref:`illustrated <stylesheets>` in the Overview.

Example Use:

.. code-block:: python

    from sqlitesd import schema_diagram
    from sqlitesd.stylesheets import dark_onyx

    schema_diagram('db/irrigation.sql', stylesheet=dark_onyx).save("irrigation.svg")