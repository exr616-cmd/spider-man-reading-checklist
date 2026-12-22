-- Comic Orders database setup.
-- Paste all of this into Supabase > SQL Editor > New query, then press Run.
-- Safe to run more than once.

-- Usernames (public, for profiles and read-alongs later)
create table if not exists public.profiles (
  id uuid primary key references auth.users (id) on delete cascade,
  username text not null unique check (username ~ '^[a-z0-9_]{3,20}$'),
  created_at timestamptz not null default now()
);
alter table public.profiles enable row level security;
drop policy if exists "Usernames are public" on public.profiles;
create policy "Usernames are public" on public.profiles for select using (true);

-- Each reader's saved progress (private to them)
create table if not exists public.progress (
  user_id uuid primary key references auth.users (id) on delete cascade,
  data jsonb not null default '{}'::jsonb,
  updated_at timestamptz not null default now()
);
alter table public.progress enable row level security;
drop policy if exists "Read own progress" on public.progress;
drop policy if exists "Add own progress" on public.progress;
drop policy if exists "Change own progress" on public.progress;
create policy "Read own progress" on public.progress for select using ((select auth.uid()) = user_id);
create policy "Add own progress" on public.progress for insert with check ((select auth.uid()) = user_id);
create policy "Change own progress" on public.progress for update using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);

-- Individual ratings (private rows; only the averages are public)
create table if not exists public.ratings (
  user_id uuid not null references auth.users (id) on delete cascade,
  library text not null check (char_length(library) <= 40),
  issue_id text not null check (char_length(issue_id) <= 60),
  rating numeric(3,1) not null check (rating >= 1 and rating <= 10),
  updated_at timestamptz not null default now(),
  primary key (user_id, library, issue_id)
);
create index if not exists ratings_library_issue on public.ratings (library, issue_id);
alter table public.ratings enable row level security;
drop policy if exists "Read own ratings" on public.ratings;
drop policy if exists "Add own ratings" on public.ratings;
drop policy if exists "Change own ratings" on public.ratings;
drop policy if exists "Remove own ratings" on public.ratings;
create policy "Read own ratings" on public.ratings for select using ((select auth.uid()) = user_id);
create policy "Add own ratings" on public.ratings for insert with check ((select auth.uid()) = user_id);
create policy "Change own ratings" on public.ratings for update using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);
create policy "Remove own ratings" on public.ratings for delete using ((select auth.uid()) = user_id);

-- Make a profile when someone signs up, using the username they chose
create or replace function public.handle_new_user()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  begin
    insert into public.profiles (id, username)
    values (new.id, lower(new.raw_user_meta_data ->> 'username'));
  exception when unique_violation or check_violation or not_null_violation then
    -- Taken, missing or invalid: give them an automatic name they can change later
    insert into public.profiles (id, username)
    values (new.id, 'reader_' || substr(replace(new.id::text, '-', ''), 1, 10));
  end;
  return new;
end;
$$;
drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created after insert on auth.users
  for each row execute function public.handle_new_user();

-- Check a username before signing up
create or replace function public.username_available(p_username text)
returns boolean language sql stable security definer set search_path = '' as $$
  select p_username ~ '^[a-z0-9_]{3,20}$'
     and not exists (select 1 from public.profiles where username = p_username);
$$;

-- Replace the signed-in reader's ratings in one go: p_ratings is {"library": {"issue_id": 8.5, ...}, ...}
create or replace function public.sync_ratings(p_ratings jsonb)
returns void language plpgsql security invoker set search_path = '' as $$
declare uid uuid := auth.uid();
begin
  if uid is null then raise exception 'Not signed in'; end if;
  delete from public.ratings where user_id = uid;
  insert into public.ratings (user_id, library, issue_id, rating)
  select uid, lib.key, iss.key, round((iss.value #>> '{}')::numeric, 1)
  from jsonb_each(coalesce(p_ratings, '{}'::jsonb)) lib,
       jsonb_each(case when jsonb_typeof(lib.value) = 'object' then lib.value else '{}'::jsonb end) iss
  where jsonb_typeof(iss.value) = 'number'
    and (iss.value #>> '{}')::numeric between 1 and 10;
end;
$$;

-- Community averages for one reading order (anyone can read these)
create or replace function public.rating_stats(p_library text)
returns table (issue_id text, average numeric, votes integer)
language sql stable security definer set search_path = '' as $$
  select r.issue_id, round(avg(r.rating), 1), count(*)::integer
  from public.ratings r
  where r.library = p_library
  group by r.issue_id;
$$;

revoke all on function public.sync_ratings(jsonb) from public, anon;
grant execute on function public.sync_ratings(jsonb) to authenticated;
grant execute on function public.username_available(text) to anon, authenticated;
grant execute on function public.rating_stats(text) to anon, authenticated;

-- Let a reader delete their own account (their progress, ratings and profile go with it)
create or replace function public.delete_my_account()
returns void language plpgsql security definer set search_path = '' as $$
begin
  if auth.uid() is null then raise exception 'Not signed in'; end if;
  delete from auth.users where id = auth.uid();
end;
$$;
revoke all on function public.delete_my_account() from public, anon;
grant execute on function public.delete_my_account() to authenticated;
