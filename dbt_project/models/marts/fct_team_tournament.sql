-- models/marts/fct_team_tournament.sql
-- Desempenho das seleções considerando TODOS os jogos (grupos + mata-mata),
-- agregado a partir das partidas (fct via stg_fd_matches).
-- Obs: jogo decidido nos pênaltis conta como EMPATE para ambos (padrão FIFA).

with matches as (
    select * from {{ ref('stg_fd_matches') }}
),

per_team as (
    -- perspectiva do mandante
    select
        home_team                                       as team,
        home_score                                      as gols_pro,
        away_score                                      as gols_contra,
        case when home_score > away_score then 1 else 0 end as vitoria,
        case when home_score = away_score then 1 else 0 end as empate,
        case when home_score < away_score then 1 else 0 end as derrota
    from matches

    union all

    -- perspectiva do visitante
    select
        away_team,
        away_score,
        home_score,
        case when away_score > home_score then 1 else 0 end,
        case when away_score = home_score then 1 else 0 end,
        case when away_score < home_score then 1 else 0 end
    from matches
),

agg as (
    select
        team                                    as team_name,
        count(*)                                as jogos,
        sum(vitoria)                            as vitorias,
        sum(empate)                             as empates,
        sum(derrota)                            as derrotas,
        sum(gols_pro)                           as gols_pro,
        sum(gols_contra)                        as gols_contra,
        sum(gols_pro) - sum(gols_contra)        as saldo_gols,
        sum(vitoria) * 3 + sum(empate)          as pontos,
        -- aproveitamento = pontos conquistados / pontos possíveis (jogos × 3)
        round((sum(vitoria) * 3 + sum(empate))::numeric
              / (count(*) * 3) * 100, 1)        as aproveitamento_pct
    from per_team
    group by team
),

final as (
    select
        a.*,
        coalesce(pt.team_pt, a.team_name)   as team_pt,   -- nome em português
        t.crest_url,
        t.confederation
    from agg a
    left join {{ ref('stg_fd_teams') }} t   on a.team_name = t.team_name
    left join {{ ref('team_names_pt') }} pt on a.team_name = pt.team_en
)

select * from final
