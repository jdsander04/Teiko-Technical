# Teiko Cell Count Analysis

This project provides an interactive dashboard to analyze cell population frequencies in melanoma patients, focusing on the effects of Miraclib treatment.

## Dashboard
Access the live dashboard here: [https://jdsander04-teiko.streamlit.app/](https://jdsander04-teiko.streamlit.app/)

## Code Structure & Design

The project is designed with a separation of data processing and data presentation:

*   **`import.sql`**: This SQL script handles the ETL (Extract, Transform, Load) process. It reads the raw `cell-count.csv` file, normalizes the data, and populates the SQLite database. Using SQL for this ensures data integrity and allows for complex relational mapping during import.
*   **`cell-count.db`**: A SQLite relational database that stores the structured data. SQLite was chosen for its zero-configuration, serverless nature, which is ideal for portable analysis applications.
*   **`app.py`**: The main application file built with **Streamlit**. It connects to the database, executes analytical queries, and visualizes the results. Streamlit was selected for its ability to rapidly build interactive data applications with Python.

## Database Schema

The database follows a normalized **Third Normal Form (3NF)** schema to reduce redundancy and ensure data integrity.

### Tables
1.  **`projects`**: Stores unique project identifiers.
    *   *Columns*: `project_id` (PK)
2.  **`subjects`**: Contains patient-level metadata.
    *   *Columns*: `subject_id` (PK), `project_id` (FK), `condition`, `age`, `sex`, `treatment`, `response`
3.  **`samples`**: Represents individual biological samples taken from subjects.
    *   *Columns*: `sample_id` (PK), `subject_id` (FK), `sample_type`, `time_from_treatment_start`
4.  **`cell_data`**: Stores the actual measurement data in a "long" format.
    *   *Columns*: `id` (PK), `sample_id` (FK), `cell_type`, `count`

### Rationale & Scalability
*   **Normalization**: Breaking down the data into hierarchical entities (Project -> Subject -> Sample) eliminates data duplication. If hundreds of projects were added, the `projects` table would grow, but the structure would remain efficient.
*   **Long Format for Metrics**: Storing cell counts in a long format (one row per cell type per sample) rather than a wide format (columns for each cell type) allows for effortless scaling. If new cell types are discovered or if we need to analyze millions of samples, this structure supports efficient aggregation and filtering without altering the table schema.
*   **Indexing**: The Foreign Keys provide natural join points, ensuring that queries connecting samples to clinical outcomes remain fast even as the dataset grows to thousands of samples.

## Running the Code

Follow these steps to reproduce the environment and outputs, specifically for **GitHub Codespaces**.

### 1. Environment Setup
The repository includes a `requirements.txt` file with all necessary dependencies.

```bash
pip install -r requirements.txt
```

### 2. Database Initialization
Before running the app, you must populate the database from the raw CSV file.

```bash
# Ensure cell-count.csv is in the root directory
sqlite3 cell-count.db < import.sql
```

### 3. Running the Application
Launch the Streamlit dashboard:

```bash
streamlit run app.py
```

Codespaces should automatically detect the running service and provide a notification to open the application in your browser.
