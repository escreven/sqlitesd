.. currentmodule:: sqlitesd

.. |br| raw:: html

   <br />

.. |nbsp| unicode:: U+00A0
   :trim:

Overview
========

Package sqlitesd generates schema diagrams depicting tables and foreign key
references between those tables.  The definitions of those tables and foreign
keys are loaded from either a SQLite database or a SQLite script.  When loading
from a SQLite script, sqlitesd extracts and executes all CREATE, DROP, and
ALTER TABLE statements in a ``:memory:`` database then produces a diagram from
the resulting schema.  Other script content such as comments, dot commands, and
other SQL statements are ignored.

Tables
------

The diagram below depicts tables ``zone`` and ``emitter`` from an irrigation
system schema, including the foreign key reference between them.

.. image:: _static/diagrams/tables1.*
    :align: center
    :alt: Two example tables

|BR| It can be generated from the command line and programmatically with

.. code-block:: bash

    python3 -m sqlitesd db/irrigation.sql -o tables1.svg \
        --tables zone,emitter

and

.. code-block:: python

    from sqlitesd import schema_diagram
    schema_diagram("db/irrigation.sql", tables=["zone", "emitter"]).save("tables1.svg")

.. _indicators:

By default, sqlitesd displays four fields for each table column: a key tag, the
column name, the column type, and a value trait.  There are three key tags and
four value traits:

.. list-table::
    :header-rows: 1
    :align: center
    :class: wrap-table
    :width: 80%

    * - Key |nbsp| Tag
      - Indicates
    * - **PK**
      - The column is part of the table's declared primary key.
    * - **FK**
      - The column is a referencing column in at least one of the table's
        foreign keys.
    * - **U**
      - The column is part of a UNIQUE constraint or is a unique index column.
        Values might not be unique within any particular **U** tagged column
        since the constraint or index may be composite, or the index may be
        partial.

.. rst-class:: subtle-hr

----

.. list-table::
    :header-rows: 1
    :align: center
    :class: wrap-table
    :width: 80%

    * - Value Trait
      - Indicates
    * - **R**
      - The column is an alias for the table's SQLite ROWID.
    * - **G**
      - The column's value is generated.
    * - **D**
      - There is a default value specified for the column.
    * - **?**
      - The column permits NULL values.

Normally, sqlitesd includes at most one key tag and one value trait per column,
the first that appears in the tables above.  To show additional tags and
traits, use the ``--full-indicia`` command line option or the
``full_indicia=True`` :class:`DiagramStyle` parameter.  (Even with full
indicia, **U** tags are not shown for primary key columns, since primary keys
are always unique.)

.. code-block:: bash

    python3 -m sqlitesd db/irrigation.sql -o tables2.svg \
        --tables zone,emitter --full-indicia --show-indexed

.. code-block:: python

    from sqlitesd import schema_diagram, DiagramStyle
    schema_diagram("db/irrigation.sql", tables=["zone", "emitter"],
        style=DiagramStyle(full_indicia=True, show_indexed=True)
    ).save("tables2.svg")

.. image:: _static/diagrams/tables2.*
    :align: center
    :alt: Two example tables

|BR| Above we also enabled the ``--show-indexed``/``show_indexed`` option.
That displayed a fifth column field, a marker indicating the column is part of
an index, either implicitly created because of a primary key or unique
constraint declaration, or explicitly created by a "CREATE INDEX" statement.


Foreign Key References
----------------------

When discussing references, we use the terms parent and child to mean
referenced and referencing tables respectively.

Diagram edges visually communicate four characteristics of a foreign key
reference.

.. rst-class:: nice-list

    1.  Which table is the parent and which is the child.

    2.  Whether or not the reference is *identifying*, that is whether or not
        all referencing columns are primary key columns of the child.

    3.  The modality of the reference, either *mandatory* meaning every child
        row must reference a parent row, or *optional* meaning referencing
        column values may be null which permits a child row to avoid
        referencing any parent row.

    4.  The maximum number of child rows for any parent row, either unlimited
        (the most common case) or one because there is a complete unique index
        or unique constraint covering referencing columns.

Package sqlitesd depicts these characteristics in two different ways depending
on the ``--edge-cue`` command line option or ``edge_cue`` :class:`DiagramStyle`
value, either ``arrow`` or ``crow``.

.. _edge_illustrations:

.. list-table::  The left side of each edge illustration is toward the parent, the right toward the child
    :header-rows: 1
    :align: center
    :class: center-all

    * - Identifying
      - Modality
      - Max Children
      - ``arrow``
      - ``crow``

    * - false
      - mandatory
      - unlimited
      - .. image:: _static/diagrams/ref-arrow-n-m-x.svg
           :align: center
           :alt: Arrow non-identifying mandatory, unlimited children
      - .. image:: _static/diagrams/ref-crow-n-m-x.svg
           :align: center
           :alt: Crow non-identifying mandatory, unlimited children

    * - false
      - mandatory
      - one
      - .. image:: _static/diagrams/ref-arrow-n-m-1.svg
           :align: center
           :alt: Arrow non-identifying mandatory, one child at most
      - .. image:: _static/diagrams/ref-crow-n-m-1.svg
           :align: center
           :alt: Crow non-identifying mandatory, one child at most

    * - false
      - optional
      - unlimited
      - .. image:: _static/diagrams/ref-arrow-n-o-x.svg
           :align: center
           :alt: Arrow non-identifying optional, unlimited children
      - .. image:: _static/diagrams/ref-crow-n-o-x.svg
           :align: center
           :alt: Crow non-identifying optional, unlimited children

    * - false
      - optional
      - one
      - .. image:: _static/diagrams/ref-arrow-n-o-1.svg
           :align: center
           :alt: Arrow non-identifying optional, one child at most
      - .. image:: _static/diagrams/ref-crow-n-o-1.svg
           :align: center
           :alt: Crow non-identifying optional, one child at most

    * - true
      - mandatory
      - unlimited
      - .. image:: _static/diagrams/ref-arrow-i-m-x.svg
           :align: center
           :alt: Arrow identifying mandatory, unlimited children
      - .. image:: _static/diagrams/ref-crow-i-m-x.svg
           :align: center
           :alt: Crow identifying mandatory, unlimited children

    * - true
      - mandatory
      - one
      - .. image:: _static/diagrams/ref-arrow-i-m-1.svg
           :align: center
           :alt: Arrow identifying mandatory, one child at most
      - .. image:: _static/diagrams/ref-crow-i-m-1.svg
           :align: center
           :alt: Crow identifying mandatory, one child at most

    * - true
      - optional
      - unlimited
      - .. image:: _static/diagrams/ref-arrow-i-o-x.svg
           :align: center
           :alt: Arrow identifying optional, unlimited children
      - .. image:: _static/diagrams/ref-crow-i-o-x.svg
           :align: center
           :alt: Crow identifying optional, unlimited children

    * - true
      - optional
      - one
      - .. image:: _static/diagrams/ref-arrow-i-o-1.svg
           :align: center
           :alt: Arrow identifying optional, one child at most
      - .. image:: _static/diagrams/ref-crow-i-o-1.svg
           :align: center
           :alt: Crow identifying optional, one child at most


By default, foreign key reference edges may be complex curves.  Command line
option ``--edge-path orthogonal`` and diagram style parameter
``edge_path="orthogonal"`` limit edge paths to horizontal and vertical line
segments.  The first registration schema diagram on the :doc:`landing page
</index>` is rendered with free edge paths.  If we render that schema with

.. code-block:: bash

    python3 -m sqlitesd db/registration.db -o registration-ortho.svg \
        --edge-path orthogonal

or

.. code-block:: python

    from sqlitesd import schema_diagram, DiagramStyle
    schema_diagram("db/registration.sql",
        style=DiagramStyle(edge_path="orthogonal")
    ).save("registration-ortho.svg")

we get

.. image:: _static/diagrams/registration-ortho.*
    :align: center
    :alt: Registration schema with orthogonal edges

|br|

Adding References
~~~~~~~~~~~~~~~~~

Sometimes applications programmatically enforce foreign key constraints that
are not declared.  Those references can be added to a diagram through the
command line or API.

The library schema contains no declared foreign key references:

.. image:: _static/diagrams/ref-addl-1.*
    :align: center
    :width: 91%
    :alt: Library schema with no foreign key edges

|BR| We can add references for the implicit constraints with

.. code-block:: bash

    python3 -m sqlitesd db/library.sql -o library.svg \
        --add-reference "copy(book_id) references book" \
        --add-reference "copy(shelf_id) references shelf" \
        --add-reference "checkout(book_id,book_no) references copy"

or

.. code-block:: python

    from sqlitesd import schema_diagram, Reference
    schema_diagram('db/library.sql', additional_refs=[
        Reference('copy',['book_id'],'book'),
        Reference('copy',['shelf_id'],'shelf'),
        Reference('checkout',['book_id','book_no'],'copy'),
    ]).save("library.svg")

.. image:: _static/diagrams/ref-addl-2.*
    :align: center
    :width: 70%
    :alt: Library schema with foreign key edges

|br|

.. _stylesheets:

Stylesheets
-----------

Through the API, applications can use :class:`Style` subclasses to control
fonts, colors, borders, backgrounds, and many other visual properties of
the diagram.  The default values of those properties are determined by a
:class:`Stylesheet`, a collection of style defaults.  While most visual
properties are not directly assignable through the command line, the stylesheet
can be specified through option ``--stylesheet``.

There are two base stylesheets, ``light`` and ``dark``.  The base stylesheets
have transparent backgrounds.  There are six derived stylesheets adding opaque
backgrounds to ``light`` and ``dark``.  All are illustrated below.

.. grid:: 4
    :gutter: 2

    .. grid-item::

        .. image:: _static/diagrams/ss-light.svg
            :width: 100%
            :alt: light stylesheet

    .. grid-item::

        .. image:: _static/diagrams/ss-light-white.svg
            :width: 100%
            :alt: light:white stylesheet

    .. grid-item::

        .. image:: _static/diagrams/ss-light-linen.svg
            :width: 100%
            :alt: light:linen stylesheet

    .. grid-item::

        .. image:: _static/diagrams/ss-light-honey.svg
            :width: 100%
            :alt: light:honey stylesheet

    .. grid-item::

        .. image:: _static/diagrams/ss-dark.svg
            :width: 100%
            :alt: dark stylesheet

    .. grid-item::

        .. image:: _static/diagrams/ss-dark-black.svg
            :width: 100%
            :alt: dark:black stylesheet

    .. grid-item::

        .. image:: _static/diagrams/ss-dark-coal.svg
            :width: 100%
            :alt: dark:coal stylesheet

    .. grid-item::

        .. image:: _static/diagrams/ss-dark-onyx.svg
            :width: 100%
            :alt: dark:onyx stylesheet


Here we use the ``dark:coal`` stylesheet with ``orthogonal`` edge paths and
``crow`` edge cues.

.. code-block:: bash

    python3 -m sqlitesd db/irrigation.sql -o irrigation.svg \
        --stylesheet dark:coal --edge-path orthogonal --edge-cue crow \
        --pad 0.3

or

.. code-block:: python

    from sqlitesd import schema_diagram, DiagramStyle
    from sqlitesd.stylesheets import dark_coal

    schema_diagram("db/irrigation.sql", stylesheet=dark_coal,
        style=DiagramStyle(edge_path="orthogonal", edge_cue="crow", pad=0.3)
    ).save("irrigation.svg")

.. image:: _static/diagrams/ss-irrigation.svg
    :align: center
    :alt: Irrigation with dark:coal stylesheet

|br|

Groups
------

Tables in a diagram can be placed in groups to improve layout or call attention
to a logical connection between tables.  There are three kinds of groups:
clusters, subschemas, and same-rank groups.  In the API, these groups are formed
by creating instances of classes :class:`Cluster`, :class:`Subschema`, and
:class:`SameRank`.  On the command line, these groups are created by specifying
options ``--cluster``, ``--subschema``, and ``--samerank``.

Clusters
~~~~~~~~

Clusters cause member tables to be placed together in a diagram.

.. code-block:: bash

    python3 -m sqlitesd db/irrigation.sql -o groups-cluster.svg \
        --stylesheet dark:coal --edge-path orthogonal --edge-cue crow \
        --pad 0.3 --cluster zone,emitter,drip

or

.. code-block:: python

    from sqlitesd import schema_diagram, DiagramStyle, Cluster
    from sqlitesd.stylesheets import dark_coal

    schema_diagram("db/irrigation.sql", stylesheet=dark_coal,
        groups=[ Cluster("zone", "emitter", "drip") ],
        style=DiagramStyle(edge_path="orthogonal", edge_cue="crow", pad=0.3)
    ).save("groups-cluster.svg")

.. image:: _static/diagrams/groups-cluster.svg
    :align: center
    :alt: Zone, emitter, and drip clustered together

|br| Tables ``zone`` and ``emitter`` are now closer together.

Subschemas
~~~~~~~~~~

Subschemas are similar to clusters, except they have default styling
highlighting the area containing them in the diagram.  Subschemas also have
optional titles.

.. code-block:: bash

    python3 -m sqlitesd db/irrigation.sql -o groups-subschema.svg \
        --stylesheet dark:coal --edge-path orthogonal --edge-cue crow \
        --pad 0.3 --subschema zone,emitter,drip "Configuration"

or

.. code-block:: python

    from sqlitesd import schema_diagram, DiagramStyle, Subschema, Title
    from sqlitesd.stylesheets import dark_coal

    schema_diagram("db/irrigation.sql", stylesheet=dark_coal,
        groups=[ Subschema("zone", "emitter", "drip", title=Title("Configuration")) ],
        style=DiagramStyle(edge_path="orthogonal", edge_cue="crow", pad=0.3)
    ).save("groups-subschema.svg")

.. image:: _static/diagrams/groups-subschema.svg
    :align: center
    :alt: Zone, emitter, and drip in the Configuration subschema

|br|

Same-rank Groups
~~~~~~~~~~~~~~~~

Same-rank groups impose layout constraints that cause tables to be placed on the
same rank.  The default layout direction is left to right, so by default ranks
are actually columns in the layout.

.. code-block:: bash

    python3 -m sqlitesd db/irrigation.sql -o groups-samerank.svg \
        --stylesheet dark:coal --edge-path orthogonal --edge-cue crow \
        --pad 0.3 --subschema zone,emitter,drip "Configuration" --samerank site,model

or

.. code-block:: python

    from sqlitesd import schema_diagram, DiagramStyle, Subschema, Title, SameRank
    from sqlitesd.stylesheets import dark_coal

    schema_diagram("db/irrigation.sql", stylesheet=dark_coal,
        groups=[ Subschema("zone", "emitter", "drip", title=Title("Configuration")),
                 SameRank("site", "model") ],
        style=DiagramStyle(edge_path="orthogonal", edge_cue="crow", pad=0.3)
    ).save("groups-samerank.svg")

.. image:: _static/diagrams/groups-samerank.svg
    :align: center
    :alt: Site and model on the same rank

|br|

Nested Groups
~~~~~~~~~~~~~

Groups can be nested.  Cluster and subschema members can either be tables or
other groups.  Same-rank group members may only be tables.  In the API, that
nesting is created directly through class construction.  Example:

.. code-block:: python

    from sqlitesd import Subschema, Cluster, SameRank, Title, schema_diagram

    group1 = Subschema("person", Subschema("instructor", "student"),
                       title=Title("Person"))

    group2 = Subschema("class", Cluster("section", "meeting"),
                       title=Title("Offering", location='t'))

    group3 = Subschema("course", SameRank("prerequisite", "satisfier"),
                       title=Title("Catalog", location='t'))

    schema_diagram("db/registration.db", groups=(group1,group2,group3)
    ).save("registration.svg")

Below we use the API to create a dotted border around the tables ``emitter``
and ``drip``.  We can't do that on the command line because there are no
cluster styling command line options.

.. code-block:: python

    from sqlitesd import (schema_diagram, DiagramStyle, Cluster, ClusterStyle,
                          Subschema, Title, SameRank)
    from sqlitesd.stylesheets import dark_coal

    emitter_group = Cluster("emitter", "drip",
        style=ClusterStyle(border_style="dotted", margin=18))

    schema_diagram("db/irrigation.sql", stylesheet=dark_coal,
        groups=[ Subschema("zone", emitter_group, title=Title("Configuration")),
                 SameRank("model", "site") ],
        style=DiagramStyle(edge_path="orthogonal", edge_cue="crow", pad=0.3)
    ).save("groups-nested-1.svg")

.. image:: _static/diagrams/groups-nested-1.svg
    :align: center
    :alt: Dotted cluster around emitter and drip within Configuration

|br| But we can achieve something similar by nesting subschemas.

.. code-block:: bash

    python3 -m sqlitesd db/irrigation.sql -o groups-nested-2.svg \
        --stylesheet dark:coal --edge-path orthogonal --edge-cue crow \
        --pad 0.3 --subschema zone,emitter,drip "Configuration" \
        --subschema emitter,drip --samerank model,site

.. image:: _static/diagrams/groups-nested-2.svg
    :align: center
    :alt: Emitter and drip in a subschema within Configuration

|br| The tables ``emitter`` and ``drip`` are in a subschema within the
"Configuration" subschema because ``{emitter,drip}`` is a subset of
``{zone,emitter,drip}``.


Limitations
------------

Package sqlitesd uses SQLite virtual table functions
``pragma_database_list()``, ``pragma_table_list()``, ``pragma_table_xinfo()``,
and others to load schemas.  SQLite allows applications to create tables and
views with those names.  If such a table or view is defined in the main or temp
schema of a SQLite database, sqlitesd cannot load a schema from or through that
database.

Package sqlitesd assumes that if there is a unique index covering referencing
columns of a foreign key, the maximum number of child rows is one.  This is not
necessarily true.  For example, if a uniquely constrained referencing column
has type ``TEXT`` while the referenced column has type ``INTEGER``, distinct
referencing values ``'12'`` and ``'012'`` both refer to the same parent row key
``12``.


Relationship to Graphviz
------------------------

Package sqlitesd uses `gvdot <https://gvdot.readthedocs.io/en/latest/>`__ to
construct a graph for rendering by `Graphviz <https://graphviz.org/>`__.  Each
table in the diagram is a graph node with a Graphviz HTML table as its label,
and each foreign key reference is a graph edge from parent node to child node.
Clusters and subschemas are Graphviz cluster subgraphs, while same-rank groups
are subgraphs with the graph attribute ``rank=same``.

The graph given to Graphviz as input can be seen by writing to a file with a
``.gv`` extension from the command line or printing the string representation of
the :func:`schema_diagram` return value.

.. code-block:: bash

    python3 -m sqlitesd db/irrigation.sql -o irrigation.gv \
        --subschema zone,emitter,drip

or

.. code-block:: python

    from sqlitesd import schema_diagram, Subschema
    print(schema_diagram("db/irrigation.sql",
            groups=[Subschema("zone","emitter","drip")]))

.. code-block:: graphviz

    digraph {

        node [shape=plain]
        edge [dir=both penwidth=2.0 color="#554444"]

        nodesep=0.5
        bgcolor=transparent
        rankdir=LR
        ranksep=0.5
        pad=0.0555

        model [label=<<font color="black" ...
        site [label=<<font color="black" ...

        emitter -> drip [tooltip="drip(zone_id, emitter_no)" arrowhead=nonetee style=solid arrowtail=normal]
        zone -> emitter [tooltip="emitter(zone_id)" arrowhead=none style=solid arrowtail=normal]
        model -> emitter [tooltip="emitter(model_id)" arrowhead=none style=dashed arrowtail=normal]
        site -> zone [tooltip="zone(site_id)" arrowhead=none style=dashed arrowtail=onormal]

        subgraph {

            cluster=true
            peripheries=1
            style=rounded
            penwidth=0
            margin=20.0
            bgcolor="#0000ff66"

            zone [label=<<font color="black" ...
            emitter [label=<<font color="black" ...
            drip [label=<<font color="black" ...
        }
    }

The lines including the node labels have been truncated because of their length.

Because Graphviz is responsible for rendering the diagram, the fonts and colors
used to style the diagram and the units of measure for padding, border widths,
and other sizes are determined by what Graphviz supports.  In the case of fonts,
that is Graphviz installation dependent.  Similarly, the available diagram
image output formats are determined by the Graphviz installation.  Fortunately,
those formats nearly always include SVG, PNG, and PDF, with SVG being
universally available.

.. _returned_dot_object:

The Returned Dot Object
~~~~~~~~~~~~~~~~~~~~~~~

As mentioned on the landing page, :func:`schema_diagram` returns a gvdot `Dot
<https://gvdot.readthedocs.io/en/latest/reference.html#gvdot.Dot>`__ object.
Methods on that returned object include

.. list-table::
    :header-rows: 1
    :align: center
    :class: wrap-table
    :width: 90%

    * - Method
      - Description

    * - `save()
        <https://gvdot.readthedocs.io/en/latest/reference.html#gvdot.Dot.save>`_
      - Render the diagram and save the resulting image to a file

    * - `to_rendered()
        <https://gvdot.readthedocs.io/en/latest/reference.html#gvdot.Dot.to_rendered>`_
      - Render the diagram and return the bytes of the resulting image

    * - `to_svg()
        <https://gvdot.readthedocs.io/en/latest/reference.html#gvdot.Dot.to_svg>`_
      - Render the diagram to SVG and return the SVG string

    * - `show()
        <https://gvdot.readthedocs.io/en/latest/reference.html#gvdot.Dot.show>`_
      - Render the diagram and display the resulting image in a notebook

The last method can be especially useful when styling a diagram
programmatically.  The notebook `doc.ipynb
<https://github.com/escreven/sqlitesd/blob/main/notebooks/doc.ipynb>`_
used to develop the examples in this document contains a cell similar to

.. code-block:: python

    from sqlitesd import schema_diagram, DiagramStyle, Subschema, SameRank, Title
    from sqlitesd.stylesheets import dark_coal

    dot = schema_diagram("db/irrigation.sql", stylesheet=dark_coal,
        groups=[ Subschema("zone", "emitter", "drip", title=Title("Configuration")),
                 SameRank("site", "model") ],
        style=DiagramStyle(edge_path="orthogonal", edge_cue="crow", pad=0.3))

    dot.show(size="7,7")

Using a notebook, the styles and other elements of the diagram can be altered
quickly, with the result seen immediately when the cell is re-executed.

