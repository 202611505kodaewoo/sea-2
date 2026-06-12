import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st
import platform

# =========================================================================
# 한글 폰트 설정
# =========================================================================
if platform.system() == 'Windows':
    plt.rc('font', family='Malgun Gothic')
elif platform.system() == 'Darwin': 
    plt.rc('font', family='AppleGothic')
else: 
    plt.rc('font', family='NanumBarunGothic')

plt.rcParams['axes.unicode_minus'] = False  

# =========================================================================
# 1. 스트림릿 페이지 설정
# =========================================================================
st.set_page_config(page_title="해수면 온도 기반 어획량 예측", layout="wide")

st.title("🌊 해수면 온도 변화에 따른 연도별 물고기 어획량 예측 시스템")
st.markdown("---")

# =========================================================================
# 2. 가상 데이터 생성 (연도별 해수면 온도 및 어획량 데이터)
# =========================================================================
@st.cache_data
def load_fishery_data():
    np.random.seed(42)
    years = np.arange(2010, 2026) # 2010 ~ 2025
    
    # 해수면 온도 시뮬레이션
    sea_temp = 15.0 + (years - 2010) * 0.12 + np.random.normal(0, 0.2, len(years))
    # 어획량 시뮬레이션 (온도 상승 시 감소 경향)
    catch_volume = 500 - (sea_temp - 15.0) * 80 + np.random.normal(0, 30, len(years))
    
    df = pd.DataFrame({
        "연도": years,
        "해수면온도(°C)": np.round(sea_temp, 2),
        "어획량(톤)": np.round(catch_volume, 1)
    })
    return df

df_fishery = load_fishery_data()

# =========================================================================
# 3. 레이아웃 배치
# =========================================================================
col1, col2 = st.columns([1, 1.2])

with col1:
    st.subheader("📊 수온 및 어획량 데이터 통계 요약 (2010~2025)")
    st.write(f"• **조사 대상 연도:** 총 {len(df_fishery)} 개년")
    st.write(f"• **최근 평균 해수면 온도:** {df_fishery['해수면온도(°C)'].mean():.2f} °C")
    st.write(f"• **연평균 물고기 어획량:** {df_fishery['어획량(톤)'].mean():.1f} 톤")
    st.markdown("---")

    st.subheader("🔮 미래 어획량 예측 정보 입력")
    year_input = st.number_input("예측 대상 연도 입력", min_value=2026, max_value=2035, value=2027, step=1)
    temp_input = st.number_input("예상 해수면 온도 입력 (°C)", min_value=14.0, max_value=20.0, value=17.2, step=0.1)

    # 선형 예측 수식
    predicted_catch = 500 - (temp_input - 15.0) * 80
    if predicted_catch < 10:  
        predicted_catch = 10.0

    if st.button("🚀 AI 기반 미래 어획량 예측 시작"):
        st.success(f"**분석 결과: [{year_input}년] 예상 해수면 온도가 [{temp_input}°C]일 때, 예상 물고기 어획량은 약 【 {predicted_catch:.1f} 톤 】 입니다.**")

with col2:
    st.subheader("📈 연도별 어획량 변화 및 추세 분석")
    
    # 그래프 크기를 살짝 키우고 배치를 조절
    fig, ax1 = plt.subplots(figsize=(8, 5.5))

    # 1. 어획량 막대 그래프 (왼쪽 y축)
    color1 = '#4C72B0'
    ax1.set_xlabel('연도', fontsize=12, labelpad=10)
    ax1.set_ylabel('물고기 어획량 (톤)', color=color1, fontsize=12)
    bars = ax1.bar(df_fishery['연도'], df_fishery['어획량(톤)'], color=color1, alpha=0.6, label="과거 어획량")
    ax1.tick_params(axis='y', labelcolor=color1)
    
    # AI 예측 어획량 시각화 (별표)
    sc1 = ax1.scatter(year_input, predicted_catch, color="red", marker="*", s=250, label="AI 예측 어획량", zorder=5)

    # 2. 해수면 온도 선 그래프 (오른쪽 y축)
    ax2 = ax1.twinx()
    color2 = '#C44E52'
    ax2.set_ylabel('해수면 온도 (°C)', color=color2, fontsize=12)
    line = ax2.plot(df_fishery['연도'], df_fishery['해수면온도(°C)'], color=color2, marker='o', linewidth=2, label="해수면 온도")
    ax2.tick_params(axis='y', labelcolor=color2)
    
    # 예측 설정 수온 시각화 (X표)
    sc2 = ax2.scatter(year_input, temp_input, color="orange", marker="X", s=150, label="예측 설정 수온", zorder=5)

    # ---------------------------------------------------------------------
    # 🛠️ 그래프 디테일 수정 (가독성 확보)
    # ---------------------------------------------------------------------
    # ① X축 눈금을 소수점(.0) 없이 정수 연도로만 깔끔하게 표시
    all_years = np.append(df_fishery['연도'].values, year_input)
    ax1.set_xticks(np.arange(min(all_years), max(all_years) + 2, 2)) 
    
    # ② 예측 데이터가 잘리지 않도록 X축 여백 공간 확보
    ax1.set_xlim(min(df_fishery['연도']) - 1, max(all_years) + 1)

    # ③ 제목 및 그리드 설정
    plt.title("해수면 온도 상승에 따른 어획량 변동 추이", fontsize=15, pad=35) # 타이틀 여백 확보
    ax1.grid(True, linestyle="--", alpha=0.5)
    
    # ④ 겹침 방지: 범례(Legend)를 그래프 상단 외부로 이동
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    
    # 두 축의 범례를 하나로 합쳐서 차트 상단(bbox_to_anchor)에 배치
    ax1.legend(lines1 + lines2, labels1 + labels2, 
               loc='upper center', bbox_to_anchor=(0.5, 1.12), ncol=4, fontsize=10)

    plt.tight_layout()
    st.pyplot(fig)