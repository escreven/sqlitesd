begin;

drop table if exists shelf;
drop table if exists book;
drop table if exists copy;
drop table if exists checkout;

create table shelf (
    id integer primary key,
    section text not null,
    number integer not null,
    capacity integer not null check (capacity > 0),
    unique (section, number)
) strict;

create table book (
    id integer primary key,
    isbn text unique,
    title text not null,
    author text not null,
    publication_year integer
) strict;

create table copy (
    book_id integer not null,
    book_no integer not null,
    shelf_id integer not null,
    position integer check (position > 0),
    barcode text not null unique,
    unique (shelf_id, position),
    check ((shelf_id is null) = (position is null)),
    primary key (book_id, book_no)
) strict;

create table checkout (
    id integer primary key,
    book_id integer not null,
    book_no integer not null,
    borrower text not null,
    checkout_date text not null,
    due_date text not null,
    return_date text,
    check (due_date >= checkout_date),
    check (return_date >= checkout_date)
) strict;

--
-- Implicit foreign keys (enforced by the application):
--
--      copy (book_id) references book
--      copy (shelf_id) references shelf
--      checkout (book_id, book_no) references copy
--

end;
