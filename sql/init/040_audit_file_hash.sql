-- Empreinte SHA-256 du fichier charge : evite de recharger le meme fichier
-- (et donc de dupliquer les rejets et les copies d'archive).
ALTER TABLE audit.load_log
    ADD COLUMN IF NOT EXISTS file_hash CHAR(64);

CREATE INDEX IF NOT EXISTS idx_load_log_file_hash
    ON audit.load_log(source_name, file_hash);
