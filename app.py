# app.py
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import os

st.set_page_config(page_title="Zomato Delivery Dashboard",
                   layout="wide",
                   page_icon="📊")
# =========================
# 🎨 COLOR SYSTEM
# =========================
PRIMARY = "#FFD700"   # kuning
SECONDARY = "#FF4B4B" # merah
ACCENT = "#00C2FF"    # biru

# =========================
# ✨ GLOBAL STYLE (GLASS UI)
# =========================
st.markdown("""
<style>
body {
    background-color: #0E1117;
}
[data-testid="stPlotlyChart"] {
    background: rgba(255,255,255,0.02);
    border-radius: 12px;
    padding: 10px;
}
</style>
""", unsafe_allow_html=True)

# =========================
# 🎯 APPLY THEME (TRANSPARAN)
# =========================
def apply_theme(fig):
    fig.update_layout(
        template="plotly_dark",
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="white"),
        margin=dict(l=10, r=10, t=40, b=10)
    )

    fig.update_xaxes(showgrid=True, gridcolor="rgba(255,255,255,0.08)")
    fig.update_yaxes(showgrid=True, gridcolor="rgba(255,255,255,0.08)")

    return fig

# =========================
# 📂 LOAD DATA
# =========================
@st.cache_data
def load_data(path):
    try:
        return pd.read_excel(path, engine="openpyxl")
    except:
        for enc in ["utf-8", "latin-1", "cp1252"]:
            try:
                return pd.read_csv(path, encoding=enc)
            except:
                continue
    return pd.DataFrame()

BASE_DIR = os.path.dirname(__file__)
path = os.path.join(BASE_DIR, "data", "cleaned_dataset_zomato.xlsx")

df = load_data(path)

if df.empty:
    st.error("Data gagal dimuat")
    st.stop()

# =========================
# 🔧 PREPROCESS
# =========================
df["Order_Date"] = pd.to_datetime(df["Order_Date"], errors="coerce", dayfirst=True)
df["order_hour"] = pd.to_datetime(df["Time_Orderd"], errors="coerce").dt.hour
df["Rating_Group"] = df["Delivery_person_Ratings"].round()

# =========================
# 🧠 HEADER
# =========================
st.title("🚀 Analysis of Key Factors in Zomato Delivery Performance Dashboard")

# =========================
# 📊 KPI
# =========================
k1, k2, k3= st.columns(3)

k1.metric("📦Orders", f"{len(df):,}")
k2.metric("⏱ Avg Time Taken (min)", round(df["Time_taken (min)"].mean(),2))
k3.metric("⭐ Avg Rating", round(df["Delivery_person_Ratings"].mean(),2))

# =========================
# 🔎 FILTER
# =========================
with st.expander("🔎 Filters", expanded=True):
    f1, f2, f3 = st.columns(3)

    with f1:
        city = st.multiselect("City", df["City"].unique(), default=df["City"].unique())

    with f2:
        rating = st.slider("Rating", 1.0, 5.0, (3.0, 5.0))

    with f3:
        date = st.date_input("Date", [df["Order_Date"].min(), df["Order_Date"].max()])

df = df[
    (df["City"].isin(city)) &
    (df["Delivery_person_Ratings"].between(rating[0], rating[1])) &
    (df["Order_Date"].between(pd.to_datetime(date[0]), pd.to_datetime(date[1])))
]

# =========================
# 📑 TABS
# =========================
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📊 Overview",
    "⚙️ Operations",
    "😊 Customer",
    "🔍 Deep Dive",
    "📁 Project",
    "🙋 About Me"
])

# =========================
# 📊 OVERVIEW
# =========================
with tab1:

    c1, c2 = st.columns([2,1])

    with c1:
        trend = df.groupby("Order_Date").size().reset_index(name="Orders")
        fig = px.area(trend, x="Order_Date", y="Orders")
        fig.update_traces(line_color=PRIMARY, fillcolor="rgba(255,215,0,0.3)")
        st.plotly_chart(apply_theme(fig), use_container_width=True)

    with c2:
        pie = df["City"].value_counts().reset_index()
        pie.columns = ["City", "Orders"]
        fig2 = px.pie(
            pie,
            names="City",
            values="Orders",
            color_discrete_sequence=[PRIMARY, SECONDARY, ACCENT]
        )
        st.plotly_chart(apply_theme(fig2), use_container_width=True)

    st.subheader("⏰ Order Heatmap")

    df["Day"] = df["Order_Date"].dt.day_name()
    pivot = df.pivot_table(index="Day", columns="order_hour", aggfunc="size", fill_value=0)

    fig3 = px.imshow(
        pivot,
        color_continuous_scale=["#1a1a1a", PRIMARY, SECONDARY]
    )
    st.plotly_chart(apply_theme(fig3), use_container_width=True)

# =========================
# ⚙️ OPERATIONS
# =========================
with tab2:

    c3, c4 = st.columns(2)

    with c3:
        city_time = df.groupby("City")["Time_taken (min)"].mean().reset_index()
        fig4 = px.bar(
            city_time,
            x="City",
            y="Time_taken (min)",
            color="Time_taken (min)",
            color_continuous_scale=[PRIMARY, SECONDARY]
        )
        st.plotly_chart(apply_theme(fig4), use_container_width=True)

    with c4:
        hour = df.groupby("order_hour").size().reset_index(name="Orders")
        fig5 = px.line(hour, x="order_hour", y="Orders")
        fig5.update_traces(line_color=SECONDARY)
        st.plotly_chart(apply_theme(fig5), use_container_width=True)

    st.subheader("🚦 Traffic Impact")

    fig6 = px.box(
        df,
        x="Road_traffic_density",
        y="Time_taken (min)",
        color="Road_traffic_density",
        color_discrete_sequence=[PRIMARY, SECONDARY, ACCENT]
    )
    st.plotly_chart(apply_theme(fig6), use_container_width=True)

# =========================
# 😊 CUSTOMER
# =========================
with tab3:

    c5, c6 = st.columns(2)

    with c5:
        fig7 = px.bar(
            df.groupby("Weather_conditions")["Delivery_person_Ratings"].mean().reset_index(),
            x="Weather_conditions",
            y="Delivery_person_Ratings",
            color="Delivery_person_Ratings",
            color_continuous_scale=[PRIMARY, SECONDARY]
        )
        st.plotly_chart(apply_theme(fig7), use_container_width=True)

    with c6:
        fig8 = px.bar(
            df.groupby("Road_traffic_density")["Delivery_person_Ratings"].mean().reset_index(),
            x="Road_traffic_density",
            y="Delivery_person_Ratings",
            color="Delivery_person_Ratings",
            color_continuous_scale=[PRIMARY, SECONDARY]
        )
        st.plotly_chart(apply_theme(fig8), use_container_width=True)

    st.subheader("⭐ Rating Distribution")

    fig9 = px.histogram(
        df,
        x="Delivery_person_Ratings",
        nbins=20,
        color_discrete_sequence=[PRIMARY]
    )
    st.plotly_chart(apply_theme(fig9), use_container_width=True)

# =========================
# 🔍 DEEP DIVE
# =========================
with tab4:

# =========================
# ⚡ Delivery Time vs Rating (Clustered Column)
# =========================

# 🔥 BUAT KATEGORI DELIVERY TIME
    def time_category(x):
        if x <= 20:
            return "Fast"
        elif x <= 40:
            return "Medium"
        else:
            return "Slow"

    df["Time_Category"] = df["Time_taken (min)"].apply(time_category)

    # 🔥 AGGREGATE
    cluster = df.groupby(["Time_Category", "City"])["Delivery_person_Ratings"].mean().reset_index()

    # 🔥 PLOT
    fig10 = px.bar(
        cluster,
        x="Time_Category",
        y="Delivery_person_Ratings",
        color="City",
        barmode="group",  # 🔥 clustered
        color_discrete_sequence=[PRIMARY, SECONDARY, ACCENT]
    )

    fig10.update_layout(
        title="Delivery Time Category vs Rating",
        xaxis_title="Delivery Speed Category",
        yaxis_title="Average Rating"
    )

    st.plotly_chart(apply_theme(fig10), use_container_width=True)
    st.subheader("🚴 Vehicle Impact")

    fig11 = px.box(
        df,
        x="Type_of_vehicle",
        y="Time_taken (min)",
        color="Type_of_vehicle",
        color_discrete_sequence=[PRIMARY, SECONDARY, ACCENT]
    )
    st.plotly_chart(apply_theme(fig11), use_container_width=True)

# =========================
# 📁 PROJECT
# =========================
with tab5:

    st.header("📁 Project Overview")

    # =========================
    # 🎯 OBJECTIVE
    # =========================
    st.subheader("🎯 Objective")
    st.markdown("""
    Menganalisis faktor-faktor utama yang memengaruhi **rating kurir** dalam layanan food delivery, 
    dengan fokus pada aspek operasional seperti kecepatan delivery, jarak, traffic, dan cuaca.
    """)

    # =========================
    # 🧩 PROBLEM
    # =========================
    st.subheader("⚠️ Problem Statement")
    st.markdown("""
    Rating pelanggan sebagai indikator kepuasan dipengaruhi oleh berbagai faktor operasional 
    yang tidak konsisten dan belum teridentifikasi secara jelas.

    Hal ini berpotensi menyebabkan:
    - Ketidakefisienan operasional
    - Penurunan kualitas layanan
    - Strategi delivery yang kurang optimal
    """)

    # =========================
    # 📊 DATASET
    # =========================
    st.subheader("📊 Dataset")
    st.markdown("""
    - Source: Kaggle (Zomato Delivery Operations Dataset)
    - Data mencakup:
        - Order & waktu delivery
        - Rating pelanggan
        - Traffic & cuaca
        - Lokasi & jarak
    """)


    # =========================
    # 🔍 KEY INSIGHTS
    # =========================
    st.subheader("🔍 Key Insights")

    st.markdown("""
    - 🚀 **Delivery speed adalah faktor utama yang memengaruhi rating**
    - 🚦 Traffic tinggi → waktu delivery lebih lama & tidak konsisten
    - 🌫 Cuaca memengaruhi waktu, tapi tidak signifikan ke rating
    - 🎉 Festival → lonjakan waktu delivery (~45 menit)
    - 🌆 Area semi-urban → performa delivery lebih lambat
    - ⏰ Peak hour: 18:00–23:00 → periode paling kritikal
    """)

    # =========================
    # 📈 RECOMMENDATION
    # =========================
    st.subheader("📈 Recommendations")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        **🚀 Operational Strategy**
        - Optimasi rute delivery
        - Batasi multiple deliveries
        - Tambah driver saat peak hour
        - Monitoring SLA delivery
        """)

    with col2:
        st.markdown("""
        **😊 Customer Experience**
        - ETA lebih akurat & real-time
        - Notifikasi keterlambatan
        - Kompensasi jika delay
        - Program loyalty pelanggan
        """)

    # =========================
    # 💡 FINAL TAKEAWAY
    # =========================
    st.subheader("💡 Final Takeaway")
    st.info("""
    Fokus utama peningkatan performa delivery harus diarahkan pada optimalisasi kecepatan pengantaran,
    karena delivery speed terbukti menjadi faktor paling signifikan dalam menentukan kepuasan pelanggan.
    """)
    st.link_button("📊 Dataset Kaggle",
    "https://www.kaggle.com/datasets/saurabhbadole/zomato-delivery-operations-analytics-dataset")

    st.link_button("📑 View Presentation",
    "https://canva.link/edsqp1its20c3bp")
# =========================
# 🙋 ABOUT ME
# =========================
with tab6:

    st.header("🙋 About Me")

    st.markdown("""
    ### **Reyhan Nandita Al Zahra**
    **Data Analyst**

    Data Analyst dengan kemampuan dalam mengolah, menganalisis, dan memvisualisasikan data untuk menghasilkan insight yang mendukung pengambilan keputusan berbasis data.

    ---

    ### 📊 Technical Skills

    #### 📊 Data Analysis & Processing
    - Exploratory Data Analysis (EDA)
    - Data Cleaning & Data Wrangling
    - Data Transformation
    - Statistical Analysis
    - Data Validation & Quality Checking

    #### 🐍 Programming & Query
    - Python (Pandas, NumPy)
    - SQL (MySQL, PostgreSQL)
    - Data Manipulation & Query Optimization

    #### 📈 Data Visualization
    - Power BI
    - Tableau
    - Matplotlib & Seaborn
    - Plotly (Interactive Dashboard)

    #### 🗄️ Database & Data Handling
    - Relational Database Management
    - Data Modeling (Basic)
    - ETL Process (Extract, Transform, Load)

    #### 📊 Business & Analytical Skills
    - KPI & Metrics Analysis
    - Business Insight Generation
    - Reporting & Dashboard Development
    - Problem Solving & Critical Thinking

    #### 🛠️ Tools & Others
    - Microsoft Excel (Pivot Table, VLOOKUP, Dashboard)
    - Google Sheets
    - Streamlit (Data Apps)
    - Git (Version Control)

    ---

    ### 💡 Soft Skills
    - Analytical Thinking
    - Attention to Detail
    - Communication Skills
    - Time Management
    - Adaptability

    ---

    ### 📬 Contact
    - **LinkedIn:** [Reyhan Nandita Al Zahra](https://www.linkedin.com/in/reyhan-nandita-al-zahra-64a82a278/)
    - **Email:** alzahrareyhan@gmail.com
    """)
st.caption("🔥 Portfolio Dashboard -Reyhan Nandita Al Zahra -Data Analyst")