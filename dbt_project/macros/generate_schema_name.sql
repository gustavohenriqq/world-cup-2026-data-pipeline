{#
    Sobrescreve o comportamento padrão do dbt, que prefixa o schema do profile
    (ex: marts_marts, marts_staging). Aqui usamos o +schema definido em
    dbt_project.yml como nome final do schema (staging, intermediate, marts),
    batendo com os schemas criados em sql/init.sql e com o que o Looker Studio espera.
#}
{% macro generate_schema_name(custom_schema_name, node) -%}
    {%- if custom_schema_name is none -%}
        {{ target.schema }}
    {%- else -%}
        {{ custom_schema_name | trim }}
    {%- endif -%}
{%- endmacro %}
