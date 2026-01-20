import streamlit as st
import sqlite3
import pandas as pd
import altair as alt
from scipy import stats

conn = sqlite3.connect('cell-count.db')
cursor = conn.cursor()

st.title('Cell Count Analysis')

# """
# sample: the sample id as in column sample in cell-count.csv
# total_count: total cell count of sample
# population: name of the immune cell population (e.g. b_cell, cd8_t_cell, etc.)
# count: cell count
# percentage: relative frequency in percentage
# """
query = """
    WITH SampleTotals AS (
        SELECT sample_id, SUM(count) as total_count
        FROM cell_data
        GROUP BY sample_id
    )
    SELECT 
        cd.sample_id, 
        st.total_count, 
        cd.cell_type as population, 
        cd.count, 
        (CAST(cd.count AS FLOAT) / st.total_count) * 100 as percentage
    FROM cell_data cd
    JOIN SampleTotals st ON cd.sample_id = st.sample_id
    ORDER BY cd.sample_id, cd.cell_type;
"""

df = pd.read_sql_query(query, conn)

st.subheader("Data Overview - Cell Population Frequencies")
st.dataframe(df)

# """
# Compare the differences in cell population relative frequencies of melanoma patients receiving miraclib who respond (responders) versus those who do not (non-responders), with the overarching aim of predicting response to the treatment miraclib. Response information can be found in column "response", with value "yes" for responding and value "no" for non-responding. Please only include PBMC samples.
# Visualize the population relative frequencies comparing responders versus non-responders using a boxplot of for each immune cell population.
# Report which cell populations have a significant difference in relative frequencies between responders and non-responders. Statistics are needed to support any conclusion to convince Yah of Bob’s findings. 
# """

query_analysis = """
    WITH FilteredSamples AS (
        SELECT 
            s.sample_id,
            sub.response
        FROM samples s
        JOIN subjects sub ON s.subject_id = sub.subject_id
        WHERE sub.condition = 'melanoma' 
          AND sub.treatment = 'miraclib'
          AND s.sample_type = 'PBMC'
          AND sub.response IN ('yes', 'no')
    ),
    SampleTotals AS (
        SELECT sample_id, SUM(count) as total_count
        FROM cell_data
        GROUP BY sample_id
    )
    SELECT 
        fs.sample_id,
        fs.response,
        cd.cell_type as population,
        cd.count,
        (CAST(cd.count AS FLOAT) / st.total_count) * 100 as percentage
    FROM FilteredSamples fs
    JOIN cell_data cd ON fs.sample_id = cd.sample_id
    JOIN SampleTotals st ON fs.sample_id = st.sample_id;
"""

df_analysis = pd.read_sql_query(query_analysis, conn)

st.subheader("Statistical Analysis")
st.write("Population: Melanoma patients, Treatment: Miraclib, Sample Type: PBMC")

if not df_analysis.empty:
    # Visualization using Altair
    chart = alt.Chart(df_analysis).mark_boxplot().encode(
        x=alt.X('response:N', title='Response'),
        y=alt.Y('percentage:Q', title='Relative Frequency (%)'),
        color='response:N',
        column=alt.Column('population:N', title='Cell Population')
    ).properties(
        width=150
    )
    st.altair_chart(chart)

    # Statistical Analysis
    st.markdown("### Statistical Significance (t-test)")
    results = []
    populations = df_analysis['population'].unique()
    
    for pop in populations:
        responders = df_analysis[(df_analysis['population'] == pop) & (df_analysis['response'] == 'yes')]['percentage']
        non_responders = df_analysis[(df_analysis['population'] == pop) & (df_analysis['response'] == 'no')]['percentage']
        
        if len(responders) > 1 and len(non_responders) > 1:
            t_stat, p_val = stats.ttest_ind(responders, non_responders, equal_var=False)
            significant = "Yes" if p_val < 0.05 else "No"
            results.append({
                "Cell Population": pop,
                "P-value": f"{p_val:.4f}",
                "Significant (p<0.05)": significant
            })
    
    st.table(pd.DataFrame(results))
else:
    st.warning("No data found matching the criteria.")

# Early Treatment Effects Analysis
st.subheader("Data Subset Analysis")
query_baseline = """
    SELECT 
        s.sample_id,
        sub.project_id,
        sub.subject_id,
        sub.response,
        sub.sex
    FROM samples s
    JOIN subjects sub ON s.subject_id = sub.subject_id
    WHERE sub.condition = 'melanoma' 
      AND sub.treatment = 'miraclib'
      AND s.sample_type = 'PBMC'
      AND s.time_from_treatment_start = 0
"""

df_baseline = pd.read_sql_query(query_baseline, conn)

if not df_baseline.empty:
    st.write(f"Identified {len(df_baseline)} baseline samples.")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Samples per Project**")
        st.table(df_baseline['project_id'].value_counts().reset_index().rename(columns={'index': 'Project', 'project_id': 'Count'}))
        
    with col2:
        st.markdown("**Subjects: Responders vs Non-Responders**")
        subject_responses = df_baseline.drop_duplicates('subject_id')['response'].value_counts()
        st.table(subject_responses.reset_index().rename(columns={'index': 'Response', 'response': 'Count'}))

    with col3:
        st.markdown("**Subjects: Sex Distribution**")
        subject_sex = df_baseline.drop_duplicates('subject_id')['sex'].value_counts()
        st.table(subject_sex.reset_index().rename(columns={'index': 'Sex', 'sex': 'Count'}))
else:
    st.info("No baseline samples found matching criteria.")

st.subheader("For melanoma males, what is the average number of B cells for responders at time = 0?")
query_melanoma_males = """
    SELECT 
        cd.count
    FROM samples s
    JOIN subjects sub ON s.subject_id = sub.subject_id
    JOIN cell_data cd ON s.sample_id = cd.sample_id
    WHERE sub.condition = 'melanoma' 
      AND sub.treatment = 'miraclib'
      AND s.sample_type = 'PBMC'
      AND s.time_from_treatment_start = 0
      AND sub.sex = 'M'
      AND sub.response = 'yes'
      AND cd.cell_type = 'b_cell'
"""

df_melanoma_males = pd.read_sql_query(query_melanoma_males, conn)

if not df_melanoma_males.empty:
    avg_b_cells = df_melanoma_males['count'].mean()
    st.metric(label="Average B Cells (Melanoma, Male, Responder, Baseline)", value=f"{avg_b_cells:.2f}")
else:
    st.info("No samples found matching the specific criteria (Melanoma, Male, Responder, Baseline).")