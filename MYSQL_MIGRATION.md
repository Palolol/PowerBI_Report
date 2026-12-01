# Migrating the SQL Server backup to MySQL

The `.bak` file in this project is a Microsoft SQL Server backup. MySQL cannot
read or convert it directly. Restore it to SQL Server first, migrate the
database to MySQL, then create a MySQL dump.

## 1. Restore the backup to the project's SQL Server

The backup is at `db-backup/AdventureWorksDW2025.bak`. The Docker Compose setup
mounts that directory into the SQL Server container at `/backup`.

Connect to the project's SQL Server using the VS Code MSSQL extension, then
find the logical data and log file names in the backup:

```sql
RESTORE FILELISTONLY
FROM DISK = N'/backup/AdventureWorksDW2025.bak';
```

Use the logical names returned above in the restore command. Replace the
placeholders with those exact names:

```sql
RESTORE DATABASE AdventureWorksDW2025
FROM DISK = N'/backup/AdventureWorksDW2025.bak'
WITH
  MOVE N'<logical-data-file-name>' TO N'/var/opt/mssql/data/AdventureWorksDW2025.mdf',
  MOVE N'<logical-log-file-name>'  TO N'/var/opt/mssql/data/AdventureWorksDW2025_log.ldf',
  RECOVERY,
  STATS = 5;
```

If `RESTORE FILELISTONLY` returns additional data files, add a `MOVE` clause for
each one, using a distinct destination filename. If a database with this name
already exists, do not overwrite it unless you are sure you no longer need it.

## 2. Migrate the restored database to MySQL

Use a migration tool that supports SQL Server as the source and MySQL as the
target, or export the SQL Server tables to CSV and import them into MySQL after
creating compatible MySQL tables.

Review the converted schema and data. SQL Server and MySQL use different data
types, SQL syntax, and features; views, stored procedures, and other database
objects may need manual changes. Validate row counts and important reports
before relying on the migrated database.

## 3. Create a MySQL SQL dump

After migration, run `mysqldump` against the MySQL database to create a logical
SQL backup:

```bash
mysqldump -u <mysql-user> -p <mysql-database> > AdventureWorksDW2025.sql
```

The command prompts for the MySQL password. The resulting `.sql` file is a
dump of the MySQL database; it is not a conversion of the original `.bak`.
