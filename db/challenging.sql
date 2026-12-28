drop table if exists t1;
/* comment */ drop table
    if exists
t2;
drop table if exists t3;
-- drop table if exists t4;
drop trigger if exists T;
# comment?  must be at beginning of line

--
-- Now create the tables
--

.print Creating t1

/***/create table t1 (
    a references t2(a) /*;*/,
    b, --;
    c
);  -- with comment

 create trigger T
after delete on t1
begin
    insert into t2 values (1);
    insert into t2 values (2);
end;

create table t2 (a); create table t3(
    b);

-- should be skipped when loading schema from script; fails if executed
release savepoint does_not_exist;

create unique index main
.print on t1(b)
;

select 'a
literal;
string' "A Literal",
2 ` ;backticks `,
3 [ The;
third
];

-- no newline after t3
drop table t3