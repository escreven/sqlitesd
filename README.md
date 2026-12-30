[![PyPI Version](https://img.shields.io/pypi/v/sqlitesd.svg)](https://pypi.org/project/sqlitesd/)
[![Test Coverage](https://img.shields.io/badge/coverage-100%25-brightgreen)](https://github.com/escreven/sqlitesd/blob/main/.github/workflows/test.yml)
[![Read the Docs Status](https://readthedocs.org/projects/sqlitesd/badge/?version=latest)](https://sqlitesd.readthedocs.io)
[![View on GitHub](https://img.shields.io/badge/Source-GitHub-blue?logo=github)](https://github.com/escreven/sqlitesd)
![Python Version](https://img.shields.io/pypi/pyversions/sqlitesd)


Generate SQLite schema diagrams from database files and scripts, either
from the command line or programmatically.

## Command Line

Given a database file `db/registration.db`, running the command

```bash
python3 -m sqlitesd db/registration.db -o readme-0.svg
```

produces

![Readme Example 0](https://raw.githubusercontent.com/escreven/sqlitesd/main/readme-0.svg)

The diagram depicts the tables and foreign key relationships defined in the
database.

Package sqlitesd includes options to tailor diagrams.  If we prefer a dark mode
diagram with orthogonal edges, an opaque background, and parent tables on the
right we can run

```bash
python3 -m sqlitesd db/registration.db -o readme-1.svg \
    --edge-path orthogonal --stylesheet dark:coal --rankdir RL \
    --cluster person,student,instructor --cluster class,section
```

![Readme Example 1](https://raw.githubusercontent.com/escreven/sqlitesd/main/readme-1.svg)

The ``--cluster`` option directed sqlitesd to place the listed tables close
together in the diagram.  Clusters are one kind of sqlitesd group.  Subschemas
are another.

```bash
python3 -m sqlitesd db/registration.sql -o readme-2.svg \
    --edge-path orthogonal --edge-cue crow --stylesheet light:honey \
    --subschema person,student,instructor Person \
    --subschema class,section,meeting Offering b \
    --subschema course,prerequisite,satisfier Catalog
```

![Readme Example 2](https://raw.githubusercontent.com/escreven/sqlitesd/main/readme-2.svg)

Notice the schema source was a SQLite script, not a database file.  Given a
script, sqlitesd extracts and executes the CREATE, DROP, and ALTER TABLE
statements in a SQLite `:memory:` database, then produces a diagram for the
resulting schema.

## Programmatic Generation

The Python code below is equivalent to the commands above.

```python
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
```

The sqlitesd API enables finer control over the appearance of the generated
diagram, allowing applications to specify fonts, colors, and borders, as well
as style titles and clusters:

```python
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
```

<p align="center">
<img src="https://raw.githubusercontent.com/escreven/sqlitesd/main/readme-3.svg" width="383" height="273">
</p>

Package sqlitesd produces diagrams by using
[gvdot](https://gvdot.readthedocs.io/en/latest/) to build Graphviz DOT language
input.  `schema_diagram()` returns a gvdot
[Dot](https://gvdot.readthedocs.io/en/latest/reference.html#gvdot.Dot) object
which has methods to
[render](https://gvdot.readthedocs.io/en/latest/reference.html#gvdot.Dot.to_rendered)
and
[save](https://gvdot.readthedocs.io/en/latest/reference.html#gvdot.Dot.save)
the diagram as an image, retrieve the diagram's [DOT language
representation](https://gvdot.readthedocs.io/en/latest/reference.html#gvdot.Dot.__str__),
and directly
[show](https://gvdot.readthedocs.io/en/latest/reference.html#gvdot.Dot.show)
the diagram in a Jupyter notebook.

## Documentation

See [sqlitesd.readthedocs.io](https://sqlitesd.readthedocs.io).

## Installation

You can install sqlitesd from PyPI with

```bash
pip install sqlitesd
```

To ensure the optional notebook support is enabled, use

```bash
pip install 'sqlitesd[ipython]'
```

You can also clone the repository and install it directly.

```bash
git clone https://github.com/escreven/sqlitesd.git
cd sqlitesd
pip install .
```

Package sqlitesd requires Python 3.12 or greater and a Graphviz installation.
You can determine if Graphviz is in your `PATH` with

 ```bash
 dot -V
 ```

To install Graphviz, see
[https://graphviz.org/download](https://graphviz.org/download).
