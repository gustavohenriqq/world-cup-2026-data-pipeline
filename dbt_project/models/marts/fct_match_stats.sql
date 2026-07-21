-- models/marts/fct_match_stats.sql
-- Tabela fato com estatísticas por partida (Copa 2026)
-- Conectada ao Looker Studio

with matches as (
    select * from {{ ref('stg_fd_matches') }}
),

teams as (
    select * from {{ ref('stg_fd_teams') }}
),

final as (
    select
        m.match_id,
        m.match_date,
        m.match_datetime_utc,
        m.stage,
        -- fase traduzida para o dashboard em português
        case m.stage
            when 'GROUP_STAGE'     then 'Fase de Grupos'
            when 'LAST_32'         then '32 avos'
            when 'LAST_16'         then 'Oitavas'
            when 'QUARTER_FINALS'  then 'Quartas de Final'
            when 'SEMI_FINALS'     then 'Semifinal'
            when 'THIRD_PLACE'     then 'Disputa de 3º'
            when 'FINAL'           then 'Final'
            else m.stage
        end                                     as stage_pt,
        m.match_group,
        m.match_status,

        -- Times
        m.home_team,
        m.away_team,
        coalesce(hpt.team_pt, m.home_team)      as home_team_pt,
        coalesce(apt.team_pt, m.away_team)      as away_team_pt,

        -- Placar (real, sem os pênaltis)
        m.home_score,
        m.away_score,
        m.total_goals,
        m.winner,

        -- Disputa de pênaltis
        m.decided_on_penalties,
        m.penalty_home,
        m.penalty_away,
        m.advanced_team,
        coalesce(adv.team_pt,
                 case when m.advanced_team = 'Draw' then 'Empate'
                      else m.advanced_team end)  as advanced_team_pt,

        -- Estádio e árbitro
        m.stadium_name,
        m.referee_name,
        m.referee_country,

        -- Flags úteis para filtros no Looker Studio
        m.is_draw,
        (m.total_goals >= 3)                    as high_scoring_game,
        m.home_score - m.away_score             as goal_difference

    from matches m
    left join {{ ref('team_names_pt') }} hpt on m.home_team    = hpt.team_en
    left join {{ ref('team_names_pt') }} apt on m.away_team    = apt.team_en
    left join {{ ref('team_names_pt') }} adv on m.advanced_team = adv.team_en
)

select * from final
