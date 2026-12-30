--
-- For testing scripts including ALTER TABLE
--

create table initial (
    one integer primary key,
    two text not null,
    three real not null
);

alter
table initial
add column four decimal(6,2);

alter table initial drop column three;
alter table initial rename column two to second;
alter table initial alter second drop not null;

alter /* renaming */ table initial rename to final;
