-- models/marts/fct_match_center.sql
-- "Match centre" da Copa 2026: uma linha por TIME por PARTIDA, com as 28
-- estatísticas da ESPN + contexto do jogo (fase, estádio, público, adversário).
-- É a base para a página de detalhe de partida (estilo match centre).

with m as (
    select * from {{ source('raw_espn', 'espn_matches') }}
),

s as (
    select * from {{ source('raw_espn', 'espn_team_match_stats') }}
),

joined as (
    select
        m.match_id,
        m.match_date::date                              as match_date,
        m.stage_note                                    as fase,
        m.venue                                         as estadio,
        m.city                                          as cidade,
        m.attendance::integer                           as publico,
        m.status,

        s.team,
        s.home_away,
        case when s.home_away = 'home' then m.away_team else m.home_team end as adversario,
        case when s.home_away = 'home' then m.home_score else m.away_score end as gols,
        case when s.home_away = 'home' then m.away_score else m.home_score end as gols_sofridos,

        -- Posse e finalização
        s."possessionPct"::numeric                      as posse_pct,
        s."totalShots"::integer                         as chutes,
        s."shotsOnTarget"::integer                      as chutes_no_alvo,
        s."blockedShots"::integer                       as chutes_bloqueados,

        -- Passes
        s."totalPasses"::integer                        as passes,
        s."accuratePasses"::integer                     as passes_certos,
        round(s."accuratePasses"::numeric
              / nullif(s."totalPasses"::numeric, 0) * 100, 1) as precisao_passe_pct,
        s."totalCrosses"::integer                       as cruzamentos,
        s."accurateCrosses"::integer                    as cruzamentos_certos,
        s."totalLongBalls"::integer                     as bolas_longas,
        s."accurateLongBalls"::integer                  as bolas_longas_certas,

        -- Defesa
        s."totalTackles"::integer                       as desarmes,
        s."effectiveTackles"::integer                   as desarmes_certos,
        s."interceptions"::integer                      as interceptacoes,
        s."totalClearance"::integer                     as cortes,
        s."saves"::integer                              as defesas_goleiro,

        -- Disciplina e outros
        s."foulsCommitted"::integer                     as faltas,
        s."offsides"::integer                           as impedimentos,
        s."wonCorners"::integer                         as escanteios,
        s."yellowCards"::integer                        as cartoes_amarelos,
        s."redCards"::integer                           as cartoes_vermelhos
    from s
    join m on s.match_id = m.match_id
),

final as (
    select
        j.*,
        coalesce(tpt.team_pt, j.team)        as team_pt,
        coalesce(apt.team_pt, j.adversario)  as adversario_pt
    from joined j
    left join {{ ref('team_names_pt') }} tpt on j.team       = tpt.team_en
    left join {{ ref('team_names_pt') }} apt on j.adversario = apt.team_en
)

select * from final
