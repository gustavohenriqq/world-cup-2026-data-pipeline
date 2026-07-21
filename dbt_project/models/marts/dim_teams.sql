-- models/marts/dim_teams.sql
-- Dimensão seleções com desempenho acumulado no torneio

with teams as (
    select * from {{ ref('stg_fd_teams') }}
),

standings as (
    select * from {{ source('raw_football_data', 'fd_standings') }}
),

-- Agrega desempenho por time
team_performance as (
    select
        team_name,
        sum(played::integer)          as matches_played,
        sum(won::integer)             as wins,
        sum(draw::integer)            as draws,
        sum(lost::integer)            as losses,
        sum(goals_for::integer)       as goals_for,
        sum(goals_against::integer)   as goals_against,
        sum(goal_difference::integer) as goal_difference,
        sum(points::integer)          as points
    from standings
    group by team_name
),

final as (
    select
        t.team_id,
        t.team_name,
        t.short_name,
        t.team_code,
        t.country,
        t.confederation,
        t.head_coach,
        t.crest_url,
        coalesce(p.matches_played, 0)   as matches_played,
        coalesce(p.wins, 0)             as wins,
        coalesce(p.draws, 0)            as draws,
        coalesce(p.losses, 0)           as losses,
        coalesce(p.goals_for, 0)        as goals_for,
        coalesce(p.goals_against, 0)    as goals_against,
        coalesce(p.goal_difference, 0)  as goal_difference,
        coalesce(p.points, 0)           as points
    from teams t
    left join team_performance p on t.team_name = p.team_name
)

select * from final
