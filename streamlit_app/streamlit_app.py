import streamlit as st
from snowflake.snowpark.context import get_active_session
import plotly.express as px
import pandas as pd

# 1. PAGE CONFIG & THEME
st.set_page_config(page_title="Pacific Retail Analytics", layout="wide")

# Minimalist CSS to remove padding and style metrics
st.markdown("""
    <style>
    .block-container {padding-top: 1.5rem; padding-bottom: 0rem;}
    [data-testid="stMetricValue"] {font-size: 1.8vw; font-weight: 700; color: #1E88E5;}
    [data-testid="stMetricLabel"] {font-size: 1vw;}
    </style>
    """, unsafe_allow_html=True)

# 2. DATA LOADING
@st.cache_data(show_spinner=False)
def load_optimized_data():
    session = get_active_session()
    df_s = session.table("PACIFICRETAIL_DB.AZURE_FINAL_DATA.VW_DAILY_SALES_ANALYSIS").to_pandas()
    df_a = session.table("PACIFICRETAIL_DB.AZURE_FINAL_DATA.VW_CUSTOMER_PRODUCT_AFFINITY").to_pandas()
    
    # Fast column normalization
    df_s.columns = df_s.columns.str.upper()
    df_a.columns = df_a.columns.str.upper()
    df_s['TRANSACTION_DATE'] = pd.to_datetime(df_s['TRANSACTION_DATE'])
    return df_s, df_a

df_sales, df_affinity = load_optimized_data()

# 3. SIDEBAR
with st.sidebar:
    st.title("Settings")
    cats = sorted(df_sales["PRODUCT_CATEGORY"].unique())
    selected_cat = st.multiselect("Category Filter", cats, default=cats[:3])
    
    min_d, max_d = df_sales['TRANSACTION_DATE'].min().date(), df_sales['TRANSACTION_DATE'].max().date()
    dr = st.date_input("Date Range", value=(min_d, max_d))

# 4. DATA FILTERING ENGINE
if len(dr) == 2:
    start_date, end_date = pd.to_datetime(dr[0]), pd.to_datetime(dr[1])
    # Single-pass boolean masking (Optimization)
    mask = (df_sales['TRANSACTION_DATE'] >= start_date) & \
           (df_sales['TRANSACTION_DATE'] <= end_date) & \
           (df_sales['PRODUCT_CATEGORY'].isin(selected_cat))
    f_df = df_sales.loc[mask]
else:
    f_df = pd.DataFrame()

# 5. DASHBOARD UI
st.title("Pacific Retail Strategic Dashboard")

if not f_df.empty:
    # --- KPI SECTION ---
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Revenue", f"${f_df['TOTAL_SALES'].sum():,.0f}")
    k2.metric("Orders", f"{f_df['NUM_TRANSACTIONS'].sum():,}")
    k3.metric("Customers", f"{f_df['CUSTOMER_ID'].nunique():,}")
    k4.metric("Avg Ticket", f"${f_df['AVG_TRANSACTION_VALUE'].mean():,.2f}")
    
    st.divider()

    # --- ROW 1: TREND & PIE ---
    c1, c2 = st.columns([2, 1])
    
    with c1:
        st.subheader("Monthly Revenue Growth")
        t_data = f_df.groupby(f_df['TRANSACTION_DATE'].dt.to_period('M')).TOTAL_SALES.sum().reset_index()
        t_data['TRANSACTION_DATE'] = t_data['TRANSACTION_DATE'].astype(str)
        
        fig_t = px.area(t_data, x='TRANSACTION_DATE', y='TOTAL_SALES', template="plotly_white")
        fig_t.update_layout(margin=dict(t=10, b=0, l=0, r=0), xaxis_title=None, yaxis_title=None)
        st.plotly_chart(fig_t, use_container_width=True)

    with c2:
        st.subheader("Customer Segment Split")
        p_data = f_df.groupby("CUSTOMER_TYPE").TOTAL_SALES.sum().reset_index()
        fig_p = px.pie(p_data, values='TOTAL_SALES', names='CUSTOMER_TYPE', hole=.45, 
                       color_discrete_sequence=px.colors.qualitative.Pastel)
        fig_p.update_layout(margin=dict(t=0, b=0, l=0, r=0), showlegend=True)
        st.plotly_chart(fig_p, use_container_width=True)

    # --- ROW 2: PRODUCTS & BEHAVIOR ---
    c3, c4 = st.columns(2)
    
    with c3:
        st.subheader("Top 10 High-Volume Products")
        top_p = f_df.groupby("PRODUCT_NAME").TOTAL_SALES.sum().nlargest(10).reset_index()
        fig_b = px.bar(top_p, x='TOTAL_SALES', y='PRODUCT_NAME', orientation='h', 
                       color='TOTAL_SALES', color_continuous_scale='Blues')
        fig_b.update_layout(margin=dict(t=0, b=0, l=0, r=0), xaxis_title=None, yaxis_title=None, showlegend=False)
        st.plotly_chart(fig_b, use_container_width=True)

    with c4:
        st.subheader("Customer Spend vs. Frequency")
        # Sampling for performance + SVG rendering to avoid WebGL error
        s_sample = df_affinity.dropna(subset=['PURCHASE_COUNT', 'TOTAL_SPENT']).sample(min(len(df_affinity), 1500))
        fig_s = px.scatter(s_sample, x="PURCHASE_COUNT", y="TOTAL_SPENT", 
                           size="TOTAL_SPENT", color="TOTAL_SPENT", 
                           color_continuous_scale='Viridis', render_mode='svg')
        fig_s.update_layout(margin=dict(t=0, b=0, l=0, r=0), xaxis_title="Frequency", yaxis_title="Spend ($)")
        st.plotly_chart(fig_s, use_container_width=True)

    # --- ROW 3: HEATMAP ---
    st.subheader("Category Performance by Segment")
    h_df = f_df.pivot_table(index="PRODUCT_CATEGORY", columns="CUSTOMER_TYPE", values="TOTAL_SALES", aggfunc="sum").fillna(0)
    fig_h = px.imshow(h_df, text_auto=".2s", color_continuous_scale='YlGnBu', aspect="auto")
    fig_h.update_layout(margin=dict(t=10, b=0, l=0, r=0))
    st.plotly_chart(fig_h, use_container_width=True)

else:
    st.info("Please select a valid date range and category to begin.")