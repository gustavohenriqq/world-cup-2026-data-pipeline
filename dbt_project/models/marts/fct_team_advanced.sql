-- models/marts/fct_team_advanced.sql
-- Métricas AVANÇADAS por seleção no torneio, agregadas das partidas (ESPN).
-- Traz o que não existia antes: posse de bola, precisão de passe, escanteios,
-- defesas do goleiro, cruzamentos, bolas longas e cortes.

with mc as (
    select * from {{ ref('fct_match_center') }}
),

agg as (
    select
        team,
        max(team_pt)                                            as team_pt,
        count(*)                                                as jogos,

        -- Posse e criação
        round(avg(posse_pct), 1)                                as posse_media_pct,
        sum(chutes)                                             as chutes,
        round(avg(chutes), 1)                                   as chutes_por_jogo,
        sum(chutes_no_alvo)                                     as chutes_no_alvo,
        sum(escanteios)                                         as escanteios,

        -- Passe
        sum(passes)                                             as passes,
        sum(passes_certos)                                      as passes_certos,
        round(sum(passes_certos)::numeric
              / nullif(sum(passes), 0) * 100, 1)                as precisao_passe_pct,
        sum(cruzamentos)                                        as cruzamentos,
        round(sum(cruzamentos_certos)::numeric
              / nullif(sum(cruzamentos), 0) * 100, 1)           as precisao_cruzamento_pct,
        sum(bolas_longas)                                       as bolas_longas,

        -- Defesa
        sum(desarmes)                                           as desarmes,
        sum(interceptacoes)                                     as interceptacoes,
        sum(cortes)                                             as cortes,
        sum(defesas_goleiro)                                    as defesas_goleiro,

        -- Disciplina e contexto
        sum(faltas)                                             as faltas,
        sum(impedimentos)                                       as impedimentos,
        sum(cartoes_amarelos)                                   as cartoes_amarelos,
        sum(cartoes_vermelhos)                                  as cartoes_vermelhos,
        sum(gols)                                               as gols,
        sum(gols_sofridos)                                      as gols_sofridos,
        round(avg(publico))                                     as publico_medio
    from mc
    group by team
),

-- escanteios/chutes CEDIDOS = o que o adversário fez em cada jogo do time
opp as (
    select
        a.team,
        sum(b.escanteios)   as escanteios_cedidos,
        sum(b.chutes)       as chutes_cedidos
    from mc a
    join mc b on a.match_id = b.match_id and a.team <> b.team
    group by a.team
),

final as (
    select
        agg.*,
        opp.escanteios_cedidos,
        opp.chutes_cedidos,
        -- eficiência: quantos chutes foram necessários por gol marcado
        round(agg.chutes::numeric / nullif(agg.gols, 0), 1)     as chutes_por_gol,
        -- conversão: % dos chutes que viraram gol (maior = mais eficiente)
        round(agg.gols::numeric / nullif(agg.chutes, 0) * 100, 1) as conversao_pct
    from agg
    left join opp on agg.team = opp.team
)

select * from final
