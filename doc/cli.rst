.. currentmodule:: sqlitesd

.. _cli:

Command Line
============

Generate a SQLite schema diagram.

.. program:: sqlitesd

Usage
-----

.. code-block:: bash

    python3 -m sqlitesd SOURCE [options]

``SOURCE`` is a path to a SQLite database file or SQLite script.  If
``SOURCE`` is a database file, sqlitesd opens it read-only and produces a
diagram of its ``main`` schema.  If ``SOURCE`` is a script (a file with a
``.sql`` extension), sqlitesd extracts and executes the CREATE and DROP
statements it contains in a SQLite ``:memory:`` database and produces a diagram
of the resulting schema.

By default, the diagram is rendered as an SVG image and written to a file in
the current directory.  For example, the command

.. code-block:: bash

    python3 -m sqlitesd db/registration.db

creates ``registration.svg``.

``SOURCE`` should be specified before any options.

.. option:: -h, --help

    Display command line usage, options, and option argument descriptions,
    then exit.


Output
------

.. option:: -o OUTPUT, --output OUTPUT

    Write the diagram to file ``OUTPUT``, or to standard output if
    ``OUTPUT`` is ``-``.  The default output file name is the basename of
    ``SOURCE`` with its last extension replaced by the output format.

.. option:: -f FORMAT, --format FORMAT

    Specify the output format.  The available image formats are determined
    by the Graphviz installation and typically include ``svg``, ``png``,
    and ``pdf``.  Specify ``gv`` to output Graphviz DOT language instead
    of rendering the diagram.

    If the format is not specified, it is inferred from the output file
    extension when a file name is given, and defaults to ``svg`` otherwise.

.. option:: -y, --yes

    Overwrite an existing output file without asking for confirmation.
    By default, sqlitesd prompts for confirmation on standard error and
    reads the response from standard input.

The three commands below produce equivalent results.

.. code-block:: bash

    python3 -m sqlitesd db/registration.sql -o registration.pdf

    python3 -m sqlitesd db/registration.sql -f pdf

    python3 -m sqlitesd db/registration.sql -f gv -o - | dot -Tpdf > registration.pdf


Styling
-------

.. option:: -e STYLESHEET, --stylesheet STYLESHEET

    Select a stylesheet, one of

    * ``light``, ``light:white``, ``light:linen``, ``light:honey``
    * ``dark``, ``dark:black``, ``dark:coal``, ``dark:onyx``

    The default is ``light``.  Stylesheets ``light`` and ``dark`` have
    transparent backgrounds.  The other stylesheets have opaque backgrounds.

    See the :ref:`style illustrations <stylesheets>` in the Overview.

.. option:: -d DIRECTION, --rankdir DIRECTION

    Set the layout direction from parent tables toward child tables:

    * ``LR`` -- left to right (the default)
    * ``RL`` -- right to left
    * ``TB`` -- top to bottom
    * ``BT`` -- bottom to top

.. option:: -p PATH, --edge-path PATH

    Constrain foreign key edge paths.  With ``free`` (the default), paths
    may be complex curves.  With ``orthogonal``, paths consist of horizontal
    and vertical line segments.

.. option:: -q CUE, --edge-cue CUE

    Specify how the parent and child sides of foreign key references are
    indicated.  With ``arrow`` (the default), arrowheads on the parent side
    indicate reference direction.  With ``crow``, a traditional crow's foot or
    crossbar mark the child side.

    See the :ref:`edge illustrations <edge_illustrations>` in the Overview.

.. option:: -x, --show-indexed

    Mark columns that are part of an index.

.. option:: -u, --full-indicia

    Show all applicable key tags and value traits for each column.  By default,
    at most one key tag and one value trait are shown per column.

.. option:: -m X[,Y], --pad X[,Y]

    Specify the empty space surrounding all diagram elements in inches.  Supply
    either one value or two comma-separated values specifying horizontal and
    vertical padding respectively.  The default is 0.0555 inches (four
    points).

Adornments
----------

.. option:: -t TITLE [LOCATION], --title TITLE [LOCATION]

    Include a diagram title.

``TITLE`` can be any string.  If it consists of text separated by newlines,
those text items will be on separate lines in the diagram.

``LOCATION`` is either t or b, meaning top or bottom.  The default is t (top).

Groups
------

.. option:: -s TABLES [TITLE [LOCATION]], --subschema TABLES [TITLE [LOCATION]]

    Place tables together in an optionally titled shaded area.  This option can
    be repeated to specify multiple subschemas.  See the description of
    ``TITLE`` and ``LOCATION`` above.

.. option:: -c TABLES, --cluster TABLES

    Place tables together in the diagram.  This option can be repeated to
    specify multiple clusters.

.. option:: -k TABLES, --samerank TABLES

    Place tables on the same rank.  Ranks are columns in a left-to-right
    or right-to-left layout and rows in a top-to-bottom or bottom-to-top
    layout.  This option can be repeated to specify multiple same-rank groups.

``TABLES`` is a string consisting of a comma-separated list of table names
including optional whitespace.  Any table name with embedded spaces, commas,
parentheses, or square brackets must be quoted within the ``TABLES`` argument
with double quotes, backticks, or square brackets as per the SQLite SQL syntax.

Examples:

.. code-block:: bash

    python3 -m sqlitesd db/irrigation.sql --tables emitter,drip
    python3 -m sqlitesd db/irrigation.sql --tables 'emitter, drip'
    python3 -m sqlitesd db/order.sql --tables 'order, "order line"'

Groups can be nested, with group membership determining the group hierarchy.
The group hierarchy is strict: a group must disjoint from, a subset of, or a
superset of every other group.  So, ``--samerank b,c`` is compatible with
``--subschema a,b,c``, but ``--samerank c,d`` is not.  Duplicate groups of the
same kind are not allowed, and same-rank groups cannot contain any group.

Example:

.. code-block:: bash

    python3 -m sqlitesd db/irrigation.sql \
        --subschema zone,emitter,drip "Per Site" \
        --cluster emitter,drip --samerank model,site


Content
-------

.. option:: -n COLUMNS, --columns COLUMNS

    Specify which columns to show for each table, one of

    * ``all`` -- all columns (the default)
    * ``keys`` -- primary key, foreign key, and unique key columns
    * ``refkeys`` -- primary key and foreign key columns
    * ``primarykeys`` -- primary key columns only
    * ``none`` -- table names only

.. option:: -l TABLES, --tables TABLES

    Include only the specified tables.  By default, all tables are included.

.. option:: -r REFERENCE, --add-reference REFERENCE

    Add a foreign key reference to the diagram.  The syntax of ``REFERENCE`` is

    .. code-block:: text

        child_table(column [, column]...) [REFERENCES] parent_table

    The keyword ``REFERENCES`` is optional and case insensitive.

    Example:

    .. code-block:: bash

        python3 -m sqlitesd db/library.sql \
            --add-reference 'copy (book_id) references book' \
            --add-reference 'checkout (book_id, book_no) references copy'

    Within a ``REFERENCE``, table and column names that contain embedded
    spaces, commas, parentheses, or square brackets must be quoted with double
    quotes, backticks, or square brackets as per the SQLite SQL syntax.

    .. code-block:: bash

        python3 -m sqlitesd db/order.sql \
            --add-reference '"order line" (order_id) references order'

    This option can be repeated to add more than one reference.