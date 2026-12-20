USE ROLE SECURITYADMIN;

-- creates a LOADER role 
CREATE ROLE IF NOT EXISTS LOADER 
    COMMENT = 'Python ingestion: writes to RAW schema only';

-- Allows SYSADMIN to inherit grants of the role LOADER
-- best practice to do this so custom roles don't end up orphaned outside hierarchy
-- and admin can track what's happening
GRANT ROLE LOADER TO ROLE SYSADMIN;

GRANT USAGE ON WAREHOUSE TRANSFORM_WH TO ROLE LOADER;  -- makes LOADER be able to see contents of the warehouse TRANSFORM_WH
GRANT USAGE ON DATABASE AU_JOBS_WAGES TO ROLE LOADER; -- makes LOADER be able to see contents of the database AU_JOBS_WAGES
GRANT USAGE, CREATE TABLE, CREATE STAGE, CREATE FILE FORMAT   
    ON SCHEMA AU_JOBS_WAGES.RAW TO ROLE LOADER;                 -- Make loader to be able to see contents, make tables, stages, file formats

-- Let your own login switch to LOADER and TRANSFORMER for setup and testing
GRANT ROLE LOADER TO USER "latigayjaymart";   -- use " " since snowflake would see the characters as uppercase (will make it lowercase)
GRANT ROLE TRANSFORMER TO USER "latigayjaymart";

SHOW GRANTS TO ROLE LOADER;