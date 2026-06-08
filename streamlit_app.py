import os
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(
    page_title="BTA Data Analytics Dashboard",
    page_icon="🌿",
    layout="wide"
)

@st.cache_data
def load_data():
    questions = pd.read_csv("src/dim_questions_202605121902.csv")
    surveys = pd.read_csv("src/dim_surveys_202605121902.csv")
    users = pd.read_csv("src/dim_users_202605121902.csv")
    fct = pd.read_csv("src/fct_survey_responses_202605121902.csv")
    wp = pd.read_csv("src/wp_users_202605121903.csv")

    def read_optional_csv(file_names, columns=None):
        for file_name in file_names:
            file_path = os.path.join("src", file_name)
            if os.path.exists(file_path):
                return pd.read_csv(file_path)
        return pd.DataFrame(columns=columns if columns else [])

    g2_summary = read_optional_csv(
        ["g2_dashboard_summary_numbers.csv"],
        ["Metric", "Value"]
    )

    g1_summary = read_optional_csv(
        ["g1_cohort_retention_summary.csv", "g1_cohort_retention_summary(2).csv"],
        ["metric", "value"]
    )
    g1_feature = read_optional_csv(
        ["g1_cohort_retention_feature.csv", "g1_cohort_retention_feature(2).csv"],
        ["cohort_month", "bta_user_role", "months_since_signup", "cohort_responding_users", "active_users", "retention_rate", "retention_pct", "role_split"]
    )

    g3_summary = read_optional_csv(
        ["g3_points_economy_summary.csv", "g3_points_economy_summary(2).csv"],
        ["segment", "total_users", "avg_utilization_pct", "median_utilization_pct", "users_with_utilization", "segment_type"]
    )
    g3_quality = read_optional_csv(
        ["g3_points_data_quality_summary.csv", "g3_points_data_quality_summary(2).csv"],
        ["points_data_status", "users"]
    )
    g3_feature = read_optional_csv(
        ["g3_points_economy_feature.csv", "g3_points_economy_feature(2).csv"],
        ["user_key", "bta_user_role", "current_points_balance", "lifetime_points_earned", "points_spent_clean", "utilization_pct", "utilization_band", "points_data_status"]
    )

    g4_summary = read_optional_csv(
        ["g4_straight_lining_variance_summary.csv", "g4_straight_lining_variance_summary(3).csv"],
        ["metric", "value"]
    )
    g4_feature = read_optional_csv(
        ["g4_straight_lining_variance_feature.csv", "g4_straight_lining_variance_feature(3).csv"],
        ["user_key", "bta_user_role", "survey_id", "survey_key", "survey_title", "attempt_date", "scale_answer_count", "variance_scale_answer", "mean_scale_answer", "unique_answer_count", "straight_lining_flag"]
    )

    g5_summary = read_optional_csv(
        ["g5_summary.csv", "g5_summary(1).csv"],
        ["Metric", "Value"]
    )
    g5_reward = read_optional_csv(
        ["g5_reward_farming_feature.csv", "g5_reward_farming_feature(1).csv"],
        ["user_key", "date", "responses_per_day", "prev_date", "gap_days", "reward_farming_flag"]
    )
    g5_lazy = read_optional_csv(
        ["g5_lazy_text_feature.csv", "g5_lazy_text_feature(1).csv"],
        ["user_key", "survey_key", "answer", "text_length", "repeat_ratio", "lazy_text_flag"]
    )

    if "created_at" in fct.columns:
        fct["created_at"] = pd.to_datetime(fct["created_at"], errors="coerce", utc=True)

    if "user_registered" in wp.columns:
        wp["user_registered"] = pd.to_datetime(wp["user_registered"], errors="coerce", utc=True)

    if "date" in g5_reward.columns:
        g5_reward["date"] = pd.to_datetime(g5_reward["date"], errors="coerce")

    for col in ["reward_points"]:
        if col in fct.columns:
            fct[col] = pd.to_numeric(fct[col], errors="coerce")

    for col in ["lifetime_points_earned", "current_points_balance"]:
        if col in users.columns:
            users[col] = pd.to_numeric(users[col], errors="coerce")

    for df, cols in [
        (g2_summary, ["Value"]),
        (g1_summary, ["value"]),
        (g1_feature, ["months_since_signup", "cohort_responding_users", "active_users", "retention_rate", "retention_pct"]),
        (g3_summary, ["total_users", "valid_points_users", "median_lifetime_points", "median_current_balance", "median_points_spent_clean", "avg_utilization_pct", "median_utilization_pct", "users_with_utilization"]),
        (g3_quality, ["users"]),
        (g3_feature, ["current_points_balance", "lifetime_points_earned", "points_spent_clean", "utilization_pct", "preferred_rewards_count"]),
        (g4_summary, ["value"]),
        (g4_feature, ["scale_answer_count", "mean_scale_answer", "variance_scale_answer", "unique_answer_count"]),
        (g5_summary, ["Value"]),
        (g5_reward, ["responses_per_day", "gap_days"]),
        (g5_lazy, ["text_length", "repeat_ratio"]),
    ]:
        for col in cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")

    return (
        questions, surveys, users, fct, wp, g2_summary,
        g1_summary, g1_feature,
        g3_summary, g3_quality, g3_feature,
        g4_summary, g4_feature,
        g5_summary, g5_reward, g5_lazy
    )


(
    questions, surveys, users, fct, wp, g2_summary,
    g1_summary, g1_feature,
    g3_summary, g3_quality, g3_feature,
    g4_summary, g4_feature,
    g5_summary, g5_reward, g5_lazy
) = load_data()


def style_fig(fig, height=380):
    fig.update_layout(
        template="plotly_white",
        height=height,
        paper_bgcolor="#F1F2EF",
        plot_bgcolor="#F1F2EF",
        font=dict(color="#2E342A", size=13),
        margin=dict(l=25, r=35, t=25, b=35),
        xaxis=dict(
            tickfont=dict(color="#2E342A", size=12),
            title_font=dict(color="#2E342A", size=13),
            gridcolor="#CBD1C7",
            zerolinecolor="#CBD1C7",
            linecolor="#2E342A"
        ),
        yaxis=dict(
            tickfont=dict(color="#2E342A", size=12),
            title_font=dict(color="#2E342A", size=13),
            gridcolor="#CBD1C7",
            zerolinecolor="#CBD1C7",
            linecolor="#2E342A"
        ),
        legend=dict(font=dict(color="#2E342A", size=12))
    )
    return fig


st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800;900&display=swap');

* {
    font-family: 'Poppins', sans-serif !important;
}

[data-testid="stAppViewContainer"] {
    background-color: #FFFFFF;
}

[data-testid="stHeader"] {
    background: rgba(255,255,255,0);
}

[data-testid="stSidebar"] {
    background: #556B5D;
    border-right: none;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

.block-container {
    padding-top: 35px;
    max-width: 1250px;
}

.logo-title {
    font-size: 18px;
    font-weight: 900;
    color: #FFFFFF !important;
    line-height: 1.2;
}

.logo-subtitle {
    font-size: 11px;
    font-weight: 600;
    color: #D8E0D3 !important;
    margin-top: 3px;
}

.side-section {
    font-size: 10px;
    font-weight: 900;
    color: #D8E0D3 !important;
    letter-spacing: 1.5px;
    margin-top: 28px;
    margin-bottom: 12px;
}

.side-active {
    background: #6E8575;
    border-radius: 14px;
    padding: 12px 14px;
    font-weight: 900;
    color: white !important;
    margin-bottom: 8px;
}

.side-item {
    padding: 9px 4px;
    color: #FFFFFF !important;
    font-size: 13px;
    font-weight: 700;
}

.side-note, .side-stat {
    background: rgba(255,255,255,0.12);
    border-radius: 14px;
    padding: 13px;
    margin-bottom: 8px;
}

.side-stat-label {
    font-size: 11px;
    color: #EAF0E5 !important;
    font-weight: 700;
}

.side-stat-value {
    font-size: 16px;
    color: #FFFFFF !important;
    font-weight: 900;
}

div[role="radiogroup"] {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
}

div[role="radiogroup"] label {
    background: #D6DDD1 !important;
    border-radius: 999px !important;
    padding: 8px 22px !important;
    border: none !important;
}

div[role="radiogroup"] label:has(input:checked) {
    background: #556B5D !important;
}

div[role="radiogroup"] label p {
    color: #2E342A !important;
    font-weight: 800 !important;
    font-size: 13px !important;
}

div[role="radiogroup"] label:has(input:checked) p {
    color: white !important;
}

[data-testid="stRadio"] > label {
    display: none;
}

.main-title {
    font-size: 38px;
    font-weight: 900;
    color: #2E342A !important;
    margin-bottom: 6px;
}

.main-subtitle {
    font-size: 14px;
    color: #4E554B !important;
    margin-bottom: 28px;
}

.kpi-card {
    background: #F1F2EF;
    padding: 25px 30px;
    border-radius: 18px;
    min-height: 130px;
    box-shadow: 0px 4px 18px rgba(0,0,0,0.08);
}

.kpi-label {
    color: #4E554B !important;
    font-size: 14px;
}

.kpi-value {
    color: #2E342A !important;
    font-size: 32px;
    font-weight: 900;
    margin-top: 6px;
}

.kpi-note {
    color: #4E554B !important;
    font-size: 12px;
    margin-top: 8px;
}

.gray-box {
    background: #F1F2EF;
    padding: 24px;
    border-radius: 18px;
    box-shadow: 0px 4px 18px rgba(0,0,0,0.08);
    margin-top: 20px;
}

.info-card {
    background: #F1F2EF;
    padding: 28px;
    border-radius: 18px;
    min-height: 310px;
    margin-top: 24px;
    box-shadow: 0px 4px 18px rgba(0,0,0,0.08);
}

.info-card p {
    color: #2E342A !important;
    font-size: 15px;
    line-height: 1.7;
}

.chart-title {
    color: #2E342A !important;
    font-size: 24px;
    font-weight: 900;
    margin-top: 0;
    margin-bottom: 10px;
}

.green-text {
    color: #556B5D !important;
    font-size: 32px;
    font-weight: 900;
}

.small-dark {
    color: #2E342A !important;
    font-size: 13px;
    font-weight: 800;
}

.stSelectbox label {
    color: #2E342A !important;
    font-weight: 700 !important;
}

[data-testid="stSidebar"] .stSelectbox label {
    color: white !important;
}

[data-testid="metric-container"] {
    background: #F1F2EF;
    border-radius: 18px;
    padding: 18px;
    box-shadow: 0px 4px 18px rgba(0,0,0,0.08);
}

[data-testid="metric-container"] * {
    color: #2E342A !important;
}
</style>
""", unsafe_allow_html=True)

logo_path = "src/Logo.png"

if os.path.exists(logo_path):
    st.sidebar.image(logo_path, width=120)
else:
    st.sidebar.markdown("## 🌿")

st.sidebar.markdown("""
<div class="logo-title">BTA Analytics Dashboard</div>
<div class="logo-subtitle">Survey Intelligence Platform</div>

<div class="side-section">MAIN MENU</div>
<div class="side-active">🏠 Dashboard</div>

<div class="side-section">ANALYTICS</div>
<div class="side-item">📈 G1 · Cohort Retention</div>
<div class="side-item">⏱️ G2 · Survey Cadence</div>
<div class="side-item">👥 G3 · Utilization</div>
<div class="side-item">📊 G4 · Variance</div>
<div class="side-item">🎁 G5 · Points Economy</div>
""", unsafe_allow_html=True)

role_col = "bta_user_role" if "bta_user_role" in users.columns else None
roles = ["All"] + sorted(users[role_col].dropna().astype(str).unique().tolist()) if role_col else ["All"]

st.sidebar.markdown('<div class="side-section">FILTERS</div>', unsafe_allow_html=True)
selected_role = st.sidebar.selectbox("Role", roles)

period = st.sidebar.selectbox(
    "Date Period",
    ["All Time", "This Year", "This Month"]
)

filtered_users = users.copy()
filtered_fct = fct.copy()

if selected_role != "All" and role_col and "user_key" in users.columns and "user_key" in fct.columns:
    role_users = users.loc[users[role_col].astype(str) == selected_role, "user_key"]
    filtered_users = users[users["user_key"].isin(role_users)]
    filtered_fct = fct[fct["user_key"].isin(role_users)]

if "created_at" in filtered_fct.columns and not filtered_fct.empty:
    max_date = filtered_fct["created_at"].max()

    if period == "This Year":
        filtered_fct = filtered_fct[filtered_fct["created_at"].dt.year == max_date.year]

    elif period == "This Month":
        filtered_fct = filtered_fct[
            (filtered_fct["created_at"].dt.year == max_date.year) &
            (filtered_fct["created_at"].dt.month == max_date.month)
        ]

total_profiles = filtered_users["user_key"].nunique() if "user_key" in filtered_users.columns else len(filtered_users)
total_responders = filtered_fct["user_key"].nunique() if "user_key" in filtered_fct.columns else 0
total_responses = len(filtered_fct)

if "survey_key" in filtered_fct.columns:
    total_surveys = filtered_fct["survey_key"].nunique()
elif "survey_key" in surveys.columns:
    total_surveys = surveys["survey_key"].nunique()
else:
    total_surveys = len(surveys)

total_questions = questions["question_key"].nunique() if "question_key" in questions.columns else len(questions)
coverage_rate = (total_responders / total_profiles * 100) if total_profiles else 0

activity_start = filtered_fct["created_at"].min() if "created_at" in filtered_fct.columns and not filtered_fct.empty else pd.NaT
activity_end = filtered_fct["created_at"].max() if "created_at" in filtered_fct.columns and not filtered_fct.empty else pd.NaT

attempt_cols = [col for col in ["user_key", "survey_id", "survey_key"] if col in filtered_fct.columns]
attempts = filtered_fct.drop_duplicates(attempt_cols).copy() if len(attempt_cols) >= 2 else filtered_fct.copy()
total_attempts = len(attempts)

if role_col and "user_key" in filtered_users.columns:
    role_counts = filtered_users[role_col].fillna("Unknown").value_counts().reset_index()
    role_counts.columns = ["Role", "Users"]
else:
    role_counts = pd.DataFrame({"Role": ["No role column found"], "Users": [0]})

gap_df = pd.DataFrame()

if "created_at" in attempts.columns and "user_key" in attempts.columns:
    gap_df = attempts.copy()
    gap_df["created_at"] = pd.to_datetime(gap_df["created_at"], errors="coerce", utc=True)
    gap_df = gap_df.dropna(subset=["created_at"])
    gap_df = gap_df.sort_values(["user_key", "created_at"])
    gap_df["previous_attempt"] = gap_df.groupby("user_key")["created_at"].shift(1)
    gap_df["gap_days"] = (gap_df["created_at"] - gap_df["previous_attempt"]).dt.days
    gap_df = gap_df.dropna(subset=["gap_days"])

avg_gap = gap_df["gap_days"].mean() if not gap_df.empty else 0
median_gap = gap_df["gap_days"].median() if not gap_df.empty else 0
long_gaps = (gap_df["gap_days"] >= 60).sum() if not gap_df.empty else 0

def g2_value(metric_name, default=0):
    if g2_summary.empty:
        return default
    row = g2_summary[g2_summary["Metric"].astype(str).str.lower() == metric_name.lower()]
    if row.empty:
        return default
    return row["Value"].iloc[0]

g2_attempts = g2_value("Total survey attempts", total_attempts)
g2_users = g2_value("Responding users", total_responders)
g2_avg_attempts = g2_value("Average attempts per user", 0)
g2_median_attempts = g2_value("Median attempts per user", 0)
g2_avg_gap = g2_value("Average days between attempts", avg_gap)
g2_median_gap = g2_value("Median days between attempts", median_gap)
g2_same_next = g2_value("Same-sitting / next-day returns", 0)
g2_within_7 = g2_value("Returns within 7 days", 0)
g2_60_gap = g2_value("60+ day long inactivity gaps", long_gaps)

def summary_value(summary_df, metric_name, value_col="value", metric_col="metric", default=0):
    if summary_df.empty or value_col not in summary_df.columns or metric_col not in summary_df.columns:
        return default
    row = summary_df[summary_df[metric_col].astype(str).str.lower() == metric_name.lower()]
    if row.empty:
        return default
    return row[value_col].iloc[0]


def clean_label(text):
    return str(text).replace("_", " ").replace("-", " ").title()

st.sidebar.markdown(f"""
<div class="side-section">DATASET SNAPSHOT</div>

<div class="side-stat">
    <div class="side-stat-label">👥 Profiles</div>
    <div class="side-stat-value">{total_profiles:,.0f}</div>
</div>

<div class="side-stat">
    <div class="side-stat-label">📊 Responders</div>
    <div class="side-stat-value">{total_responders:,.0f}</div>
</div>

<div class="side-stat">
    <div class="side-stat-label">💬 Responses</div>
    <div class="side-stat-value">{total_responses:,.0f}</div>
</div>

<div class="side-stat">
    <div class="side-stat-label">📋 Surveys</div>
    <div class="side-stat-value">{total_surveys:,.0f}</div>
</div>

<div class="side-stat">
    <div class="side-stat-label">📝 Questions</div>
    <div class="side-stat-value">{total_questions:,.0f}</div>
</div>

<div class="side-section">COVERAGE</div>

<div class="side-note">
<b>{coverage_rate:.1f}% Coverage</b><br>
{total_responders:,.0f} of {total_profiles:,.0f} users responded.<br><br>
Activity Window:<br>
{activity_start.date() if pd.notna(activity_start) else 'N/A'} → {activity_end.date() if pd.notna(activity_end) else 'N/A'}
</div>
""", unsafe_allow_html=True)

page = st.radio(
    "Navigation",
    ["Dashboard", "G1", "G2", "G3", "G4", "G5"],
    horizontal=True,
    label_visibility="collapsed"
)

if page == "Dashboard":

    st.markdown('<div class="main-title">BTA Data Analytics Dashboard</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="main-subtitle">One shared dashboard for G1–G5 modules · Role: <b>{selected_role}</b> · Period: <b>{period}</b></div>',
        unsafe_allow_html=True
    )

    k1, k2, k3 = st.columns(3)

    with k1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Total Profiles</div>
            <div class="kpi-value">{total_profiles:,.0f}</div>
            <div class="kpi-note">Member profiles in dim_users</div>
        </div>
        """, unsafe_allow_html=True)

    with k2:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Survey Responders</div>
            <div class="kpi-value">{total_responders:,.0f}</div>
            <div class="kpi-note">Users with survey activity</div>
        </div>
        """, unsafe_allow_html=True)

    with k3:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Coverage Rate</div>
            <div class="kpi-value">{coverage_rate:.1f}%</div>
            <div class="kpi-note">Responders ÷ profiles</div>
        </div>
        """, unsafe_allow_html=True)

    left, right = st.columns([2.1, 1])

    with left:
        st.markdown('<div class="gray-box"><div class="chart-title">Member Role Distribution</div>', unsafe_allow_html=True)

        fig_donut = px.pie(
            role_counts,
            names="Role",
            values="Users",
            hole=0.55
        )
        fig_donut.update_traces(
            textinfo="percent+label",
            textfont=dict(color="#2E342A", size=13),
            marker=dict(colors=["#556B5D", "#6E8575", "#8A9B8A", "#B8CBAA", "#D6DDD1"])
        )
        fig_donut = style_fig(fig_donut, 330)
        st.plotly_chart(fig_donut, use_container_width=True, key="dashboard_role_donut")

        st.markdown('</div>', unsafe_allow_html=True)

    with right:
        st.markdown(f"""
        <div class="gray-box">
            <div class="small-dark">Survey Responses</div>
            <div class="green-text">{total_responses:,.0f}</div>
        """, unsafe_allow_html=True)

        if "created_at" in filtered_fct.columns and not filtered_fct.empty:
            monthly = filtered_fct.copy()
            monthly["month"] = monthly["created_at"].dt.strftime("%b")
            monthly_counts = monthly.groupby("month").size().reset_index(name="Responses")

            month_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                           "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
            monthly_counts["month"] = pd.Categorical(
                monthly_counts["month"],
                categories=month_order,
                ordered=True
            )
            monthly_counts = monthly_counts.sort_values("month")

            fig_line = px.line(monthly_counts, x="month", y="Responses", markers=True)
            fig_line.update_traces(line_color="#556B5D", marker_color="#556B5D")
            fig_line = style_fig(fig_line, 250)

            st.plotly_chart(fig_line, use_container_width=True, key="dashboard_monthly_line")

        st.markdown('</div>', unsafe_allow_html=True)

    s1, s2 = st.columns(2)

    with s1:
        st.markdown(f"""
        <div class="info-card">
            <div class="chart-title">Project Overview</div>
            <p><b>Selected Role:</b> {selected_role}</p>
            <p><b>Date Period:</b> {period}</p>
            <p><b>Activity Start:</b> {activity_start.date() if pd.notna(activity_start) else 'N/A'}</p>
            <p><b>Activity End:</b> {activity_end.date() if pd.notna(activity_end) else 'N/A'}</p>
            <p><b>Total Surveys:</b> {total_surveys:,.0f}</p>
            <p><b>Total Questions:</b> {total_questions:,.0f}</p>
            <p><b>Survey Attempts:</b> {total_attempts:,.0f}</p>
        </div>
        """, unsafe_allow_html=True)

    with s2:
        st.markdown(f"""
        <div class="info-card">
            <div class="chart-title">Key Findings</div>
            <p><b>Coverage:</b> {total_responders:,.0f} of {total_profiles:,.0f} users answered at least one survey.</p>
            <p><b>Average Gap:</b> {avg_gap:.1f} days</p>
            <p><b>Median Gap:</b> {median_gap:.1f} days</p>
            <p><b>60+ Day Gaps:</b> {long_gaps:,.0f}</p>
            <p><b>Dashboard Use:</b> Use G1–G5 tabs to view each analysis module.</p>
        </div>
        """, unsafe_allow_html=True)

elif page == "G1":
    st.markdown('<div class="main-title">G1 · Cohort Retention</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="main-subtitle">Cohort-based view of how many users return after signup month.</div>',
        unsafe_allow_html=True
    )

    if not g1_summary.empty or not g1_feature.empty:
        g1_total_profiles = summary_value(g1_summary, "profile_users_total", default=total_profiles)
        g1_responders = summary_value(g1_summary, "responding_users_total", default=total_responders)
        g1_cohorts = summary_value(g1_summary, "signup_cohort_months", default=0)
        g1_activity_months = summary_value(g1_summary, "activity_window_months", default=0)

        c1, c2, c3, c4 = st.columns(4)

        with c1:
            st.metric("Profile Users", f"{g1_total_profiles:,.0f}")
        with c2:
            st.metric("Responding Users", f"{g1_responders:,.0f}")
        with c3:
            st.metric("Signup Cohorts", f"{g1_cohorts:,.0f}")
        with c4:
            st.metric("Activity Months", f"{g1_activity_months:,.0f}")

        if not g1_feature.empty:
            heat_df = g1_feature.copy()
            if selected_role != "All" and "bta_user_role" in heat_df.columns:
                role_heat = heat_df[heat_df["bta_user_role"].astype(str) == selected_role]
                if not role_heat.empty:
                    heat_df = role_heat
                else:
                    heat_df = heat_df[heat_df["bta_user_role"].astype(str).isin(["All roles", "All"])]
            else:
                heat_df = heat_df[heat_df["bta_user_role"].astype(str).isin(["All roles", "All"])]

            if heat_df.empty:
                heat_df = g1_feature.copy()

            st.markdown('<div class="gray-box"><div class="chart-title">Cohort Retention Heatmap</div>', unsafe_allow_html=True)

            pivot_retention = heat_df.pivot_table(
                index="cohort_month",
                columns="months_since_signup",
                values="retention_pct",
                aggfunc="mean"
            ).sort_index()

            fig_heat = px.imshow(
                pivot_retention,
                text_auto=".1f",
                aspect="auto",
                color_continuous_scale=["#F1F2EF", "#B8CBAA", "#556B5D"]
            )
            fig_heat = style_fig(fig_heat, 430)
            fig_heat.update_xaxes(title_text="Months Since Signup")
            fig_heat.update_yaxes(title_text="Cohort Month")
            fig_heat.update_layout(coloraxis_colorbar=dict(title="Retention %"))
            st.plotly_chart(fig_heat, use_container_width=True, key="g1_retention_heatmap")

            st.markdown('</div>', unsafe_allow_html=True)

            left, right = st.columns(2)

            with left:
                st.markdown('<div class="gray-box"><div class="chart-title">Active Users by Signup Cohort</div>', unsafe_allow_html=True)
                cohort_active = heat_df.groupby("cohort_month", as_index=False)["active_users"].max()
                fig_cohort = px.bar(cohort_active, x="cohort_month", y="active_users", text="active_users")
                fig_cohort.update_traces(marker_color="#556B5D", textposition="outside", textfont=dict(color="#2E342A", size=12))
                fig_cohort = style_fig(fig_cohort, 350)
                fig_cohort.update_xaxes(title_text="Cohort Month")
                fig_cohort.update_yaxes(title_text="Active Users")
                st.plotly_chart(fig_cohort, use_container_width=True, key="g1_active_users_bar")
                st.markdown('</div>', unsafe_allow_html=True)

            with right:
                st.markdown('<div class="gray-box"><div class="chart-title">Retention by Role</div>', unsafe_allow_html=True)
                role_retention = g1_feature[
                    ~g1_feature["bta_user_role"].astype(str).isin(["All roles", "All"])
                ].groupby("bta_user_role", as_index=False)["retention_pct"].mean()
                role_retention = role_retention.sort_values("retention_pct", ascending=False)

                fig_role = px.bar(role_retention, x="bta_user_role", y="retention_pct", text="retention_pct")
                fig_role.update_traces(marker_color="#6E8575", texttemplate="%{text:.1f}%", textposition="outside", textfont=dict(color="#2E342A", size=12))
                fig_role = style_fig(fig_role, 350)
                fig_role.update_xaxes(title_text="Role")
                fig_role.update_yaxes(title_text="Average Retention %")
                st.plotly_chart(fig_role, use_container_width=True, key="g1_role_retention_bar")
                st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.warning("Upload G1 files to src: g1_cohort_retention_summary.csv and g1_cohort_retention_feature.csv.")

elif page == "G2":
    st.markdown('<div class="main-title">G2 · Survey Cadence</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="main-subtitle">Analysis of survey attempts, repeat participation, return gaps, and inactivity patterns.</div>',
        unsafe_allow_html=True
    )

    g1, g2, g3, g4 = st.columns(4)

    with g1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Total Survey Attempts</div>
            <div class="kpi-value">{g2_attempts:,.0f}</div>
            <div class="kpi-note">Completed survey participation events</div>
        </div>
        """, unsafe_allow_html=True)

    with g2:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Responding Users</div>
            <div class="kpi-value">{g2_users:,.0f}</div>
            <div class="kpi-note">Unique users who answered surveys</div>
        </div>
        """, unsafe_allow_html=True)

    with g3:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Avg Attempts/User</div>
            <div class="kpi-value">{g2_avg_attempts:.2f}</div>
            <div class="kpi-note">Average survey attempts per user</div>
        </div>
        """, unsafe_allow_html=True)

    with g4:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">60+ Day Gaps</div>
            <div class="kpi-value">{g2_60_gap:,.0f}</div>
            <div class="kpi-note">Long inactivity gap count</div>
        </div>
        """, unsafe_allow_html=True)

    left, right = st.columns(2)

    with left:
        st.markdown('<div class="gray-box"><div class="chart-title">G2 Summary Numbers</div>', unsafe_allow_html=True)

        if not g2_summary.empty:
            g2_summary_chart = g2_summary.copy()
            g2_summary_chart = g2_summary_chart.sort_values("Value", ascending=True)

            fig_summary = px.bar(
                g2_summary_chart,
                x="Value",
                y="Metric",
                orientation="h",
                text="Value"
            )
            fig_summary.update_traces(
                marker_color="#556B5D",
                texttemplate="%{text:,.1f}",
                textposition="outside",
                textfont=dict(color="#2E342A", size=12)
            )
            fig_summary = style_fig(fig_summary, 420)
            fig_summary.update_yaxes(tickfont=dict(color="#2E342A", size=12))
            fig_summary.update_xaxes(tickfont=dict(color="#2E342A", size=12))
            st.plotly_chart(fig_summary, use_container_width=True, key="g2_summary_bar")
        else:
            st.warning("Upload src/g2_dashboard_summary_numbers.csv to show G2 summary numbers.")

        st.markdown('</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<div class="gray-box"><div class="chart-title">Return Behavior</div>', unsafe_allow_html=True)

        return_df = pd.DataFrame({
            "Return Type": [
                "Same-sitting / next-day",
                "Within 7 days",
                "60+ day inactivity"
            ],
            "Count": [
                g2_same_next,
                g2_within_7,
                g2_60_gap
            ]
        })

        fig_returns = px.bar(
            return_df,
            x="Return Type",
            y="Count",
            text="Count"
        )
        fig_returns.update_traces(
            marker_color="#6E8575",
            texttemplate="%{text:,.0f}",
            textposition="outside",
            textfont=dict(color="#2E342A", size=12)
        )
        fig_returns = style_fig(fig_returns, 420)
        fig_returns.update_xaxes(tickangle=0, tickfont=dict(color="#2E342A", size=11))
        fig_returns.update_yaxes(tickfont=dict(color="#2E342A", size=12))
        st.plotly_chart(fig_returns, use_container_width=True, key="g2_return_behavior_bar")

        st.markdown('</div>', unsafe_allow_html=True)

    lower_left, lower_right = st.columns(2)

    with lower_left:
        st.markdown('<div class="gray-box"><div class="chart-title">Days Between Survey Attempts</div>', unsafe_allow_html=True)

        gap_summary = pd.DataFrame({
            "Gap Metric": ["Average Gap", "Median Gap"],
            "Days": [g2_avg_gap, g2_median_gap]
        })

        fig_gap_summary = px.bar(
            gap_summary,
            x="Gap Metric",
            y="Days",
            text="Days"
        )
        fig_gap_summary.update_traces(
            marker_color="#556B5D",
            texttemplate="%{text:.2f}",
            textposition="outside",
            textfont=dict(color="#2E342A", size=12)
        )
        fig_gap_summary = style_fig(fig_gap_summary, 330)
        st.plotly_chart(fig_gap_summary, use_container_width=True, key="g2_gap_summary_bar")

        st.markdown('</div>', unsafe_allow_html=True)

    with lower_right:
        st.markdown(f"""
        <div class="info-card">
            <div class="chart-title">G2 Key Insight</div>
            <p><b>Main pattern:</b> Many users complete several surveys close together, then become inactive for longer periods.</p>
            <p><b>Median gap:</b> {g2_median_gap:.0f} days, meaning many repeat attempts happen on the same day.</p>
            <p><b>Within 7 days:</b> {g2_within_7:,.0f} returns happened within one week.</p>
            <p><b>Long inactivity:</b> {g2_60_gap:,.0f} gaps lasted 60+ days.</p>
            <p><b>Recommendation:</b> BTA can use reminders, streaks, or reactivation campaigns after inactive periods.</p>
        </div>
        """, unsafe_allow_html=True)

    if not gap_df.empty:
        st.markdown('<div class="gray-box"><div class="chart-title">Distribution of Inter-Attempt Gaps</div>', unsafe_allow_html=True)

        fig_gap = px.histogram(gap_df, x="gap_days", nbins=40)
        fig_gap.update_traces(marker_color="#556B5D")
        fig_gap = style_fig(fig_gap, 390)
        fig_gap.update_xaxes(title_text="Days Between Survey Attempts")
        fig_gap.update_yaxes(title_text="Count")
        st.plotly_chart(fig_gap, use_container_width=True, key="g2_gap_histogram")

        st.markdown('</div>', unsafe_allow_html=True)

elif page == "G3":
    st.markdown('<div class="main-title">G3 · Utilization Analysis</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="main-subtitle">Points utilization by role, utilization bands, and points data quality.</div>',
        unsafe_allow_html=True
    )

    if not g3_summary.empty or not g3_feature.empty:
        if not g3_summary.empty:
            overall = g3_summary[g3_summary["segment_type"].astype(str) == "overall"] if "segment_type" in g3_summary.columns else pd.DataFrame()
            overall_row = overall.iloc[0] if not overall.empty else g3_summary.iloc[0]

            g3_total_users = overall_row.get("total_users", len(g3_feature))
            g3_valid_users = overall_row.get("valid_points_users", 0)
            g3_avg_util = overall_row.get("avg_utilization_pct", 0)
            g3_median_util = overall_row.get("median_utilization_pct", 0)

            m1, m2, m3, m4 = st.columns(4)
            with m1:
                st.metric("Total Users", f"{g3_total_users:,.0f}")
            with m2:
                st.metric("Valid Points Users", f"{g3_valid_users:,.0f}")
            with m3:
                st.metric("Avg Utilization", f"{g3_avg_util:.1f}%")
            with m4:
                st.metric("Median Utilization", f"{g3_median_util:.1f}%")

        left, right = st.columns(2)

        with left:
            st.markdown('<div class="gray-box"><div class="chart-title">Utilization by Role</div>', unsafe_allow_html=True)

            if not g3_summary.empty and "segment_type" in g3_summary.columns:
                role_util = g3_summary[g3_summary["segment_type"].astype(str) == "role"].copy()
                role_util = role_util.sort_values("avg_utilization_pct", ascending=False)
                fig_util_role = px.bar(
                    role_util,
                    x="segment",
                    y="avg_utilization_pct",
                    text="avg_utilization_pct"
                )
                fig_util_role.update_traces(
                    marker_color="#556B5D",
                    texttemplate="%{text:.1f}%",
                    textposition="outside",
                    textfont=dict(color="#2E342A", size=12)
                )
                fig_util_role = style_fig(fig_util_role, 380)
                fig_util_role.update_xaxes(title_text="Role")
                fig_util_role.update_yaxes(title_text="Average Utilization %")
                st.plotly_chart(fig_util_role, use_container_width=True, key="g3_role_utilization_bar")
            else:
                st.warning("G3 summary file not found.")

            st.markdown('</div>', unsafe_allow_html=True)

        with right:
            st.markdown('<div class="gray-box"><div class="chart-title">Utilization Bands</div>', unsafe_allow_html=True)

            if not g3_feature.empty and "utilization_band" in g3_feature.columns:
                band_counts = g3_feature["utilization_band"].fillna("Missing").value_counts().reset_index()
                band_counts.columns = ["Utilization Band", "Users"]
                fig_band = px.bar(band_counts, x="Utilization Band", y="Users", text="Users")
                fig_band.update_traces(marker_color="#6E8575", textposition="outside", textfont=dict(color="#2E342A", size=12))
                fig_band = style_fig(fig_band, 380)
                fig_band.update_xaxes(title_text="Utilization Band")
                fig_band.update_yaxes(title_text="Users")
                st.plotly_chart(fig_band, use_container_width=True, key="g3_utilization_band_bar")
            else:
                st.warning("G3 feature file not found.")

            st.markdown('</div>', unsafe_allow_html=True)

        lower_left, lower_right = st.columns(2)

        with lower_left:
            st.markdown('<div class="gray-box"><div class="chart-title">Points Data Quality</div>', unsafe_allow_html=True)

            if not g3_quality.empty:
                g3_quality_chart = g3_quality.copy()
                g3_quality_chart["points_data_status"] = g3_quality_chart["points_data_status"].apply(clean_label)
                fig_quality = px.pie(
                    g3_quality_chart,
                    names="points_data_status",
                    values="users",
                    hole=0.5
                )
                fig_quality.update_traces(textinfo="percent+label", textfont=dict(color="#2E342A", size=12))
                fig_quality = style_fig(fig_quality, 350)
                st.plotly_chart(fig_quality, use_container_width=True, key="g3_data_quality_pie")
            else:
                st.warning("G3 data quality file not found.")

            st.markdown('</div>', unsafe_allow_html=True)

        with lower_right:
            if not g3_feature.empty and "utilization_pct" in g3_feature.columns:
                st.markdown('<div class="gray-box"><div class="chart-title">Utilization Distribution</div>', unsafe_allow_html=True)
                util_dist = g3_feature.dropna(subset=["utilization_pct"]).copy()
                fig_dist = px.histogram(util_dist, x="utilization_pct", nbins=35)
                fig_dist.update_traces(marker_color="#556B5D")
                fig_dist = style_fig(fig_dist, 350)
                fig_dist.update_xaxes(title_text="Utilization %")
                fig_dist.update_yaxes(title_text="Users")
                st.plotly_chart(fig_dist, use_container_width=True, key="g3_utilization_distribution")
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.info("No utilization percentage column available.")
    else:
        st.warning("Upload G3 files to src: g3_points_economy_summary.csv, g3_points_data_quality_summary.csv, and g3_points_economy_feature.csv.")

elif page == "G4":
    st.markdown('<div class="main-title">G4 · Variance Analysis</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="main-subtitle">Straight-lining detection using variance across linear-scale answers.</div>',
        unsafe_allow_html=True
    )

    if not g4_summary.empty or not g4_feature.empty:
        total_blocks = summary_value(g4_summary, "attempt_blocks_total_user_survey_timestamp", default=len(g4_feature))
        scored_blocks = summary_value(g4_summary, "scored_blocks_n_ge_3", default=g4_feature["is_scored_block"].sum() if "is_scored_block" in g4_feature.columns else 0)
        straight_flags = summary_value(g4_summary, "straight_lining_flags", default=g4_feature["straight_lining_flag"].sum() if "straight_lining_flag" in g4_feature.columns else 0)
        numeric_responses = summary_value(g4_summary, "linear_scale_responses_numeric", default=0)

        v1, v2, v3, v4 = st.columns(4)
        with v1:
            st.metric("Attempt Blocks", f"{total_blocks:,.0f}")
        with v2:
            st.metric("Scored Blocks", f"{scored_blocks:,.0f}")
        with v3:
            st.metric("Straight-Line Flags", f"{straight_flags:,.0f}")
        with v4:
            st.metric("Numeric Responses", f"{numeric_responses:,.0f}")

        left, right = st.columns(2)

        with left:
            st.markdown('<div class="gray-box"><div class="chart-title">Variance Distribution</div>', unsafe_allow_html=True)

            if not g4_feature.empty and "variance_scale_answer" in g4_feature.columns:
                variance_df = g4_feature.dropna(subset=["variance_scale_answer"]).copy()
                fig_var = px.histogram(variance_df, x="variance_scale_answer", nbins=40)
                fig_var.update_traces(marker_color="#556B5D")
                fig_var = style_fig(fig_var, 380)
                fig_var.update_xaxes(title_text="Answer Variance")
                fig_var.update_yaxes(title_text="Attempt Blocks")
                st.plotly_chart(fig_var, use_container_width=True, key="g4_variance_histogram")
            else:
                st.warning("G4 variance feature file not found.")

            st.markdown('</div>', unsafe_allow_html=True)

        with right:
            st.markdown('<div class="gray-box"><div class="chart-title">Straight-Line Flags by Role</div>', unsafe_allow_html=True)

            if not g4_feature.empty and "straight_lining_flag" in g4_feature.columns and "bta_user_role" in g4_feature.columns:
                flag_role = g4_feature.copy()
                flag_role["straight_lining_flag"] = flag_role["straight_lining_flag"].astype(bool)
                flag_role = flag_role.groupby("bta_user_role", as_index=False)["straight_lining_flag"].sum()
                flag_role = flag_role.rename(columns={"straight_lining_flag": "Flagged Blocks"})
                flag_role = flag_role.sort_values("Flagged Blocks", ascending=False)

                fig_flag_role = px.bar(flag_role, x="bta_user_role", y="Flagged Blocks", text="Flagged Blocks")
                fig_flag_role.update_traces(marker_color="#6E8575", textposition="outside", textfont=dict(color="#2E342A", size=12))
                fig_flag_role = style_fig(fig_flag_role, 380)
                fig_flag_role.update_xaxes(title_text="Role")
                fig_flag_role.update_yaxes(title_text="Flagged Blocks")
                st.plotly_chart(fig_flag_role, use_container_width=True, key="g4_flags_by_role_bar")
            else:
                st.warning("G4 straight-lining columns not found.")

            st.markdown('</div>', unsafe_allow_html=True)

        if not g4_feature.empty and "mean_scale_answer" in g4_feature.columns and "variance_scale_answer" in g4_feature.columns:
            st.markdown('<div class="gray-box"><div class="chart-title">Mean Answer vs Variance</div>', unsafe_allow_html=True)

            scatter_df = g4_feature.dropna(subset=["mean_scale_answer", "variance_scale_answer"]).copy()
            fig_scatter = px.scatter(
                scatter_df,
                x="mean_scale_answer",
                y="variance_scale_answer",
                color="straight_lining_flag" if "straight_lining_flag" in scatter_df.columns else None,
                hover_data=["bta_user_role", "survey_title"] if "survey_title" in scatter_df.columns else None
            )
            fig_scatter = style_fig(fig_scatter, 430)
            fig_scatter.update_xaxes(title_text="Mean Scale Answer")
            fig_scatter.update_yaxes(title_text="Answer Variance")
            st.plotly_chart(fig_scatter, use_container_width=True, key="g4_mean_variance_scatter")

            st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.warning("Upload G4 files to src: g4_straight_lining_variance_summary.csv and g4_straight_lining_variance_feature.csv.")

elif page == "G5":
    st.markdown('<div class="main-title">G5 · Points Economy</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="main-subtitle">Reward-farming checks and lazy-text response quality indicators.</div>',
        unsafe_allow_html=True
    )

    if not g5_summary.empty or not g5_reward.empty or not g5_lazy.empty:
        free_text = summary_value(g5_summary, "Free text responses", value_col="Value", metric_col="Metric", default=len(g5_lazy))
        lazy_flags = summary_value(g5_summary, "Lazy text flags", value_col="Value", metric_col="Metric", default=g5_lazy["lazy_text_flag"].sum() if "lazy_text_flag" in g5_lazy.columns and not g5_lazy.empty else 0)
        farming_flags = summary_value(g5_summary, "Reward farming flags", value_col="Value", metric_col="Metric", default=g5_reward["reward_farming_flag"].sum() if "reward_farming_flag" in g5_reward.columns and not g5_reward.empty else 0)
        reward_rows = len(g5_reward)

        p1, p2, p3, p4 = st.columns(4)
        with p1:
            st.metric("Free Text Responses", f"{free_text:,.0f}")
        with p2:
            st.metric("Lazy Text Flags", f"{lazy_flags:,.0f}")
        with p3:
            st.metric("Reward Farming Flags", f"{farming_flags:,.0f}")
        with p4:
            st.metric("Reward Activity Rows", f"{reward_rows:,.0f}")

        left, right = st.columns(2)

        with left:
            st.markdown('<div class="gray-box"><div class="chart-title">Reward Farming by Date</div>', unsafe_allow_html=True)

            if not g5_reward.empty and "date" in g5_reward.columns and "reward_farming_flag" in g5_reward.columns:
                reward_time = g5_reward.dropna(subset=["date"]).copy()
                reward_time["reward_farming_flag"] = reward_time["reward_farming_flag"].astype(bool)
                reward_time = reward_time.groupby("date", as_index=False)["reward_farming_flag"].sum()
                reward_time = reward_time.rename(columns={"reward_farming_flag": "Flagged Activity"})
                fig_reward_time = px.bar(reward_time, x="date", y="Flagged Activity")
                fig_reward_time.update_traces(marker_color="#556B5D")
                fig_reward_time = style_fig(fig_reward_time, 380)
                fig_reward_time.update_xaxes(title_text="Date")
                fig_reward_time.update_yaxes(title_text="Flagged Activity")
                st.plotly_chart(fig_reward_time, use_container_width=True, key="g5_reward_farming_time_bar")
            else:
                st.warning("G5 reward-farming file not found.")

            st.markdown('</div>', unsafe_allow_html=True)

        with right:
            st.markdown('<div class="gray-box"><div class="chart-title">Responses per Day</div>', unsafe_allow_html=True)

            if not g5_reward.empty and "responses_per_day" in g5_reward.columns:
                fig_responses_day = px.histogram(g5_reward, x="responses_per_day", nbins=20)
                fig_responses_day.update_traces(marker_color="#6E8575")
                fig_responses_day = style_fig(fig_responses_day, 380)
                fig_responses_day.update_xaxes(title_text="Responses per User per Day")
                fig_responses_day.update_yaxes(title_text="Rows")
                st.plotly_chart(fig_responses_day, use_container_width=True, key="g5_responses_per_day_histogram")
            else:
                st.warning("G5 reward response count column not found.")

            st.markdown('</div>', unsafe_allow_html=True)

        lower_left, lower_right = st.columns(2)

        with lower_left:
            st.markdown('<div class="gray-box"><div class="chart-title">Reward Farming Status</div>', unsafe_allow_html=True)

            if not g5_reward.empty and "reward_farming_flag" in g5_reward.columns:
                farming_status = g5_reward["reward_farming_flag"].astype(bool).map({True: "Flagged", False: "Not Flagged"}).value_counts().reset_index()
                farming_status.columns = ["Status", "Rows"]
                fig_status = px.pie(farming_status, names="Status", values="Rows", hole=0.5)
                fig_status.update_traces(textinfo="percent+label", textfont=dict(color="#2E342A", size=12))
                fig_status = style_fig(fig_status, 350)
                st.plotly_chart(fig_status, use_container_width=True, key="g5_reward_status_pie")
            else:
                st.warning("Reward Farming status not available.")

            st.markdown('</div>', unsafe_allow_html=True)

        with lower_right:
            st.markdown(f"""
            <div class="info-card">
                <div class="chart-title">G5 Key Insight</div>
                <p><b>Lazy text:</b> {lazy_flags:,.0f} lazy-text flags were found from {free_text:,.0f} free-text responses.</p>
                <p><b>Reward farming:</b> {farming_flags:,.0f} reward-farming activity rows were flagged.</p>
                <p><b>Interpretation:</b> The main quality issue appears to be reward-farming behavior, not lazy open-text responses.</p>
                <p><b>Recommendation:</b> Review users with repeated close-together activity and consider limits or manual checks for unusual response bursts.</p>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.warning("Upload G5 files to src: g5_summary.csv, g5_reward_farming_feature.csv, and g5_lazy_text_feature.csv.")
