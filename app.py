import streamlit as st
import pandas as pd
import plotly.express as px

# STEP 2 — Page Config
st.set_page_config(layout="wide")
st.title("Provisional Natality Data Dashboard")
st.subheader("Birth Analysis by State and Gender")

# STEP 3 — Load Data
try:
    df = pd.read_csv("Provisional_Natality_2025_CDC.csv")
except FileNotFoundError:
    st.error("Dataset file not found in repository.")
    st.stop()

# Normalize column names
df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(" ", "_")
)

# Required logical fields
required_fields = [
    "state_of_residence",
    "month",
    "month_code",
    "year_code",
    "sex_of_infant",
    "births"
]

missing_fields = [field for field in required_fields if field not in df.columns]

if missing_fields:
    st.error(f"Missing required logical fields: {missing_fields}")
    st.write(df.columns)
    st.stop()

# Convert births to numeric and drop nulls
df["births"] = pd.to_numeric(df["births"], errors="coerce")
df = df.dropna(subset=["births"])

# STEP 4 — Sidebar Filters
st.sidebar.header("Filters")

def build_multiselect(label, column_name):
    options = sorted(df[column_name].dropna().unique())
    options_with_all = ["All"] + options
    return st.sidebar.multiselect(label, options_with_all, default=["All"])

selected_months = build_multiselect("Select Month", "month")
selected_genders = build_multiselect("Select Gender", "sex_of_infant")
selected_states = build_multiselect("Select State", "state_of_residence")

# STEP 5 — Filtering Logic
filtered_df = df.copy()

if "All" not in selected_months:
    filtered_df = filtered_df[filtered_df["month"].isin(selected_months)]

if "All" not in selected_genders:
    filtered_df = filtered_df[filtered_df["sex_of_infant"].isin(selected_genders)]

if "All" not in selected_states:
    filtered_df = filtered_df[filtered_df["state_of_residence"].isin(selected_states)]

# STEP 9 — Edge Case: Empty Result
if filtered_df.empty:
    st.warning("No data available for the selected filters.")
    st.stop()

# STEP 6 — Aggregation
agg_df = (
    filtered_df
    .groupby(["state_of_residence", "sex_of_infant"], as_index=False)
    .agg({"births": "sum"})
    .sort_values("state_of_residence")
)

# STEP 7 — Plot
fig = px.bar(
    agg_df,
    x="state_of_residence",
    y="births",
    color="sex_of_infant",
    title="Total Births by State and Gender",
)

fig.update_layout(
    template="plotly_white",
    legend_title_text="Gender",
    xaxis_title="State of Residence",
    yaxis_title="Total Births",
    autosize=True
)

st.plotly_chart(fig, use_container_width=True)

# STEP 8 — Show Filtered Table
st.dataframe(filtered_df.reset_index(drop=True), use_container_width=True)
