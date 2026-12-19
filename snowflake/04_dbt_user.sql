USE ROLE USERADMIN;

-- creates a user called DBT_SVC that dbt can use to login
CREATE USER IF NOT EXISTS DBT_SVC
    TYPE = SERVICE         -- marks the user as a program account. It can't have a password or use the web UI, so it can only connect through code with a key. (key-pair auth for service users)
    DEFAULT_ROLE = TRANSFORMER              -- role it uses automatically when it connects, so dbt won't need to ask for one
    DEFAULT_WAREHOUSE = TRANSFORM_WH        -- compute it uses by default
    DEFAULT_NAMESPACE = AU_JOBS_WAGES.STAGING   -- the database and schema it starts in. A convenience default and doesn't grant anything
    RSA_PUBLIC_KEY = 'MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAtaKwMlR7v334C2yCn4Xwal0DOiWMc3V/bgdpMcgwDnZekCcbLwh2IVa20z7kcI9OxoLtRMqW71AynAMKSWvVNA14DgCbxQ46hG4rZLF/alYWfsW3JTcliNlY6G7M+aiIQm01TNJQHN5a++srRYaMP1nqZ2Md/euwGIPUSDm68RUPhbWfMnmoHLCm38jGL3UwAg2oFHGXKGIh4FrPQhYS0HyZiTEG+rR8HLH5W0ffII0WdxOT8t4OzbGSZ33w1SXwKNwPgJzlCH9lI0AVPZwFe5TLB4kdjwhNQI86HCzIYZWgml+/7bDXMPFzMvo5YVkqN5MguMydxUsAPeyXcv5glwIDAQAB'
    COMMENT = 'dbt service user for au-jobs-wages-warehouse';

USE ROLE SECURITYADMIN;
GRANT ROLE TRANSFORMER TO USER DBT_SVC;

-- displays the user's settings (its profile),
DESC USER DBT_SVC;