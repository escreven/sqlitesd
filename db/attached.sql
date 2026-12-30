--
--  Generating a schema diagram from this script fails because it includes an
--  ATTACH statement which is not executed and a CREATE TABLE statement which
--  references the attached database schema.
--

attach database 'attached.db' as attached;

create table if not exists attached.example (a integer, b text);
