-- 01_warehouse_and_monitor.sql

USE ROLE SYSADMIN;      -- switches yo role allowed to create compute and dbs

-- makes the compute engine or warehouse (runs the SQL scripts and costs credits)
CREATE WAREHOUSE IF NOT EXISTS TRANSFORM_WH
    WAREHOUSE_SIZE = 'XSMALL'   -- smallest and cheeapest size for warehouse
    AUTO_SUSPEND = 60           -- turns the warehouse off after 60 sec idle (so its stops costing credits)
    AUTO_RESUME = TRUE          -- wakes warehouse up when query arrives
    INITIALLY_SUSPENDED = TRUE  -- stops the warehouse from turning on as soon as it's created
    COMMENT = 'dbt and ad hoc work for au-jobs-wages-warehouse';  --label

-- The trial's default warehouse: make it stop quickly too
ALTER WAREHOUSE IF EXISTS COMPUTE_WH SET AUTO_SUSPEND = 60;

    
USE ROLE ACCOUNTADMIN;  -- top role, switches to this role as it can create resource montiors (only role that can do this)

-- makes a buget of 20 credits per month
CREATE RESOURCE MONITOR IF NOT EXISTS TRANSFORM_MONITOR
    WITH CREDIT_QUOTA = 20   -- XSMALL warehouse uses 1 credit per hour if run continously (10-second query costs about 1 minute, roughly 0.017 credits.)
    FREQUENCY = MONTHLY
    START_TIMESTAMP = IMMEDIATELY 
    TRIGGERS
        ON 75 PERCENT DO NOTIFY   -- sends notification
        ON 100 PERCENT DO SUSPEND  -- suspends the warehouse after running queiries finish (stops new quries from coming in whe 100% is reached)
        ON 110 PERCENT DO SUSPEND_IMMEDIATE;  -- stops all queiries even if they're not done running once this is reached

-- attaches the budget to the warehouse created
ALTER WAREHOUSE TRANSFORM_WH SET RESOURCE_MONITOR = TRANSFORM_MONITOR;

-- check: lists the warehouse to know it exists. 
SHOW WAREHOUSES LIKE 'TRANSFORM_WH';

