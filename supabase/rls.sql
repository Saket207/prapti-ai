-- Access rules. Run this after schema.sql. You can run it again at any time.
--
-- The website reads and writes everything through the server, which uses the secret service key.
-- So a browser needs almost no direct access to the tables. Without these rules, a finder could
-- read the owner's handover code, and everybody could see who reported an item.

alter table public.profiles enable row level security;
alter table public.items enable row level security;
alter table public.item_secrets enable row level security;
alter table public.claims enable row level security;
alter table public.status_history enable row level security;

revoke all on public.items, public.item_secrets, public.claims, public.status_history, public.profiles
  from anon, authenticated;

-- People may see their own profile, and change their name. Never their role.
grant select on public.profiles to authenticated;
grant update (full_name, telegram_chat_id) on public.profiles to authenticated;

-- Remove the rules of the first version. They were too open.
drop policy if exists "profiles_select_own_or_admin" on public.profiles;
drop policy if exists "profiles_select_own" on public.profiles;
drop policy if exists "profiles_update_own" on public.profiles;
drop policy if exists "items_select" on public.items;
drop policy if exists "claims_select" on public.claims;
drop policy if exists "history_select" on public.status_history;
drop function if exists public.is_admin();

create policy "profiles_select_own" on public.profiles
  for select to authenticated
  using (id = (select auth.uid()));

create policy "profiles_update_own" on public.profiles
  for update to authenticated
  using (id = (select auth.uid()))
  with check (id = (select auth.uid()));

-- Photos: the bucket "originals" is private and has no rules, so only the server can open it.
-- The bucket "blurred" is public to read. Only the server can add photos.
