DROP USER IF EXISTS "pfms_reader"@"localhost";
DROP USER IF EXISTS "pfms_app"@"localhost";

-- Read-only role
CREATE USER "pfms_reader"@"localhost" IDENTIFIED BY "Reader@2024!";
GRANT SELECT ON pfms_db.* TO "pfms_reader"@"localhost";

-- Application role
CREATE USER "pfms_app"@"localhost" IDENTIFIED BY "AppUser@2024!";
GRANT SELECT, INSERT, UPDATE, DELETE ON pfms_db.* TO "pfms_app"@"localhost";
GRANT EXECUTE ON pfms_db.* TO "pfms_app"@"localhost";
FLUSH PRIVILEGES;