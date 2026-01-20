-- Database Schema Creation
CREATE TABLE IF NOT EXISTS projects (
    project_id TEXT PRIMARY KEY
);

CREATE TABLE IF NOT EXISTS subjects (
    subject_id TEXT PRIMARY KEY,
    project_id TEXT,
    condition TEXT,
    age INTEGER,
    sex TEXT,
    treatment TEXT,
    response TEXT,
    FOREIGN KEY(project_id) REFERENCES projects(project_id)
);

CREATE TABLE IF NOT EXISTS samples (
    sample_id TEXT PRIMARY KEY,
    subject_id TEXT,
    sample_type TEXT,
    time_from_treatment_start INTEGER,
    FOREIGN KEY(subject_id) REFERENCES subjects(subject_id)
);

CREATE TABLE IF NOT EXISTS cell_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sample_id TEXT,
    cell_type TEXT,
    count INTEGER,
    FOREIGN KEY(sample_id) REFERENCES samples(sample_id)
);

-- Temporary table for CSV import
CREATE TABLE temp_import (
    project TEXT,
    subject TEXT,
    condition TEXT,
    age INTEGER,
    sex TEXT,
    treatment TEXT,
    response TEXT,
    sample TEXT,
    sample_type TEXT,
    time_from_treatment_start INTEGER,
    b_cell INTEGER,
    cd8_t_cell INTEGER,
    cd4_t_cell INTEGER,
    nk_cell INTEGER,
    monocyte INTEGER
);

-- CSV Import (SQLite shell command)
.mode csv
.import cell-count.csv temp_import

-- Remove header row if imported
DELETE FROM temp_import WHERE project = 'project';

-- Normalize Data
-- 1. Projects
INSERT OR IGNORE INTO projects (project_id)
SELECT DISTINCT project FROM temp_import;

-- 2. Subjects
INSERT OR IGNORE INTO subjects (subject_id, project_id, condition, age, sex, treatment, response)
SELECT DISTINCT subject, project, condition, age, sex, treatment, response FROM temp_import;

-- 3. Samples
INSERT OR IGNORE INTO samples (sample_id, subject_id, sample_type, time_from_treatment_start)
SELECT DISTINCT sample, subject, sample_type, time_from_treatment_start FROM temp_import;

-- 4. Cell Data (Unpivot)
INSERT INTO cell_data (sample_id, cell_type, count)
SELECT sample, 'b_cell', b_cell FROM temp_import
UNION ALL
SELECT sample, 'cd8_t_cell', cd8_t_cell FROM temp_import
UNION ALL
SELECT sample, 'cd4_t_cell', cd4_t_cell FROM temp_import
UNION ALL
SELECT sample, 'nk_cell', nk_cell FROM temp_import
UNION ALL
SELECT sample, 'monocyte', monocyte FROM temp_import;

-- Cleanup
DROP TABLE temp_import;
