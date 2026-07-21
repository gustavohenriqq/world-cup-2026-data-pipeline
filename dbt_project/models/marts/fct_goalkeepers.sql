-- models/marts/fct_goalkeepers.sql
-- Ranking de GOLEIROS da Copa 2026 (por jogador), agregado das partidas ESPN.
-- Defesas, gols sofridos, jogos e média de defesas por jogo.

with ps as (
    select * from {{ source('raw_espn', 'espn_player_match_stats') }}
    where position in ('G', 'GK')
),

agg as (
    select
        player                                              as goleiro,
        team,
        count(*) filter (where appearances::int > 0)        as jogos,
        sum(saves::int)                                     as defesas,
        sum("goalsConceded"::int)                           as gols_sofridos,
        sum("shotsFaced"::int)                              as chutes_enfrentados
    from ps
    where player is not null
    group by player, team
),

-- bandeiras: reaproveita o flag_url ja montado no mart de jogadores (FBref),
-- casando pelo nome do time; os 5 casos abaixo tem grafia diferente na ESPN
flags as (
    select distinct team, flag_url
    from {{ ref('fct_player_tournament') }}
    where flag_url is not null
),

final as (
    select
        a.goleiro,
        a.team,
        coalesce(pt.team_pt, a.team)                        as team_pt,
        a.jogos,
        a.defesas,
        a.gols_sofridos,
        a.chutes_enfrentados,
        round(a.defesas::numeric / nullif(a.jogos, 0), 1)   as defesas_por_jogo,
        -- save%: um chute no alvo ou vira gol ou e defendido
        -- (ESPN nao preenche shotsFaced, entao usamos defesas + gols sofridos)
        round(a.defesas::numeric
              / nullif(a.defesas + a.gols_sofridos, 0) * 100, 1) as pct_defesas,
        coalesce(f.flag_url, case a.team
            when 'Bosnia-Herzegovina' then 'https://flagcdn.com/w40/ba.png'
            when 'Cape Verde'         then 'https://flagcdn.com/w40/cv.png'
            when 'South Korea'        then 'https://flagcdn.com/w40/kr.png'
            when 'Ivory Coast'        then 'https://flagcdn.com/w40/ci.png'
            when 'Iran'               then 'https://flagcdn.com/w40/ir.png'
        end)                                                as flag_url
    from agg a
    left join {{ ref('team_names_pt') }} pt on a.team = pt.team_en
    left join flags f on a.team = f.team
    where a.jogos > 0
)

select * from final
