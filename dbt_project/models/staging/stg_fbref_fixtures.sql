-- models/staging/stg_fbref_fixtures.sql
-- Limpa as partidas da Copa 2026 vindas do schedule do FBref.
-- No FBref o time da casa tem o código do país no FIM ("Mexico mx") e o
-- visitante no INÍCIO ("za South Africa"); aqui removemos ambos.
-- Mantém só partidas já jogadas (com placar).

with source as (
    select * from {{ source('raw_fbref', 'fbref_fixtures') }}
),

renamed as (
    select
        match_date::date                                    as match_date,
        nullif(match_time, '')                              as match_time,
        regexp_replace(home_team, '\s+[a-z]{2,3}$', '')     as home_team,
        regexp_replace(away_team, '^[a-z]{2,3}\s+', '')     as away_team,
        home_goals::integer                                 as home_score,
        away_goals::integer                                 as away_score,
        (home_goals::integer + away_goals::integer)         as total_goals,
        replace(venue, ' (Neutral Site)', '')               as venue,
        nullif(referee, '')                                 as referee,
        nullif(replace(attendance, ',', ''), '')::integer   as attendance
    from source
    where home_goals is not null
)

select * from renamed
