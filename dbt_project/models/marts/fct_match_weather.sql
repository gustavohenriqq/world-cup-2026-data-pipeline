-- models/marts/fct_match_weather.sql
-- Partidas da Copa 2026 enriquecidas com o clima do dia no estádio (Open-Meteo).
-- 1 linha por partida: placar + estádio + temperatura/chuva/vento.

with fixtures as (
    select * from {{ ref('stg_fbref_fixtures') }}
),

weather as (
    select * from {{ source('raw_weather', 'match_weather') }}
),

final as (
    select
        f.match_date,
        f.match_time,
        f.home_team,
        f.away_team,
        coalesce(hpt.team_pt, f.home_team)  as home_team_pt,
        coalesce(apt.team_pt, f.away_team)  as away_team_pt,
        f.home_score,
        f.away_score,
        f.total_goals,
        f.venue,
        f.attendance,
        f.referee,

        -- Clima
        w.temp_mean_c,
        w.temp_max_c,
        w.temp_min_c,
        w.precipitation_mm,
        w.wind_max_kmh,

        -- Flags úteis pro dashboard
        (w.precipitation_mm >= 5)   as rainy_match,
        (w.temp_max_c >= 28)        as hot_match
    from fixtures f
    left join weather w
        on f.match_date = w.match_date
       and f.venue      = w.venue
    left join {{ ref('team_names_pt') }} hpt on f.home_team = hpt.team_en
    left join {{ ref('team_names_pt') }} apt on f.away_team = apt.team_en
)

select * from final
