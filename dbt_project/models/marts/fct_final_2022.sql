-- models/marts/fct_final_2022.sql
-- Estatísticas da FINAL da Copa 2022 (Argentina 3x3 França) calculadas a partir
-- dos eventos StatsBomb. Uma linha por time.
-- Exclui a disputa de pênaltis (period 5) — só tempo normal + prorrogação.

with ev as (
    select *
    from {{ source('raw_statsbomb', 'statsbomb_events') }}
    where match_id = 3869685
      and period::int <= 4
      and team is not null
      and team <> 'nan'
),

agg as (
    select
        team,
        count(*) filter (where type = 'Shot')                                       as chutes,
        count(*) filter (where type = 'Shot' and shot_outcome in ('Goal','Saved'))  as chutes_no_alvo,
        count(*) filter (where type = 'Shot' and shot_outcome = 'Goal')             as gols,
        round(sum(case when type = 'Shot'
                       then shot_statsbomb_xg::numeric else 0 end), 2)              as xg,
        count(*) filter (where type = 'Pass')                                       as passes,
        count(*) filter (where type = 'Pass'
                          and (pass_outcome is null or pass_outcome = 'nan'))       as passes_certos,
        count(*) filter (where type = 'Foul Committed')                             as faltas,
        count(*) filter (where type = 'Pressure')                                   as pressoes,
        count(*) filter (where type = 'Dribble')                                    as dribles
    from ev
    group by team
),

final as (
    select
        a.team,
        coalesce(pt.team_pt, a.team)                                        as team_pt,
        a.gols,
        a.chutes,
        a.chutes_no_alvo,
        a.xg,
        a.passes,
        a.passes_certos,
        round(a.passes_certos::numeric / nullif(a.passes, 0) * 100, 1)      as precisao_passe_pct,
        -- posse aproximada pela participação nos passes certos
        round(a.passes_certos::numeric
              / nullif(sum(a.passes_certos) over (), 0) * 100, 1)           as posse_pct,
        a.faltas,
        a.pressoes,
        a.dribles
    from agg a
    left join {{ ref('team_names_pt') }} pt on a.team = pt.team_en
)

select * from final
