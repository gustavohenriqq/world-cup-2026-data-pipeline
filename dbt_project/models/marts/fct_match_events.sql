-- models/marts/fct_match_events.sql
-- Timeline das partidas da Copa 2026 (gols e cartões) via ESPN.
-- Uma linha por evento, com minuto, jogador, time e tipo traduzido.

with ev as (
    select * from {{ source('raw_espn', 'espn_match_events') }}
),

m as (
    select * from {{ source('raw_espn', 'espn_matches') }}
),

final as (
    select
        ev.match_id,
        m.match_date::date                          as match_date,
        m.stage_note                                as fase,
        ev.minute                                   as minuto,
        -- ordena cronologicamente: "90'+2'" vira 90.02 (depois do 90', antes do 91')
        split_part(replace(ev.minute, chr(39), ''), '+', 1)::numeric
        + coalesce(nullif(split_part(replace(ev.minute, chr(39), ''), '+', 2), '')::numeric, 0)
          / 100.0                                   as minuto_ordem,
        ev.period::integer                          as periodo,
        ev.event_type,
        case ev.event_type
            when 'Goal'             then '⚽ Gol'
            when 'Own Goal'         then '⚽ Gol contra'
            when 'Penalty - Scored' then '⚽ Gol de pênalti'
            when 'Yellow Card'      then '🟨 Cartão amarelo'
            when 'Red Card'         then '🟥 Cartão vermelho'
            else ev.event_type
        end                                         as evento_pt,
        ev.player                                   as jogador,
        ev.team,
        coalesce(pt.team_pt, ev.team)               as team_pt,
        coalesce(fl.flag_url, case ev.team
            when 'Bosnia-Herzegovina' then 'https://flagcdn.com/w40/ba.png'
            when 'Cape Verde'         then 'https://flagcdn.com/w40/cv.png'
            when 'South Korea'        then 'https://flagcdn.com/w40/kr.png'
            when 'Ivory Coast'        then 'https://flagcdn.com/w40/ci.png'
            when 'Iran'               then 'https://flagcdn.com/w40/ir.png'
        end)                                        as flag_url,
        ev.description                              as descricao,
        ev.scoring                                  as foi_gol
    from ev
    join m on ev.match_id = m.match_id
    left join {{ ref('team_names_pt') }} pt on ev.team = pt.team_en
    left join (
        select distinct team, flag_url
        from {{ ref('fct_player_tournament') }}
        where flag_url is not null
    ) fl on ev.team = fl.team
)

select * from final
