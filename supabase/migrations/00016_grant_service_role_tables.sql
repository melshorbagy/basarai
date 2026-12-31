-- ========================================
-- Grant the backend's role access to app tables
-- ========================================
-- The backend connects as service_role (SUPABASE_SECRET_KEY). Earlier
-- migrations relied on Supabase's old default of granting every new table in
-- public to the API roles. Newer projects no longer do that, so on a fresh
-- project every query failed with "permission denied for table ...".
--
-- Only service_role is granted: anon and authenticated stay without access
-- (auth is Clerk, and the browser never queries these tables directly).
-- New tables must add their own GRANT, like 00014_admin_views.sql does.

GRANT SELECT, INSERT, UPDATE, DELETE
  ON profiles, brands, brand_kits, provider_keys, generations
  TO service_role;
