begin transaction;

drop table if exists zone;

create table site (
    id        integer primary key,
    code      text not null unique,
    name      text not null,
    timezone  text not null,
    latitude  real not null,
    longitude real not null,
    notes     text
) strict;

create table model (
    id           integer primary key,
    name         text    not null unique,
    type         text    not null,
    manufacturer text    not null,
    part_number  text    not null,
    rated_flow   real    not null,
    min_pressure real    not null,
    max_pressure real    not null
    check (rated_flow > 0),
    check (min_pressure > 0),
    check (max_pressure >= min_pressure)
) strict;

create table zone (
    id        integer primary key,
    code      text    not null unique,
    enabled   integer not null default 0,
    display   text    generated always as (
      upper(code) || ' (' || iif(enabled,'Enabled','Disabled') || ')'),
    site_id   integer references site,
    installer text,
    notes     text
) strict;

create index zone_installer on zone(installer);
create index zone_site on zone(site_id);

create table emitter (
    zone_id    integer not null,
    emitter_no integer not null,
    offset_m   real    not null,
    model_id   integer not null references model,
    enabled    integer not null default 0,
    status     text    not null default 'ok',
    primary key (zone_id, emitter_no),
    foreign key (zone_id) references zone,
    check (offset_m > 0),
    check (status in ('ok', 'clogged', 'leaking', 'missing'))
) strict;

create index emitter_model on emitter(model_id);

create table drip (
    zone_id    integer not null,
    emitter_no integer not null,
    compensated integer not null default(1),
    outlets     integer not null default(1),
    primary key (zone_id, emitter_no),
    foreign key (zone_id, emitter_no) references emitter,
    check (compensated in (0,1)),
    check (outlets > 0)
) strict;

commit;
