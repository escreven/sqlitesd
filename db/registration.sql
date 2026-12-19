--
-- Create the example schema, discarding any existing registration data.
-- Foreign key enforcement must also be enabled on each connection using it.
-- Dates use ISO 8601 YYYY-MM-DD format.
--

begin transaction;

drop table if exists person;
drop table if exists instructor;
drop table if exists student;
drop table if exists term;
drop table if exists course;
drop table if exists prerequisite;
drop table if exists satisfier;
drop table if exists room;
drop table if exists class;
drop table if exists assistant;
drop table if exists section;
drop table if exists meeting;
drop table if exists registration;
drop view if exists open_term;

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
    office_id  integer references room,
    type       text    not null,
    check (type in ('professor', 'lecturer', 'student'))
) strict;

create table student (
    id    integer not null primary key references person,
    level text    not null,
    check (level in ('undergraduate', 'graduate'))
) strict;

--
-- Term ids are assigned in strictly increasing in order consistent with
-- ascending start and end date order, and no two terms have overlapping date
-- ranges.
--
-- Terms begin with status planned, then progress through open, droponly,
-- closed, grading, then completed in that order.  The meaning of these status
-- values are
--
--     Status     Meaning
--     ---------  ------------------------------------
--     planned    Being defined, not yet available for registration
--     open       Registration and drops both allowed
--     droponly   Only drops allowed
--     closed     Neither registration nor drops allowed
--     grading    Classes finished; grading is ongoing
--     completed  Classes finished; all grades recorded
--
-- Classes start (usually) sometime after a term opens for registration and
-- finish sometime after the term becomes closed.  Its commmon for a term to
-- first open before the prior term classes finish.
--
-- Status transition constraints are compactly expressed by limitations on the
-- status of the immediately preceeding term:
--
--     Term with status  May be preceded by term with status
--     ----------------  ------------------------------------
--     planned           any
--     open              droponly, closed, grading, completed
--     droponly          completed
--     closed            completed
--     grading           completed
--     completed         completed
--
-- From the table above, its clear there can only be one open term, one
-- droponly term, and an open term must remain open until the prior term is
-- completed.  Furthermore, no planned term may precede any non-planned term.
--

create table term (
    id         integer not null primary key autoincrement,
    name       text    not null unique,
    start_date text    not null,
    end_date   text    not null,
    status     text    not null default 'planned',
    check (start_date <= end_date),
    check (start_date glob '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'),
    check (end_date glob '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'),
    check (status in ('planned', 'open', 'droponly', 'closed',
                      'grading', 'completed'))
) strict;

create unique index term_open on term(status)
where status = 'open';

create view open_term as
select id from term where status = 'open';

create table course (
    id          integer not null primary key,
    code        text    not null unique,
    title       text    not null,
    description text    not null,
    units       integer not null,
    check (units > 0)
) strict;

--
-- Prerequisite and satisfier form a CNF expression.  To take a course, a
-- strudent must satisfy each prerequisite.  A student satisfies a prerequisite
-- if the student has completed or is enrolled in a satisfier_id course in a
-- prior term.
--
-- A course doesn't necessarily have prerequisites, but all prerequisites have
-- a satisfier.
--

create table prerequisite (
    course_id    integer not null,
    prereq_no    integer not null,
    label        text    not null,
    primary key (course_id, prereq_no),
    foreign key (course_id) references course
) strict, without rowid;

create table satisfier (
    course_id    integer not null,
    prereq_no    integer not null,
    satisfier_id integer not null,
    primary key (course_id, prereq_no, satisfier_id),
    foreign key (course_id, prereq_no) references prerequisite,
    foreign key (satisfier_id) references course
) strict, without rowid;

create index satisfier_satisfier on satisfier(satisfier_id);

--
-- Room capacity refers to maximum number of students permitted when holding a
-- class meeting in the room.
--

create table room (
    id       integer not null primary key,
    building text    not null,
    number   text    not null,
    floor    integer not null,
    type     text    not null,
    capacity integer not null default 0,
    check (capacity >= 0),
    check (type in ('lecture', 'classroom', 'seminar',
                    'conference','office','lab')),
    unique (building, number)
) strict;

--
-- The capacity of the class at large is the sum of the capacities of its
-- sections.
--
-- Classes always have at least one section.  In the simplest case, there is
-- one section that never meets separately.  Classes should either have at
-- least one lecture meeting or every section should have at least one
-- discussion meeting.
--
-- Lectures should not overlap discussions.  No class should have more than one
-- lecture meeting per day, and no section should have more than one discussion
-- per day.
--
-- While a student can be an instructor, a student cannot be both an instructor
-- and an assistant in the same class.  It's not mandatory that teaching
-- assistants be graduate students, but it should be rare.
--
-- A class or section capacity cannot exceed the capacity of any meeting room.
--
-- Instructors and TAs cannot be double booked -- they can't be leading
-- meetings that overlap in time.
--

create table class (
    id            integer not null primary key,
    course_id     integer not null references course,
    term_id       integer not null references term,
    instructor_id integer not null references instructor
) strict;

create index class_course     on class(course_id);
create index class_term       on class(term_id);
create index class_instructor on class(instructor_id);

create table assistant (
    class_id   integer not null references class,
    student_id integer not null references student,
    primary key (class_id, student_id)
) strict, without rowid;

create index assistant_student on assistant(student_id);

create table section (
    class_id   integer not null,
    section_no integer not null,
    capacity   integer not null,
    lead_ta_id integer,
    primary key (class_id, section_no),
    foreign key (class_id) references class,
    foreign key (class_id, lead_ta_id) references assistant,
    check (capacity > 0)
) strict, without rowid;

create index section_lead_ta on section(class_id, lead_ta_id);

--
-- A meeting can be of the entire class (a lecture) or a section (a
-- discussion).  For entire class meetings, section_no is NULL.
-- Otherwise, class_id/section_no reference the particular section meeting.
--
-- Meetings overlapping in time cannot use the same room.
--

create table meeting (
    class_id    integer not null,
    meeting_no  integer not null,
    day_of_week integer not null,
    start_time  text    not null,
    end_time    text    not null,
    section_no  integer,
    room_id     integer not null,
    type        text    not null,
    primary key (class_id, meeting_no),
    foreign key (class_id) references class,
    foreign key (room_id) references room,
    foreign key (class_id, section_no) references section,
    check (day_of_week between 1 and 7),
    check (start_time < end_time),
    check (end_time glob '[0-2][0-9]:[0-5][0-9]' and end_time < '24:00'),
    check (start_time glob '[0-2][0-9]:[0-5][0-9]' and start_time < '24:00'),
    check (type in ('lecture', 'discussion'))
    check (type = 'lecture' and section_no is null or
           type = 'discussion' and section_no is not null)
) strict, without rowid;

create index meeting_room        on meeting(room_id);
create index meeting_section     on meeting(class_id, section_no);
create index meeting_day_of_week on meeting(day_of_week);

--
-- The initial status is always pending.  Transitions:
--
--      [insert] --> enrolled   : if term open, prereqs and capacity ok
--      [insert] --> waitlist   : if term open, prereqs ok but section full
--      waitlist --> enrolled   : if term open, capacity ok
--      waitlist --> canceled   : if term open
--      enrolled --> dropped    : if term open or droponly
--      enrolled --> completed  : if term grading
--      enrolled --> incomplete : if term grading
--
-- A registration can have status waitlist only as long as the term of the
-- class is open; before a term transitions from open, all waitlist
-- registrations are canceled.  During grading, the enrolled registrations
-- transition to either completed or incomplete.
--
--     Registration status  Consistent with term status
--     -------------------  ------------------------------------------
--     waitlist             open
--     enrolled             open, droponly, closed, grading
--     canceled             open, droponly, closed, grading, completed
--     dropped              open, droponly, closed, grading, completed
--     completed            grading, completed
--     incomplete           grading, completed
--
-- Planned terms can have no registrations of any kind.
--
-- Students must satisfy prerequisites to enroll in a class.  However, because
-- a prequisite may be satisifed by a prior term enrollment, it's possible for
-- a previously satisfied prerequisite to become unsatisfied if a student drops
-- or does not complete a course.  Such enrollments are canceled before the
-- enrollment term transistions to droponly (and is the reason why droponly is
-- not allowed until the prior term completes.)
--

create table registration (
    student_id integer not null,
    class_id   integer not null,
    section_no integer not null,
    status     text    not null,
    waitlist_priority integer,
    primary key (student_id, class_id),
    foreign key (student_id) references student,
    foreign key (class_id, section_no) references section,
    check (status in ('waitlist', 'enrolled', 'canceled',
                      'completed', 'dropped', 'incomplete')),
    check (status = 'waitlist' and waitlist_priority is not null
           and waitlist_priority > 0 or
           status <> 'waitlist' and waitlist_priority is null)
) strict, without rowid;

create index registration_section on registration(class_id, section_no);

create unique index registration_waitlist
    on registration(class_id, section_no, waitlist_priority)
    where status == 'waitlist';

create index registration_enrolled
    on registration(student_id, class_id)
    where status == 'enrolled';

commit;
