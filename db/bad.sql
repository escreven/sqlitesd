--
--  A script with an intentional SQL statement error.
--

begin;

create table t1 (
    a,
    b
);

create table t2 (
    c,
    d,  -- extra comma
);

commit;
