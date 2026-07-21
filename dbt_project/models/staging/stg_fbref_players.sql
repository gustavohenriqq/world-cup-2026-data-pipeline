-- models/staging/stg_fbref_players.sql
-- Consolida as tabelas FBref em uma visão por jogador (Copa 2026).
-- Usa as tabelas que têm dados no FBref para a Copa 2026: standard, shooting e misc.
-- (passing e possession não são publicadas com dados pelo FBref durante o torneio;
--  e xG/xA também ainda não estão disponíveis.)
-- O nome do time vem com prefixo de código de país no FBref ("ar Argentina");
-- aqui é limpo para o nome puro ("Argentina").

with standard as (
    select * from {{ source('raw_fbref', 'fbref_standard_stats') }}
),

shooting as (
    select * from {{ source('raw_fbref', 'fbref_shooting_stats') }}
),

misc as (
    select * from {{ source('raw_fbref', 'fbref_misc_stats') }}
),

joined as (
    select
        s.player_name,
        s.position,
        -- posição principal traduzida para português
        case split_part(s.position, ',', 1)
            when 'GK' then 'Goleiro'
            when 'DF' then 'Defensor'
            when 'MF' then 'Meio-campista'
            when 'FW' then 'Atacante'
            else s.position
        end                                             as position_pt,
        regexp_replace(s.team, '^[a-z]+\s+', '')        as team,
        -- emoji da bandeira: FBref traz o código do país no início do time
        -- (ex: "ar Argentina"); 2 letras ISO viram indicador regional,
        -- eng/sct usam a sequência de tag da bandeira da subdivisão
        case lower(split_part(s.team, ' ', 1))
            when 'eng' then E'\U0001F3F4\U000E0067\U000E0062\U000E0065\U000E006E\U000E0067\U000E007F'
            when 'sct' then E'\U0001F3F4\U000E0067\U000E0062\U000E0073\U000E0063\U000E0074\U000E007F'
            else chr(127397 + ascii(upper(substr(split_part(s.team, ' ', 1), 1, 1))))
              || chr(127397 + ascii(upper(substr(split_part(s.team, ' ', 1), 2, 1))))
        end                                             as flag,
        -- URL da imagem da bandeira (flagcdn) — renderiza em qualquer sistema,
        -- inclusive Windows (que não desenha emoji de bandeira de país)
        case lower(split_part(s.team, ' ', 1))
            when 'eng' then 'https://flagcdn.com/w40/gb-eng.png'
            when 'sct' then 'https://flagcdn.com/w40/gb-sct.png'
            else 'https://flagcdn.com/w40/' || lower(split_part(s.team, ' ', 1)) || '.png'
        end                                             as flag_url,
        -- o FBref grava idade como "anos-dias" (ex: 39-006); extrai só os anos
        split_part(s.age, '-', 1)::integer              as age,
        s.matches_played,
        s.starts,
        s.minutes,
        s.goals,
        s.assists,
        s.goals_plus_assists,
        -- vinham como texto do FBref; converte pra número
        nullif(replace(s.penalties_scored, ',', ''), '')::numeric    as penalties_scored,
        nullif(replace(s.penalties_attempted, ',', ''), '')::numeric as penalties_attempted,
        s.yellow_cards,
        s.red_cards,

        -- Finalização (shooting)
        nullif(replace(sh.shots, ',', ''), '')::numeric               as shots,
        nullif(replace(sh.shots_on_target, ',', ''), '')::numeric     as shots_on_target,
        nullif(replace(sh.shots_on_target_pct, ',', ''), '')::numeric as shots_on_target_pct,
        nullif(replace(sh.goals_per_shot, ',', ''), '')::numeric      as goals_per_shot,

        -- Defensivo / disciplina (misc)
        nullif(replace(m.tackles_won, ',', ''), '')::numeric     as tackles_won,
        nullif(replace(m.interceptions, ',', ''), '')::numeric   as interceptions,
        nullif(replace(m.fouls_committed, ',', ''), '')::numeric as fouls_committed,
        nullif(replace(m.fouls_drawn, ',', ''), '')::numeric     as fouls_drawn,
        nullif(replace(m.offsides, ',', ''), '')::numeric        as offsides,
        nullif(replace(m.own_goals, ',', ''), '')::numeric       as own_goals,

        -- Produção ofensiva por 90 minutos
        case
            when s.minutes > 0
            then round(((s.goals + s.assists)::numeric / s.minutes * 90), 3)
            else 0
        end as goal_contributions_per_90,

        s.scraped_at

    from standard s
    left join shooting sh on s.player_name = sh.player_name and s.team = sh.team
    left join misc     m  on s.player_name = m.player_name  and s.team = m.team
)

select * from joined
