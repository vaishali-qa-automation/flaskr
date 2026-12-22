drop table if exists comments;
drop table if exists entries;
create table entries (
  id integer primary key autoincrement,
  title text not null,
  'text' text not null
);
create table comments (
  id integer primary key autoincrement,
  entry_id integer not null references entries(id),
  author text not null,
  body text not null,
  created_at timestamp not null default current_timestamp
);
create index comments_entry_id on comments (entry_id, created_at, id);
