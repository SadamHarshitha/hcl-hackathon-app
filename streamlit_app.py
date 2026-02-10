import streamlit as st
from snowflake.snowpark.context import get_active_session
from snowflake.snowpark import Session
import pandas as pd

# Basic Page Setup
st.set_page_config(layout="wide", page_title="HCL Hackathon Analytics", page_icon="🚀")

# --- SESSION INITIALIZATION ---
# This function allows the app to work BOTH inside Snowflake and on Streamlit Cloud
def create_session():
    try:
        # Check if running inside Snowflake (SiS)
        return get_active_session()
    except Exception:
        # If not, use secrets for external connection (Streamlit Cloud)
        return Session.builder.configs(st.secrets["snowflake"]).create()

session = create_session()

# --- SIDEBAR NAVIGATION ---
st.sidebar.title("🧭 Navigation")
st.sidebar.markdown("Select a report to view details")

report_choice = st.sidebar.radio(
    "Choose Report:",
    [
        "Executive Summary",
        "Regional & Customer Insights",
        "Product & Basket Analysis",
        "Growth & Loyalty",
        "Revenue Leakage & Retention",
        "Pipeline Operational Health"
    ]
)

st.sidebar.markdown("---")
st.sidebar.info(f"Connected to: `{session.get_current_database()}`")

# --- MAIN APP LOGIC ---

if report_choice == "Executive Summary":
    st.title("📊 Executive Key Performance Indicators")
    summary_df = session.table("HCL_HACKATHON_DB.GOLD_LAYER.VIEW_EXECUTIVE_SUMMARY").to_pandas()
    
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    with kpi1:
        st.metric("Total Net Revenue", f"${summary_df['TOTAL_NET_REVENUE'].sum():,.2f}")
    with kpi2:
        st.metric("Total Orders", f"{summary_df['TOTAL_ORDERS'].sum():,}")
    with kpi3:
        st.metric("Avg Order Value", f"${summary_df['AOV'].mean():,.2f}")
    with kpi4:
        st.metric("Gross Revenue", f"${summary_df['TOTAL_GROSS_REVENUE'].sum():,.2f}")
    
    st.markdown("### Monthly Revenue Distribution")
    st.bar_chart(summary_df, x="ORDER_MONTH", y="TOTAL_NET_REVENUE")

elif report_choice == "Regional & Customer Insights":
    st.title("🌍 Regional & Customer Insights")
    regional_df = session.table("HCL_HACKATHON_DB.GOLD_LAYER.VIEW_REGIONAL_CUSTOMER_INSIGHTS").to_pandas()
    
    col1, col2 = st.columns(2)
    with col1:
        st.write("**Revenue by Region**")
        st.bar_chart(regional_df, x="REGION", y="TOTAL_REVENUE", color="SEGMENT")
    with col2:
        st.write("**Customer Density by Geography**")
        st.dataframe(regional_df, use_container_width=True)

elif report_choice == "Product & Basket Analysis":
    st.title("🛒 Product & Basket Analysis")
    basket_df = session.table("HCL_HACKATHON_DB.GOLD_LAYER.VIEW_BASKET_ANALYSIS").to_pandas()
    
    st.write("**Category-wise Revenue Contribution**")
    st.vega_lite_chart(basket_df, {
        'mark': {'type': 'bar', 'tooltip': True},
        'encoding': {
            'x': {'field': 'CATEGORY', 'type': 'nominal'},
            'y': {'field': 'REVENUE_CONTRIBUTION', 'type': 'quantitative'},
            'color': {'field': 'BRAND', 'type': 'nominal'}
        }
    }, use_container_width=True)
    
    st.write("**Product Performance Table**")
    st.dataframe(basket_df, hide_index=True, use_container_width=True)

elif report_choice == "Growth & Loyalty":
    st.title("📈 Growth & Loyalty Trends")
    
    st.subheader("Year-over-Year (YoY) Performance")
    yoy_df = session.table("HCL_HACKATHON_DB.GOLD_LAYER.VIEW_YOY_GROWTH").to_pandas()
    st.line_chart(yoy_df, x="ORDER_YEAR", y="GROWTH_PERC")
    
    st.subheader("Customer Acquisition vs Retention")
    loyalty_df = session.table("HCL_HACKATHON_DB.GOLD_LAYER.VIEW_CUSTOMER_LOYALTY").to_pandas()
    st.bar_chart(loyalty_df, x="ORDER_YEAR", y="REVENUE", color="CUSTOMER_TYPE")

elif report_choice == "Revenue Leakage & Retention":
    st.title("🔍 Advanced Analytics")
    
    st.subheader("Revenue Leakage (Tax & Discounts)")
    leakage_df = session.table("HCL_HACKATHON_DB.GOLD_LAYER.VIEW_REVENUE_LEAKAGE").to_pandas()
    st.area_chart(leakage_df, x="ORDER_YEAR", y=["POTENTIAL_REVENUE", "FINAL_REVENUE"])
    
    st.subheader("Customer Retention Cohorts")
    cohort_df = session.table("HCL_HACKATHON_DB.GOLD_LAYER.VIEW_RETENTION_COHORT").to_pandas()
    st.dataframe(cohort_df, use_container_width=True)

elif report_choice == "Pipeline Operational Health":
    st.title("🛠️ Technical Pipeline Monitoring")
    health_df = session.table("HCL_HACKATHON_DB.GOLD_LAYER.VIEW_OPERATIONAL_HEALTH").to_pandas()
    
    avg_lat = health_df['AVG_LATENCY_SEC'].mean()
    st.metric("Avg System Latency", f"{avg_lat:.2f} Seconds")
    
    st.write("**Detailed Execution Logs**")
    
    def highlight_errors(val):
        color = 'red' if val == 'ERROR' else 'green'
        return f'background-color: {color}; color: white'
    
    st.table(health_df.style.applymap(highlight_errors, subset=['STATUS']))