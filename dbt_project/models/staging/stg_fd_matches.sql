-- models/staging/stg_fd_matches.sql
-- Limpa e padroniza as partidas da Copa 2026.
-- IMPORTANTE: a football-data.org SOMA a disputa de pênaltis no `fullTime`
-- (ex: 1-1 no tempo normal + 3-4 nos pênaltis vira fullTime 4-5). Por isso
-- reconstruímos o placar REAL a partir de regularTime + extraTime, e tratamos
-- a disputa de pênaltis separadamente.

with source as (
    select * from {{ source('raw_football_data', 'fd_matches') }}
),

calc as (
    select
        match_id::integer                               as match_id,
        utc_date::timestamptz                           as match_datetime_utc,
        utc_date::date                                  as match_date,
        status                                          as match_status,
        stage,
        "group"                                         as match_group,
        home_team,
        away_team,
        venue                                           as stadium_name,
        referee_name,
        referee_country,
        duration,
        score_winner,

        -- Placar REAL (fim do jogo, sem os pênaltis):
        -- em jogo de pênalti = tempo normal + prorrogação; senão = fullTime.
        case when duration = 'PENALTY_SHOOTOUT'
             then coalesce(reg_home::integer, 0) + coalesce(et_home::integer, 0)
             else coalesce(ft_home::integer, 0)
        end                                             as home_score,
        case when duration = 'PENALTY_SHOOTOUT'
             then coalesce(reg_away::integer, 0) + coalesce(et_away::integer, 0)
             else coalesce(ft_away::integer, 0)
        end                                             as away_score,

        -- Disputa de pênaltis (separada)
        (duration = 'PENALTY_SHOOTOUT')                 as decided_on_penalties,
        pen_home::integer                               as penalty_home,
        pen_away::integer                               as penalty_away,

        loaded_at
    from source
    where status = 'FINISHED'
),

final as (
    select
        *,
        home_score + away_score                         as total_goals,
        (home_score = away_score)                       as is_draw,
        -- Vencedor DENTRO das quatro linhas (empate se decidido nos pênaltis)
        case
            when home_score > away_score then home_team
            when away_score > home_score then away_team
            else 'Draw'
        end                                             as winner,
        -- Quem AVANÇOU (inclui quem passou nos pênaltis)
        case score_winner
            when 'HOME_TEAM' then home_team
            when 'AWAY_TEAM' then away_team
            else 'Draw'
        end                                             as advanced_team
    from calc
)

select * from final
