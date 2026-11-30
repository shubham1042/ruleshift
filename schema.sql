create table if not exists public.ruleshift_rooms (
  code text primary key,
  version bigint not null default 0,
  state jsonb not null,
  created_at timestamptz not null default now()
);
alter table public.ruleshift_rooms enable row level security;
revoke all on public.ruleshift_rooms from anon, authenticated;
grant select, insert, update, delete on public.ruleshift_rooms to service_role;
