--
-- Table name order is quoted because order is a keyword.
--
-- Table name "order line" is quoted because it includes a space.
--
-- Only "order line" need be quoted with used in a TABLES or REFERENCE
-- argument on the sqlitesd command line.
--

begin transaction;

drop table if exists "order";
drop table if exists "order line";

create table "order" (
    id         integer not null primary key,
    customer   text    not null,
    order_date text    not null
) strict;

create table "order line" (
    order_id   integer not null,
    line_no    integer not null,
    product    text    not null,
    quantity   integer not null,
    unit_price integer not null,
    primary key (order_id, line_no),
    foreign key (order_id) references "order",
    check (line_no > 0),
    check (quantity > 0),
    check (unit_price >= 0)
) strict, without rowid;

commit;
