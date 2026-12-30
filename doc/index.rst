.. currentmodule:: sqlitesd

.. |br| raw:: html

   <br />

sqlitesd
========

Generate SQLite schema diagrams from database files and scripts, either
from the command line or programmatically.

Command Line
------------

Given a database file ``db/registration.db``, running the command

.. code-block:: bash

    python3 -m sqlitesd db/registration.db -o readme-0.svg

produces

.. image:: _static/index/readme-0.svg
    :alt: Readme Example 0

The diagram depicts the tables and foreign key references defined in the
database.

Package sqlitesd includes options to tailor diagrams.  If we prefer a dark mode
diagram with orthogonal edges, an opaque background, and parent tables on the
right we can run

.. code-block:: bash

    python3 -m sqlitesd db/registration.db -o readme-1.svg \
        --edge-path orthogonal --stylesheet dark:coal --rankdir RL \
        --cluster person,student,instructor --cluster class,section

.. image:: _static/index/readme-1.svg
    :alt: Readme Example 1

The ``--cluster`` option directed sqlitesd to place the listed tables close
together in the diagram.  Clusters are one kind of sqlitesd group.  Subschemas
are another.

.. code-block:: bash

    python3 -m sqlitesd db/registration.sql -o readme-2.svg \
        --edge-path orthogonal --edge-cue crow --stylesheet light:honey \
        --subschema person,student,instructor Person \
        --subschema class,section,meeting Offering b \
        --subschema course,prerequisite,satisfier Catalog

.. image:: _static/index/readme-2.svg
    :alt: Readme Example 2

Notice the schema source was a SQLite script, not a database file.  Given a
script, sqlitesd extracts and executes the CREATE, DROP, and ALTER TABLE
statements in a SQLite ``:memory:`` database, then produces a diagram for the
resulting schema.

Programmatic Generation
-----------------------

The Python code below is equivalent to the commands above.

.. code-block:: python

    from sqlitesd import schema_diagram, DiagramStyle, Cluster, Subschema, Title
    from sqlitesd.stylesheets import dark_coal, light_honey

    schema_diagram("db/registration.db").save("readme-0.svg")

    schema_diagram("db/registration.db", stylesheet=dark_coal,
        style=DiagramStyle(edge_path="orthogonal", rankdir="RL"),
        groups=[ Cluster("person", "student", "instructor"),
                 Cluster("class", "section") ]
    ).save("readme-1.svg")

    schema_diagram("db/registration.sql", stylesheet=light_honey,
        style=DiagramStyle(edge_path="orthogonal", edge_cue="crow"),
        groups=[ Subschema("person", "student", "instructor",
                           title=Title("Person")),
                 Subschema("class", "section", "meeting",
                           title=Title("Offering", location='b')),
                 Subschema("course", "prerequisite", "satisfier",
                           title=Title("Catalog")) ]
    ).save("readme-2.svg")

The sqlitesd API enables finer control over the appearance of the generated
diagram, allowing applications to specify fonts, colors, and borders, as well
as style titles and clusters:

.. code-block:: python

    from sqlitesd import Title, TitleStyle, Cluster, ClusterStyle
    from sqlitesd import DiagramStyle, schema_diagram
    from sqlitesd.stylesheets import dark

    chalk = "#f4f1ea"
    face ='Segoe Print, Bradley Hand, Chilanka, TSCu_Comic, casual, cursive'

    titlestyle = TitleStyle(
        color=chalk, face=face)

    clusterstyle = ClusterStyle(
        border_color=chalk, border_style="dashed", margin=12)

    diagramstyle = DiagramStyle(
        bgcolor="#264941", n_color="#8981ff", pad=(0.50,0.15),
        edge_color=chalk, edge_width=1, border_color=chalk,
        tablename_face=face, tablename_color=chalk,
        tablename_bgcolor="transparent", tablename_size=16,
        tableinfo_face=face, tableinfo_bgcolor="transparent",
        colname_size=11, colname_color=chalk)

    cluster = Cluster("instructor", "student",
        title=Title("Person Roles", style=titlestyle),
        style=clusterstyle)

    dot = schema_diagram("db/person.sql", stylesheet=dark,
        groups=[cluster], style=diagramstyle)

    dot.save("readme-3.svg")

.. image:: _static/index/readme-3.svg
    :align: center
    :width: 383px
    :height: 273px

|br| Package sqlitesd produces diagrams by using
`gvdot <https://gvdot.readthedocs.io/en/latest/>`__ to build Graphviz DOT language
input.  ``schema_diagram()`` returns a gvdot
`Dot <https://gvdot.readthedocs.io/en/latest/reference.html#gvdot.Dot>`__ object
which has methods to
`render <https://gvdot.readthedocs.io/en/latest/reference.html#gvdot.Dot.to_rendered>`__
and
`save <https://gvdot.readthedocs.io/en/latest/reference.html#gvdot.Dot.save>`__
the diagram as an image, retrieve the diagram's `DOT language
representation <https://gvdot.readthedocs.io/en/latest/reference.html#gvdot.Dot.__str__>`__, and directly
`show <https://gvdot.readthedocs.io/en/latest/reference.html#gvdot.Dot.show>`__
the diagram in a Jupyter notebook.

.. toctree::
    :maxdepth: 2
    :hidden:
    :caption: Contents:

    overview
    cli
    api
    installation
    resources
