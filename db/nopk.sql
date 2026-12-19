--
-- Tables without declared primary keys.
--

begin transaction;

drop table if exists parent;
drop table if exists child;

create table parent (
    a text not null,
    b text,
    c text unique,
    d text not null unique
) strict;

create table child (
    a text not null,
    b text,
    parent_c text references parent(c),
    parent_d text not null references parent(d)
) strict;

commit;
