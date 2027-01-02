from __future__ import annotations
import re
import xml.etree.ElementTree as ET
from gvdot.markup import Bold
from utility import DB, expect_ex
from sqlitesd import schema_diagram, DiagramStyle, ClusterStyle
from sqlitesd import SubschemaStyle, TitleStyle, Title, Cluster
from sqlitesd import SameRank, Subschema, Reference
from sqlitesd.stylesheets import dark_black, light

#
# The DOT language representation of a digram includes a node for each schema
# table, and the label of that table is a Graphviz HTML table.  Return the
# content of that HTML table for a named schema table as a list of list of
# strings.
#

def _rows(dot, table:str) -> list[list[str]]:
    labels = re.findall(rf'^\s*{re.escape(table)} \[label=<(.*)>\]$',
                        str(dot), re.MULTILINE)
    assert len(labels) == 1, (table,labels)
    root = ET.fromstring(labels[0].replace('&middot;','·'))
    return [[ ''.join(cell.itertext()).strip()
             for cell in row.findall('td') ]
            for row in root.iter('tr')]


#
# Return the edges of the graph as a dictionary keyed by tooltip (which is a
# serialization of the referencing table and columns).
#

def _edges(dot) -> dict[str,dict[str,str]]:
    result = {}
    for line in str(dot).splitlines():
        if ' -> ' not in line: continue
        endpoints, attrs = line.strip().split(' [')
        pairs = re.findall(r'(\w+)=("[^"]*"|\w+)',attrs)
        edge = dict(pairs)
        tooltip = edge.pop('tooltip').strip('"')
        assert tooltip not in result
        result[tooltip] = dict(edge,endpoints=endpoints)
    return result


def test_columns():
    """
    Only the first applicable tag and trait are shown unless style property
    full_indicia is True. The index mark isn't shown unless the style property
    show_indexed property is True.
    """
    dot = schema_diagram(DB/"onetable.db")
    assert _rows(dot,'example') == [
        ['example'],
        ['PK', 'one'  , 'INTEGER','R'],
        ['FK', 'two'  , 'INTEGER',''],
        ['U' , 'three', 'TEXT'   ,'?'],
        [''  , 'four' , 'TEXT'   ,'D'],
        [''  , 'five' , 'TEXT'   ,'G'],
        ['FK', 'six'  , 'TEXT'   ,'?']]

    style = DiagramStyle(show_indexed=True,full_indicia=True)
    dot = schema_diagram(DB/"onetable.sql",style=style)
    assert _rows(dot,'example') == [
        ['example'],
        [chr(8982),'PK'  , 'one'  , 'INTEGER', 'R'  ],
        [''       ,'FK'  , 'two'  , 'INTEGER', ''   ],
        [chr(8982),'U'   , 'three', 'TEXT'   , '?'  ],
        [''       ,''    , 'four' , 'TEXT'   , '?·D'],
        [''       ,''    , 'five' , 'TEXT'   , '?·G'],
        [chr(8982),'FK·U', 'six'  , 'TEXT'   , '?'  ]]

    dot = schema_diagram(DB/"challenging.sql")
    assert _rows(dot,'t1')[1] == ['FK','a','','?']


def test_column_spec():
    """
    The columns included are controlled by style property column_spec.
    """
    for spec, expected in (
            ('all', ['one','two','three','four','five','six']),
            ('keys', ['one','two','three','six']),
            ('refkeys', ['one','two','six']),
            ('primarykeys', ['one']),
            ('none', [])):
        style = DiagramStyle(column_spec=spec)  #type:ignore
        dot = schema_diagram(DB/"onetable.sql",style=style)
        header, *rows = _rows(dot,'example')
        assert header == ['example']
        assert [row[1] for row in rows] == expected, spec
        assert len(_edges(dot)) == 2

    dot = schema_diagram(
        DB/"nopk.sql", style=DiagramStyle(column_spec='primarykeys'))
    assert _rows(dot,'child') == [['child']]


def test_edge_properties():
    """
    Edges have tooltips and indicate parent/child, identifying or not,
    mandatory or not, and child row cardinality (one or unlimited).  Direction
    cues can be arrowheads on the parent side or crow's feet on the child side.
    """
    edges = _edges(schema_diagram(DB/"registration.db"))

    # Identifying, mandatory, one
    assert edges['student(id)'] == dict(
        endpoints="person -> student",
        style="solid", arrowtail="normal", arrowhead="nonetee")

    # Non-identifying, optional, unlimited
    assert edges['instructor(office_id)'] == dict(
        endpoints="room -> instructor",
        style="dashed", arrowtail="onormal", arrowhead="none")

    crow_style = DiagramStyle(edge_cue='crow')
    edges = _edges(schema_diagram(DB/"registration.db", style=crow_style))

    # Identifying, mandatory, one
    assert edges['student(id)'] == dict(
        endpoints="person -> student",
        style="solid", arrowtail="none", arrowhead="nonetee")

    # Non-identifying, optional, unlimited
    assert edges['instructor(office_id)'] == dict(
        endpoints="room -> instructor",
        style="dashed", arrowtail="odot", arrowhead="crow")


def test_additional_refs():
    """
    Applications can add references.
    """
    assert not _edges(schema_diagram(DB/"library.sql"))

    ref = Reference('CHECKOUT',['Book_Id','book_no'],'Copy')

    dot = schema_diagram(DB/"library.sql",additional_refs=[ref],
                         style=DiagramStyle(column_spec='refkeys'))

    assert _edges(dot) == {
        'checkout(book_id, book_no)': dict(
            endpoints='copy -> checkout',
            style='dashed', arrowtail='normal', arrowhead='none')
    }

    assert _rows(dot,'checkout') == [
        ['checkout'],
        ['PK','id',     'INTEGER','R'],
        ['FK','book_id','INTEGER','' ],
        ['FK','book_no','INTEGER','' ]]


def test_table_inclusion():
    """
    Parameter ``tables`` limits the set of tables included in the diagram.
    Specified groups can include tables not in ``tables``.
    """
    for name in ('order','order line'):
        dot = schema_diagram(DB/"order.sql",tables=[name.upper()],
                             groups=[Cluster('order','order line')])
        assert not _edges(dot)
        assert str(dot).count(' [label=<') == 1
        assert _rows(dot, name if name == 'order'
                     else '"order line"')[0] == [name]


def test_groups():
    """
    Diagrams can contain subschema, cluster, and same-rank groups.  Subschemas
    and clusters can have titles.  Clusters may be styled.
    """
    rank = SameRank('instructor','student')
    style = ClusterStyle(border_color='red',border_style='dotted',margin=6)
    cluster = Cluster(rank,style=style,title=Title('Roles',location='b'))
    group = Subschema('person',cluster,title=Title('People'))
    dot = schema_diagram(DB/"person.sql",groups=[group])
    text = str(dot)
    ssc = light.subschema_colors
    assert text.count('subgraph {') == 3
    assert 'style=rounded' in text
    assert f'bgcolor="{ssc[0]}"' in text
    assert 'pencolor=red' in text
    assert 'style=dotted' in text
    assert 'margin=6' in text
    assert 'labelloc=b' in text
    assert '>Roles<br' in text
    assert '>People<br' in text
    assert 'rank=same' in text
    assert 'cluster=false' in text
    ranktext = text.split('rank=same')[1].split('}')[0]
    for name in ('instructor','student'):
        assert f'{name} [label=' in ranktext
        assert _rows(dot,name)[0] == [name]
    assert 'person [label=' not in ranktext


def test_rounded():
    """
    Clusters can have rounded borders, and rounded shapes when there are no
    borders.  "rounded" is still accepted at runtime as a border_style value
    for backwards compatibility.
    """
    style = ClusterStyle(border_style='solid', border_rounded=True)
    cluster = Cluster('person',style=style)
    dot = schema_diagram(DB/"person.sql",groups=[cluster])
    text = str(dot)
    assert 'solid,rounded' in text

    style = ClusterStyle(border_style='none', border_rounded=True)
    cluster = Cluster('person',style=style)
    dot = schema_diagram(DB/"person.sql",groups=[cluster])
    text = str(dot)
    assert 'solid,rounded' in text

    style = ClusterStyle(border_style='rounded')  #type:ignore
    cluster = Cluster('person',style=style)
    dot = schema_diagram(DB/"person.sql",groups=[cluster])
    text = str(dot)
    assert 'rounded' in text


def test_palette():
    """
    Subschemas consume subschema color palette entries if and only if they have
    no bgcolor style property.
    """
    ssc = light.subschema_colors
    style = SubschemaStyle(SubschemaStyle(bgcolor='red'),bgcolor='pink')
    groups = [Subschema('person'),
              Subschema('student',style=style),
              Subschema('instructor')]
    text = str(schema_diagram(DB/"person.sql",groups=groups))
    assert re.findall(r'^ +bgcolor=(.*)$',text,re.MULTILINE) == [
        'transparent', f'"{ssc[0]}"', 'pink', f'"{ssc[1]}"']


def test_title():
    """
    Titles have a location and can be decorated through a style.  Multiline
    titles are shown on separate lines and those lines can be aligned.  Titles
    can be specified as simple strings or gvdot markup.
    """
    for decoration, tag in (
            (None, None),
            ('bold','b'),
            ('italic','i'),
            ('underline','u'),
            ('overline','o')):
        style = TitleStyle(decoration=decoration,  #type:ignore
                           align='left',color='blue')
        title = Title('A & B\n\nC',location='b',style=style)
        text = str(schema_diagram(DB/"onetable.db",title=title))
        assert 'labelloc=b' in text and 'color="blue"' in text
        if tag is not None:
            assert re.match(rf'.*<{tag}>A &amp; B.*C.*</{tag}>',text, re.DOTALL)
        else:
            assert re.match(r'.*A &amp; B.*C.*',text, re.DOTALL)
        assert text.count('<br align="left"/>') == 3

    title = Title(Bold('Example'))
    assert '<b>Example</b>' in str(schema_diagram(DB/"order.sql",title=title))


def test_style():
    """
    Style properties are reflected in the generated diagram.
    """
    style = DiagramStyle(rankdir='TB',edge_path='orthogonal',pad=(1,2),
                         edge_color='red',separation=1.5)

    text = str(schema_diagram(DB/"order.sql",stylesheet=dark_black,style=style))

    for attr in ('rankdir=TB','splines=ortho','pad="1,2"','bgcolor=black',
                 'nodesep=1.5','ranksep=1.5','color=red'):
        assert attr in text, attr

    text = str(schema_diagram(DB/"order.sql",stylesheet=light))
    assert 'rankdir=LR' in text and 'splines=' not in text


def test_bad_groups():
    """
    Group members must be either non-empty strings referring to tables in the
    schema, or (in the case of subschemas and clusters) other groups.  Tables
    may not be a direct member of more than one group.
    """
    for fn in (lambda: Cluster(''),
               lambda: Subschema(1),              #type: ignore
               lambda: SameRank(Cluster('a')),    #type: ignore
               lambda: SameRank('')):
        expect_ex(ValueError,fn)

    for groups in ([Cluster('missing')],
                   [Cluster('person'),SameRank('PERSON')],
                   ['person']):
        expect_ex(ValueError,lambda: schema_diagram(
            DB/"person.sql", groups=groups))  #type:ignore


def test_bad_references():
    """
    References must be from a schema table with the given from column to a
    schema table.  Exceptions when that is not the case should be descriptive.
    """
    expect_ex(ValueError,lambda: Reference('a',[],'b'))
    for ref in (Reference('absent',['id'],'book'),
                Reference('book',['absent'],'copy'),
                Reference('book',['id'],'absent')):
        ex = expect_ex(RuntimeError,lambda: schema_diagram(
            DB/"library.sql",additional_refs=[ref]))
        assert 'absent' in str(ex)


def test_argument_validation():
    """
    schema_diagram() validates its arguments.
    """
    for args in (dict(title='title'),
                 dict(groups="student,person"),
                 dict(tables="student,person"),
                 dict(tables=['absent']),
                 dict(tables=[1]),
                 dict(style=light),
                 dict(stylesheet='light'),
                 dict(additional_refs='student(id) references person'),
                 dict(additional_refs=['a'])):
        expect_ex(ValueError,lambda: schema_diagram(
            DB/"registration.sql",**args))  #type:ignore


def test_bad_style():
    """
    Styles validate their bases and their initializer arguments.
    """
    assert TitleStyle()
    assert ClusterStyle()
    assert SubschemaStyle()
    assert DiagramStyle()

    expect_ex(ValueError,lambda: TitleStyle(ClusterStyle()))   # type:ignore
    expect_ex(ValueError,lambda: ClusterStyle(TitleStyle()))   # type:ignore
    expect_ex(ValueError,lambda: SubschemaStyle(TitleStyle())) # type:ignore
    expect_ex(ValueError,lambda: DiagramStyle(TitleStyle()))   # type:ignore

    for args in (dict(face=1), dict(face=''),
                 dict(size='8'), dict(size=0),
                 dict(color=1), dict(color='#12'),
                 dict(decoration=0), dict(decoration='XX'),
                 dict(align=0), dict(align='XX')):
        expect_ex(ValueError,lambda: TitleStyle(**args)) #type:ignore

    for args in (dict(bgcolor=1), dict(bgcolor='#12'),
                 dict(border_style=0), dict(border_style='XX'),
                 dict(border_width='1'), dict(border_width=-1),
                 dict(border_rounded=0),
                 dict(border_color=1), dict(border_color='#12'),
                 dict(margin='1'), dict(margin=-1)):
        expect_ex(ValueError,lambda: ClusterStyle(**args)) #type:ignore

    for args in (dict(bgcolor=1), dict(bgcolor='#12')):
        expect_ex(ValueError,lambda: SubschemaStyle(**args)) #type:ignore

    for args in (dict(rankdir=0), dict(rankdir='XX'),
                 dict(separation="1.0"), dict(separation=0),
                 dict(show_indexed=1),
                 dict(full_indicia=1),
                 dict(column_spec=0), dict(column_spec='XX'),
                 dict(bgcolor=1), dict(bgcolor='#12'),
                 dict(border_width='1'), dict(border_width=-1),
                 dict(border_color=1), dict(border_color='#12'),
                 dict(tablename_face=1), dict(tablename_face=''),
                 dict(tablename_size='8'), dict(tablename_size=0),
                 dict(tablename_color=1), dict(tablename_color='#12'),
                 dict(tablename_bgcolor=1), dict(tablename_bgcolor='#12'),
                 dict(tableinfo_face=1), dict(tableinfo_face=''),
                 dict(tableinfo_bgcolor=1), dict(tableinfo_bgcolor='#12'),
                 dict(colname_size='8'), dict(colname_size=0),
                 dict(colname_color=1), dict(colname_color='#12'),
                 dict(coltype_face=1), dict(coltype_face=''),
                 dict(coltype_color=1), dict(coltype_color='#12'),
                 dict(indicator_size='8'), dict(indicator_size=0),
                 dict(pk_color=1), dict(pk_color='#12'),
                 dict(fk_color=1), dict(fk_color='#12'),
                 dict(u_color=1), dict(u_color='#12'),
                 dict(g_color=1), dict(g_color='#12'),
                 dict(n_color=1), dict(n_color='#12'),
                 dict(d_color=1), dict(d_color='#12'),
                 dict(r_color=1), dict(r_color='#12'),
                 dict(edge_path=0), dict(edge_path='XX'),
                 dict(edge_cue=0), dict(edge_cue='XX'),
                 dict(edge_width='1'), dict(edge_width=-1),
                 dict(edge_color=1), dict(edge_color='#12'),
                 dict(pad="not a pad"), dict(pad=(0,-1)),
                 dict(pad=(1,2,3))):
        expect_ex(ValueError,lambda: DiagramStyle(**args)) #type:ignore
