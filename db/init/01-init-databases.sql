-- Local only: runs once, on a new data volume.
CREATE DATABASE frenchtutordb;
CREATE ROLE french_tutor_export LOGIN PASSWORD 'french_tutor_export_pass';

CREATE ROLE keycloak LOGIN PASSWORD 'keycloak_pass';
CREATE DATABASE keycloak OWNER keycloak;

REVOKE CONNECT ON DATABASE frenchtutordb FROM PUBLIC;
REVOKE CONNECT ON DATABASE keycloak FROM PUBLIC;
GRANT CONNECT ON DATABASE frenchtutordb TO french_tutor_export;
GRANT CONNECT ON DATABASE keycloak TO keycloak;
