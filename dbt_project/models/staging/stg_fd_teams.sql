-- models/staging/stg_fd_teams.sql

with source as (
    select * from {{ source('raw_football_data', 'fd_teams') }}
),

renamed as (
    select
        team_id::integer    as team_id,
        name                as team_name,
        short_name,
        tla                 as team_code,
        crest_url,
        country,
        confederation,
        coach               as head_coach,
        loaded_at
    from source
)

select * from renamed
