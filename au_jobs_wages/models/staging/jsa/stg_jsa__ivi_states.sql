WITH source AS (
    SELECT * FROM {{ source('jsa', 'ivi_anzsco4_states')}}
),
unpivoted AS (
    SELECT
        source.record:ANZSCO_CODE::string        as anzsco_code,
        trim(source.record:ANZSCO_TITLE::string) as anzsco_title,
        trim(source.record:state::string)        as state_code,
        try_to_date(f.key, 'YYYY-MM-DD')         as month_start_date,
        f.value::string                          as raw_value,
        source._loaded_at                        as loaded_at
     from source,
        lateral flatten(input => source.record) as f
)

SELECT
    anzsco_code,
    anzsco_title,
    state_code,
    month_start_date,
    try_to_double(raw_value)            AS job_ads_3mth_avg,
    coalesce(raw_value = '.', false)    AS is_suppressed,
    loaded_At
FROM unpivoted
WHERE month_start_date IS NOT NULL
  AND anzsco_code != '.'   -- 7 occupations have '.' instead of an ANZSCO code and no published values; excluded