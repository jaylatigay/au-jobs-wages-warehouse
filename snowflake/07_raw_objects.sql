USE ROLE LOADER;
USE SCHEMA AU_JOBS_WAGES.RAW;

-- File Format a saved set of instructions for how to read those files. NDJSON_FORMAT says each line of the file is one JSON object.
CREATE FILE FORMAT IF NOT EXISTS NDJSON_FORMAT
    TYPE = JSON 
    COMMENT = 'Newline-delimited JSON: one object per line';

-- NOTE: Database (AU_JOBS_WAGES) > Schema(RAW, STAGING, MARTS) > Objects (tables, file formats, stages)
-- Stage is a storage area inside Snowflake where files wait before they are loaded into a table. Think of it as a loading dock. Your Python script uploads the NDJSON files to LANDING_STAGE with PUT.
CREATE STAGE IF NOT EXISTS LANDING_STAGE
    FILE_FORMAT = NDJSON_FORMAT
    COMMENT = 'Files uploaded by ingest/load_to_snowflake.py';

-- makes the first table with four columns:
-- record is a VARIANT, which holds the whole spreadsheet row as JSON, exactly as published. You keep the raw shape and sort out columns later in dbt staging.
-- source_file is the file the row came from.
-- source_row_number is the row's line number in that file.
-- _loaded_at is the time of the load.
CREATE TABLE IF NOT EXISTS JSA_IVI_ANZSCO4_STATES (
    record              VARIANT         COMMENT   'One spreadsheet row, as published',
    source_file         VARCHAR         COMMENT   'Staged file the row came from',
    source_row_number   NUMBER          COMMENT   'Line number within the file',
    _loaded_at          TIMESTAMP_LTZ   COMMENT   'When the load ran'
);

-- just coppies the columns and type in JSA_IVI_ANZSCO4_STATES
--  same column structure and data type of columns
-- LIKE copies the structure only, never the rows.
CREATE TABLE IF NOT EXISTS JSA_IVI_ANZSCO2_REGIONS LIKE JSA_IVI_ANZSCO4_STATES;
CREATE TABLE IF NOT EXISTS ABS_WPI LIKE JSA_IVI_ANZSCO4_STATES;
CREATE TABLE IF NOT EXISTS ABS_CPI LIKE JSA_IVI_ANZSCO4_STATES;

SHOW TABLES IN SCHEMA AU_JOBS_WAGES.RAW; -- shows the tables stored in the raw schema of the database
SHOW GRANTS ON TABLE AU_JOBS_WAGES.RAW.ABS_CPI; -- shows which roles can access the table ABS_CPI and the privelege they have