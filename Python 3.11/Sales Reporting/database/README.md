# Supplied SQLite database

`schema.sql` defines the `sales` table. `sales.json` contains the six public example records. Each JSON field maps to the column with the same name; absent fields and explicit null values become SQL NULL. Text columns use SQLite's BINARY collation, and quantities and prices use INTEGER values.

The supplied HTTP launcher creates `<SERVICE_DATA>/sales.sqlite3` from these files when the database file is absent. `SERVICE_DATA` defaults to `data`; an existing database is preserved on restart. The server uses `PORT`, defaulting to 8000. No database service, credentials or connection URLs are required.

The supplied query method opens the database read-only. It accepts named `$name` parameters, where the name matches `[A-Za-z_][A-Za-z0-9_]*`; parameter-map keys omit `$`. Values are scalar values, and unused parameter entries are allowed. Query results are row objects. The supplied `keyspace` member identifies the quoted `sales` table. Keep reporting operations in SQL as required by the statement.

Native tests prepare separate temporary databases from their own fixtures and remove them afterward. Database initialization is supplied infrastructure; candidates implement the report handler.
