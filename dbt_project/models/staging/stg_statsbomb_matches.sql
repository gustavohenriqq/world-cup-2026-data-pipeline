-- models/staging/stg_statsbomb_matches.sql
-- Limpa e padroniza as partidas da Copa 2022.
-- Obs: o statsbombpy já retorna os campos achatados (strings),
-- por isso usamos as colunas direto, sem extração JSON (->>).

with source as (
    select * from {{ source('raw_statsbomb', 'statsbomb_matches') }}
),

renamed as (
    select
        match_id::integer                           as match_id,
        match_date::date                            as match_date,
        kick_off::time                              as kick_off,
        competition                                 as competition_name,
        season                                      as season_name,
        competition_stage                           as stage,
        home_team                                   as home_team_name,
        away_team                                   as away_team_name,
        home_score::integer                         as home_score,
        away_score::integer                         as away_score,
        stadium                                     as stadium_name,
        referee                                     as referee_name,
        (home_score > away_score)                   as home_win,
        (home_score = away_score)                   as draw,
        (away_score > home_score)                   as away_win,
        (home_score + away_score)::integer          as total_goals,
        loaded_at
    from source
)

select * from renamed
