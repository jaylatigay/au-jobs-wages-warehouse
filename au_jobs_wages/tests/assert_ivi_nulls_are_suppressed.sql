-- Fails if an ad count is missing for any reason other than a published full stop.
{{ config(severity = 'warn') }}


select
    anzsco_code,
    state_code,
    month_start_date
from {{ ref('stg_jsa__ivi_states') }}
where job_ads_3mth_avg is null
    and not is_suppressed
