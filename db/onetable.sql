begin transaction;

drop table if exists example;

create table example (
    one   integer primary key,
    two   integer not null references example,
    three text unique,
    four  text default 'some value',
    five  text generated always as (lower(four)),
    six   text unique references example(three)
) strict;

commit;
