-- One-time RDS setup, run by hand. Replace <app_role> and <password>.

-- 1. Before the migrations:
CREATE DATABASE frenchtutordb;
CREATE ROLE french_tutor_export LOGIN PASSWORD '<password>';
GRANT CONNECT ON DATABASE frenchtutordb TO french_tutor_export;

-- 2. Connect to frenchtutordb and run migrations/*.sql in filename order.

-- 3. After the migrations. App role: data only, no DDL.
GRANT CONNECT ON DATABASE frenchtutordb TO <app_role>;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO <app_role>;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO <app_role>;
