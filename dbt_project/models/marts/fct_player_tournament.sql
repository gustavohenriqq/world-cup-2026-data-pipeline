-- models/marts/fct_player_tournament.sql
-- Stats por jogador no torneio (Copa 2026) — tabela de jogadores do dashboard.
-- Fonte: FBref (standard + shooting + misc). Sem xG/xA nem passing/possession,
-- que o FBref não publica com dados para a Copa 2026 durante o torneio.

with players as (
    select * from {{ ref('stg_fbref_players') }}
),

final as (
    select
        player_name,
        position,
        position_pt,
        team,
        flag,
        flag_url,
        flag || ' ' || player_name       as jogador,
        age,
        matches_played,
        starts,
        minutes,

        -- Ofensivo
        goals,
        assists,
        goals + assists                  as goal_contributions,
        goal_contributions_per_90,
        penalties_scored,
        penalties_attempted,
        shots,
        shots_on_target,
        shots_on_target_pct,
        goals_per_shot,

        -- Defensivo / físico
        tackles_won,
        interceptions,
        fouls_committed,
        fouls_drawn,
        offsides,
        own_goals,

        -- Disciplina
        yellow_cards,
        red_cards,

        scraped_at
    from players
    where player_name is not null
      and minutes > 0
    order by goals desc, assists desc
)

select * from final
