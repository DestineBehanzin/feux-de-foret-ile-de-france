-- Résultats des règles de qualité, une ligne par règle et par exécution (QUA-9).
CREATE TABLE IF NOT EXISTS audit.quality_results (
    result_id   BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    run_id      UUID NOT NULL,
    executed_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    regle       TEXT NOT NULL,
    source      TEXT NOT NULL,
    dimension   TEXT NOT NULL,
    severite    TEXT NOT NULL CHECK (severite IN ('block', 'warn')),
    mesure      NUMERIC,
    seuil       TEXT NOT NULL,
    resultat    TEXT NOT NULL,
    decision    TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_quality_results_run ON audit.quality_results(run_id);
