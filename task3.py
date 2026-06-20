import streamlit as st
import pandas as pd
import plotly.express as px

# --------------------------
# PAGE CONFIG
# --------------------------
st.set_page_config(
    page_title="Bank Marketing Dashboard",
    layout="wide"
)

# --------------------------
# LOAD DATA
# --------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("bank-full.csv", sep=";")
    return df

df = load_data()

# Convert target
df["converted"] = df["y"].map({"yes": 1, "no": 0})

# --------------------------
# SIDEBAR FILTERS
# --------------------------
st.sidebar.header("Filters")

jobs = st.sidebar.multiselect(
    "Job",
    options=sorted(df["job"].unique()),
    default=sorted(df["job"].unique())
)

contact = st.sidebar.multiselect(
    "Contact Type",
    options=df["contact"].unique(),
    default=df["contact"].unique()
)

months = st.sidebar.multiselect(
    "Month",
    options=df["month"].unique(),
    default=df["month"].unique()
)

filtered_df = df[
    (df["job"].isin(jobs)) &
    (df["contact"].isin(contact)) &
    (df["month"].isin(months))
]

# --------------------------
# TITLE
# --------------------------
st.title("Bank Marketing Funnel & Conversion Dashboard")

st.markdown("""
Analyze campaign performance, customer conversion behavior,
and marketing funnel effectiveness.
""")

# --------------------------
# KPI SECTION
# --------------------------
total_customers = len(filtered_df)
total_converted = filtered_df["converted"].sum()
conversion_rate = (total_converted / total_customers) * 100
avg_duration = filtered_df["duration"].mean()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Customers", f"{total_customers:,}")
col2.metric("Conversions", f"{total_converted:,}")
col3.metric("Conversion Rate", f"{conversion_rate:.2f}%")
col4.metric("Avg Call Duration", f"{avg_duration:.0f} sec")

st.divider()

# --------------------------
# MARKETING FUNNEL
# --------------------------
st.subheader("Marketing Funnel")

stage1 = len(filtered_df)

stage2 = len(filtered_df[filtered_df["duration"] > 60])

stage3 = len(filtered_df[filtered_df["campaign"] > 1])

stage4 = total_converted

funnel_df = pd.DataFrame({
    "Stage": [
        "All Customers",
        "Call > 60 sec",
        "Multiple Contacts",
        "Converted"
    ],
    "Count": [
        stage1,
        stage2,
        stage3,
        stage4
    ]
})

fig_funnel = px.funnel(
    funnel_df,
    x="Count",
    y="Stage"
)

st.plotly_chart(fig_funnel, use_container_width=True)

# --------------------------
# CONVERSION BY JOB
# --------------------------
st.subheader("Conversion Rate by Job")

job_conv = (
    filtered_df.groupby("job")["converted"]
    .mean()
    .reset_index()
)

job_conv["converted"] *= 100

fig_job = px.bar(
    job_conv,
    x="job",
    y="converted",
    color="converted",
    title="Conversion Rate (%) by Job"
)

st.plotly_chart(fig_job, use_container_width=True)

# --------------------------
# AGE ANALYSIS
# --------------------------
st.subheader("Age Group Analysis")

filtered_df["age_group"] = pd.cut(
    filtered_df["age"],
    bins=[18,25,35,45,55,65,100],
    labels=["18-25","26-35","36-45","46-55","56-65","65+"]
)

age_conv = (
    filtered_df.groupby("age_group")["converted"]
    .mean()
    .reset_index()
)

age_conv["converted"] *= 100

fig_age = px.line(
    age_conv,
    x="age_group",
    y="converted",
    markers=True,
    title="Conversion Rate by Age Group"
)

st.plotly_chart(fig_age, use_container_width=True)

# --------------------------
# MONTHLY PERFORMANCE
# --------------------------
st.subheader("Monthly Conversion")

month_conv = (
    filtered_df.groupby("month")["converted"]
    .mean()
    .reset_index()
)

month_conv["converted"] *= 100

fig_month = px.bar(
    month_conv,
    x="month",
    y="converted",
    color="converted",
    title="Monthly Conversion Rate"
)

st.plotly_chart(fig_month, use_container_width=True)

# --------------------------
# CONTACT TYPE ANALYSIS
# --------------------------
st.subheader("Contact Method Effectiveness")

contact_conv = (
    filtered_df.groupby("contact")["converted"]
    .mean()
    .reset_index()
)

contact_conv["converted"] *= 100

fig_contact = px.pie(
    contact_conv,
    names="contact",
    values="converted",
    title="Conversion by Contact Method"
)

st.plotly_chart(fig_contact, use_container_width=True)

# --------------------------
# PREVIOUS CAMPAIGN OUTCOME
# --------------------------
st.subheader("Previous Campaign Outcome")

poutcome_conv = (
    filtered_df.groupby("poutcome")["converted"]
    .mean()
    .reset_index()
)

poutcome_conv["converted"] *= 100

fig_poutcome = px.bar(
    poutcome_conv,
    x="poutcome",
    y="converted",
    color="converted",
    title="Conversion by Previous Campaign Outcome"
)

st.plotly_chart(fig_poutcome, use_container_width=True)

# --------------------------
# TOP INSIGHTS
# --------------------------
st.subheader("Key Insights")

best_job = job_conv.sort_values(
    "converted",
    ascending=False
).iloc[0]

best_contact = contact_conv.sort_values(
    "converted",
    ascending=False
).iloc[0]

st.success(
    f"""
    • Highest converting job segment: {best_job['job']}
    ({best_job['converted']:.2f}%)

    • Best contact method: {best_contact['contact']}
    ({best_contact['converted']:.2f}%)

    • Overall conversion rate:
    {conversion_rate:.2f}%
    """
)