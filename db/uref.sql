--
-- Table with (child1) and without (child2) at-most-one references to a parent
-- table where the child2 references are uniquely indexed, just in a
-- disqualifying way.
--

begin transaction;

drop table if exists parent;
drop table if exists child1;
drop table if exists child2;

create table parent (
    a text primary key,
    b text,
    c text unique
) strict;

create table child1 (
    a text not null,
    b text,
    parent_a text unique references parent(a),
    parent_c text not null references parent(c)
) strict;

create unique index child1_parent_c on child1(parent_c);

create table child2 (
    a text not null,
    b text,
    parent_a text references parent(a),
    parent_c text not null references parent(c)
) strict;

create unique index child2_parent_a on child2(parent_a, parent_a||parent_a);
create unique index child2_parent_c on child2(parent_c) where b == 'a';

commit;
