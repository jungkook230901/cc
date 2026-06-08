import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# =========================
# 網頁配置 (PAGE CONFIG)
# =========================
st.set_page_config(
    page_title="PGA Tour Pro Analytics",
    page_icon="⛳",
    layout="wide"
)

# 自定義介面樣式
st.markdown("""
    <style>
    .main { background-color: #f0f2f6; }
    .stMetric { background-color: #ffffff; padding: 15px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
    </style>
""", unsafe_allow_html=True)

# =========================
# 球員資料庫
# =========================
PLAYERS = {
    "Scottie Scheffler": {"country": "USA", "specialty": "Iron Play", "rank": 1},
    "Rory McIlroy": {"country": "NIR", "specialty": "Driving Dist", "rank": 2},
    "Jon Rahm": {"country": "ESP", "specialty": "Short Game", "rank": 3},
    "Viktor Hovland": {"country": "NOR", "specialty": "Ball Striking", "rank": 4},
    "Xander Schauffele": {"country": "USA", "specialty": "Consistency", "rank": 5},
    "Hideki Matsuyama": {"country": "JPN", "specialty": "Iron Play", "rank": 6},
    "Ludvig Aberg": {"country": "SWE", "specialty": "Driving Dist", "rank": 7},
}

# =========================
# 側邊欄控制面板
# =========================
with st.sidebar:
    st.title("⚙ Control Panel")
    selected_countries = st.multiselect("選擇國籍", ["USA", "NIR", "ESP", "NOR", "JPN", "SWE"], default=["USA", "NIR", "ESP", "NOR", "JPN", "SWE"])
    metric_focus = st.selectbox("核心指標", ["Season Points", "Earnings", "Win Probability"], index=0)
    color_theme = st.selectbox("圖表配色", ["Viridis", "Portland", "Greens"])
    
    st.divider()
    if st.button("🔄 刷新最新球員數據"):
        st.cache_data.clear()
        st.rerun()

# =========================
# ETL 資料管道
# =========================
@st.cache_data
def load_golf_data(countries):
    results = []
    for name, info in PLAYERS.items():
        if info['country'] in countries:
            base_points = 5000 / info['rank']
            random_swing = np.random.uniform(0.95, 1.05)
            current_points = base_points * random_swing
            consistency = np.random.uniform(65, 80) / info['rank']
            
            results.append({
                "Player": name,
                "Country": info['country'],
                "Specialty": info['specialty'],
                "Current Rank": info['rank'],
                "Points": round(current_points, 2),
                "Consistency Index": round(consistency, 2),
                "Recent Trend(%)": round((random_swing - 1) * 100, 2)
            })
    return pd.DataFrame(results)

# =========================
# 載入數據
# =========================
df = load_golf_data(selected_countries)

# =========================
# 主畫面配置
# =========================
st.title("⛳ PGA Tour 頂尖球員表現與排名追蹤儀表板")
st.write(f"最後同步時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if df.empty:
    st.warning("請至少選擇一個國家以顯示數據。")
    st.stop()

# =========================
# KPI 卡片
# =========================
col1, col2, col3, col4 = st.columns(4)
col1.metric("追蹤球員數", len(df))
col2.metric("平均積分", f"{df['Points'].mean():.0f}")
col3.metric("本週最佳進步", df.loc[df['Recent Trend(%)'].idxmax(), "Player"], f"{df['Recent Trend(%)'].max()}%")
col4.metric("排名首位", df.loc[df['Current Rank'].idxmin(), "Player"])

st.divider()

# =========================
# 進階視覺化
# =========================
row1_col1, row1_col2 = st.columns(2)

with row1_col1:
    st.subheader("📊 球員積分排名比較")
    fig_bar = px.bar(df.sort_values("Points"), x="Points", y="Player", 
                     orientation="h", color="Points", color_continuous_scale=color_theme)
    st.plotly_chart(fig_bar, use_container_width=True)

with row1_col2:
    st.subheader("🌍 全球球員分佈結構")
    fig_tree = px.treemap(df, path=["Country", "Specialty", "Player"], values="Points",
                          color="Recent Trend(%)", color_continuous_scale="RdYlGn")
    st.plotly_chart(fig_tree, use_container_width=True)

st.divider()

# 將原本的 Bubble Chart 改為滿版或獨立區塊，移除儀表圖
st.subheader("🫧 穩定度 vs 積分分析 (Bubble Chart)")
fig_bubble = px.scatter(df, x="Consistency Index", y="Points", size="Points", 
                        color="Country", hover_name="Player", title="球員綜合能力分析")
st.plotly_chart(fig_bubble, use_container_width=True)

# =========================
# 資料匯出與自動見解
# =========================
st.divider()
exp_col, ins_col = st.columns(2)

with exp_col:
    st.subheader("📥 匯出球員數據")
    csv = df.to_csv(index=False)
    st.download_button("下載 CSV 報告", csv, "pga_data.csv", "text/csv")

with ins_col:
    st.subheader("🧠 數據洞察提示")
    best = df.loc[df["Recent Trend(%)"].idxmax()]
    st.info(f"""
    🏆 **本週亮點**：來自 **{best['Country']}** 的 **{best['Player']}** 表現最為強勁，積分呈上升趨勢。  
    💡 **小提示**：您可以透過左側控制面板篩選不同國家，或切換配色主題來調整視覺效果。
    """)