CREATE OR REPLACE FUNCTION public.set_admin(p_group_id bigint, p_id text, p_is_admin boolean)
 RETURNS void
 LANGUAGE plpgsql
AS $function$
declare
    v_members jsonb;
begin
    select members into v_members
    from public."group"
    where id = p_group_id
    for update;

    if not exists (
        select 1 from jsonb_array_elements(v_members) as e where e->>'id' = p_id
    ) then
        raise exception 'Member not found';
    end if;

    select jsonb_agg(
        case when e->>'id' = p_id
             then jsonb_set(e, '{isAdmin}', to_jsonb(p_is_admin))
             else e end
        order by n)
    into v_members
    from jsonb_array_elements(v_members) with ordinality as t(e, n);

    if not exists (
        select 1 from jsonb_array_elements(v_members) as e where (e->>'isAdmin')::boolean
    ) then
        raise exception 'Group needs at least one admin';
    end if;

    update public."group" set members = v_members where id = p_group_id;
end;
$function$;
