-- =====================================================================================
-- 0156_r19_9_database_owner: the application's login no longer owns the repository database (Release 19.9, D1274;
--   the full test of 25 Dec 2026: "the application's login cannot drop or change tables" failed, eax_app owning
--   everything; owner, 09:42: "Fix it properly now"). eax/db_owner.py hands the database to the installer's login at
--   the API's start (python -m eax.db_owner settle); the application's login reads and changes rows only. Two things
--   the application's login could do as the owner are kept here, without it owning anything:
--   1. the row-security bypass (eax.rls_bypass) counted for the tables' owner only (the API's login, and its SECURITY
--      DEFINER report functions, which run as the owner); it now counts for the owner and the API's own login
--      (__APP_LOGIN__ is put in by the migration's wrapper from EAX_DB_USER); any other login still gets nothing from it;
--   2. history.row_versions stays append-only; its guard lets a DELETE through in a transaction that set
--      eax.history_forget (the history rule, condensing a model's history, a self-test's purge: eax/db_owner.py
--      history_deletes), where the owner used to switch the guard off. An UPDATE is always refused.
-- Functions only; no table changes.
-- =====================================================================================

CREATE OR REPLACE FUNCTION core.may_read_model(p_model bigint) RETURNS boolean LANGUAGE sql STABLE AS $$
    SELECT (current_setting('eax.rls_bypass', true) = 'on'
            AND (current_user::regrole = (SELECT relowner::regrole FROM pg_class WHERE oid = 'core.models'::regclass)
                 OR current_user::text = '__APP_LOGIN__'))
        OR core.sees_every_model()
        OR p_model = ANY (core.readable_models())
$$;

CREATE OR REPLACE FUNCTION history.refuse_change() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'DELETE' AND current_setting('eax.history_forget', true) = 'on' THEN
        RETURN OLD;
    END IF;
    RAISE EXCEPTION USING MESSAGE = 'history.row_versions is append-only: ' || TG_OP || ' refused';
END;
$$;
