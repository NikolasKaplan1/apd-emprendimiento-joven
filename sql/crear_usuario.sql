-- Usuario con el que Pentaho entra en MySQL para cargar el almacén.
-- Solo tiene permisos sobre las bases staging y almacen (mínimo privilegio),
-- y solo puede conectarse desde el mismo ordenador (localhost).
--
-- Se ejecuta una vez, como root y después de crear_staging.sql y crear_almacen.sql:
--   mysql -u root -p < sql/crear_usuario.sql
--
-- Antes, cambia las dos CAMBIA_ESTA_CLAVE por la contraseña que quieras y ponla también
-- en ~/.kettle/kettle.properties con una línea DB_PASS=tu_clave.
-- No subas tu contraseña al repositorio.

-- Si el usuario ya existía con otra contraseña, CREATE USER IF NOT EXISTS no la cambia
-- y Pentaho daría «Access denied». Por eso después se fija con ALTER USER.
CREATE USER IF NOT EXISTS 'apd'@'localhost' IDENTIFIED BY 'CAMBIA_ESTA_CLAVE';
ALTER USER 'apd'@'localhost' IDENTIFIED BY 'CAMBIA_ESTA_CLAVE';
GRANT ALL PRIVILEGES ON staging.* TO 'apd'@'localhost';
GRANT ALL PRIVILEGES ON almacen.* TO 'apd'@'localhost';
SHOW GRANTS FOR 'apd'@'localhost';
