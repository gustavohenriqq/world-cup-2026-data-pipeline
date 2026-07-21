CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS intermediate;
CREATE SCHEMA IF NOT EXISTS marts;

COMMENT ON SCHEMA raw         IS 'Dados brutos extraídos das fontes';
COMMENT ON SCHEMA staging     IS 'Dados limpos e tipados';
COMMENT ON SCHEMA intermediate IS 'Joins e lógica de negócio';
COMMENT ON SCHEMA marts       IS 'Tabelas finais para o dashboard';
