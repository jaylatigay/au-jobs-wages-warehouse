USE ROLE SECURITYADMIN;

-- creates new role called "TRANSFORMER" 
CREATE ROLE IF NOT EXISTS TRANSFORMER
    COMMENT = 'dbt: reads RAW, builds STAGING and MARTS';
-- makes the role TRANSFORMER a child of SYSADMIN (inherits - all capabilities of SYSADMIN, TRANSFORMER can do or access)
-- best practice to do this so custom roles don't end up orphaned outside hierarchy
GRANT ROLE TRANSFORMER TO ROLE SYSADMIN; 

-- Snowflake permissions work in layers: warehouse, then database, then schema, then tables. The role needs USAGE at each level above the thing it touches.
-- gives TRANSFORMER role permission to use TRANSFORM_WH (warehouse compute) -- without it, dbt can't execute anything,
-- see and enter the database AU_JOB_WAGES
-- NOTE: USAGE only mean "can access it", it doesn't allow reading tables or creating anything
GRANT USAGE ON WAREHOUSE TRANSFORM_WH TO ROLE TRANSFORMER;
GRANT USAGE ON DATABASE AU_JOBS_WAGES TO ROLE TRANSFORMER;

-- "ALL TABLES" only covers existing tables, a snapshot at that moment (hence you need a version for future)
-- Without the FUTURE grant, dbt couldn't read them until you re-ran the grant each time.
-- Together, 2 and 3 mean dbt can always read everything in RAW.
-- SELECT is granted on tables and views, not on the schema itself.
-- role only gets SELECT, so dbt can read RAW but can't change or delete it.
-- USAGE is about access to a container. It lets a role see and enter a warehouse, database or schema. It never lets you read data.
-- SELECT is about reading data. It applies to tables and views, and lets you query the rows.

-- SELECT is about reading data. It applies to tables and views, and lets you query the rows.
GRANT USAGE ON SCHEMA AU_JOBS_WAGES.RAW TO ROLE TRANSFORMER;    -- allows access to the RAW schema of the AU_JOBS_WAGES database
GRANT SELECT ON ALL TABLES IN SCHEMA AU_JOBS_WAGES.RAW TO ROLE TRANSFORMER; -- let's the role read every table that exists currently in schema
GRANT SELECT ON FUTURE TABLES IN SCHEMA AU_JOBS_WAGES.RAW TO ROLE TRANSFORMER; -- lets the role read tables that will be made in the future

-- NOTE:
--Write has no single "write" privilege. Snowflake splits it by what you're doing:

-- Add, change or delete rows in an existing table: INSERT, UPDATE, DELETE, TRUNCATE on that table.
-- Create new objects: CREATE TABLE, CREATE VIEW on a schema.
-- Ownership: whoever creates an object owns it and can do anything to it.

-- SELECT isn't the only privilege you can grant on a single table. INSERT, UPDATE, DELETE and TRUNCATE are table-level too. What's true is that SELECT is the read privilege, and you can grant it on one table, like GRANT SELECT ON TABLE AU_JOBS_WAGES.RAW.JSA_VACANCIES TO ROLE TRANSFORMER;.

-- STAGING and MARTS: dbt builds tables and views here
-- TRANSFORMER can enter the STAGING and MARTS schemas and create tables and views in them.
GRANT USAGE, CREATE TABLE, CREATE VIEW ON SCHEMA AU_JOBS_WAGES.STAGING TO ROLE TRANSFORMER; 
GRANT USAGE, CREATE TABLE, CREATE VIEW ON SCHEMA AU_JOBS_WAGES.MARTS TO ROLE TRANSFORMER; 


SHOW GRANTS TO ROLE TRANSFORMER;

-- SHOW FUTURE GRANTS IN SCHEMA AU_JOBS_WAGES.RAW;