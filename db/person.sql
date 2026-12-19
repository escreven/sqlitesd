--
-- Person subset of registration.sql.
--

begin transaction;

drop table if exists person;
drop table if exists instructor;
drop table if exists student;

--
-- If a person is an instructor and a student, the instructor type must be
-- student.  A person may not be a participant in meetings that overlap in
-- time.
--

create table person (
    id          integer not null primary key,
    family_name text,
    middle_name text,
    given_name  text    not null,
    email       text    not null unique,
    phone       text,
    report_name text generated always as (
        ifnull(family_name || ', ', '') ||
        given_name || ifnull(' ' || middle_name, '')) virtual
) strict;

create index person_name on person(family_name, middle_name, given_name);

create table instructor (
    id         integer not null primary key references person,
    office_id  integer,
    type       text    not null,
    check (type in ('professor', 'lecturer', 'student'))
) strict;

create table student (
    id    integer not null primary key references person,
    level text    not null,
    check (level in ('undergraduate', 'graduate'))
) strict;

commit;
