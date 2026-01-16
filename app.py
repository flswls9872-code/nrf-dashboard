
import streamlit as st
import pandas as pd
import plotly.express as px

# 1. 페이지 설정: 와이드 모드 및 테마 컬러 설정
st.set_page_config(page_title="NRF R&D 정책분석 서비스", layout="wide")

@st.cache_data
def load_data():
    # 파일 로드 (파일명 확인 필수)
    df1 = pd.read_csv('한국연구재단_R and D Brief_20250903.csv', encoding='cp949')
    df2 = pd.read_csv('한국연구재단_이슈 리포트_20250903 (1).csv', encoding='cp949')

    # 전처리: 컬럼명 공백 제거 및 연도 추출
    df1.columns = df1.columns.str.strip()
    df2.columns = df2.columns.str.strip()
    df = pd.concat([df1, df2], ignore_index=True)
    df['연도'] = df['고유번호(번호)'].str.strip().str[:4]

    # 소속 및 저자 정보 정제
    df['소속'] = df['소속'].fillna('정보없음')
    df['주저자'] = df['주저자'].fillna('정보없음')
    return df

df = load_data()

# 2. 사이드바 디자인
st.sidebar.image("https://www.nrf.re.kr/site/main/images/common/logo.png", width=200) # 로고 예시
st.sidebar.markdown("---")
st.sidebar.title("🛠️ 분석 제어판")

# 연도 선택 필터
all_years = sorted(df['연도'].unique(), reverse=True)
selected_years = st.sidebar.multiselect("📅 분석 연도", all_years, default=all_years[:5])

# 검색어 필터
search_query = st.sidebar.text_input("🔍 키워드 검색 (제목/저자)", "")

# 데이터 필터링 로직
filtered_df = df[df['연도'].isin(selected_years)]
if search_query:
    filtered_df = filtered_df[
        filtered_df['자료제목'].str.contains(search_query, case=False, na=False) |
        filtered_df['주저자'].str.contains(search_query, case=False, na=False)
    ]

# 3. 메인 화면 디자인
st.title("📊 NRF R&D 데이터 인사이트 대시보드")
st.caption("한국연구재단에서 발행한 R&D Brief 및 이슈 리포트 통합 분석 결과")

# 요약 지표 (KPI) 카드
m1, m2, m3 = st.columns(3)
with m1:
    st.container(border=True).metric("총 분석 건수", f"{len(filtered_df)} 건")
with m2:
    st.container(border=True).metric("선택된 기간", f"{min(selected_years)} - {max(selected_years)}")
with m3:
    st.container(border=True).metric("주요 소속기관", filtered_df['소속'].value_counts().idxmax())

st.markdown("### 📈 데이터 시각화")
c1, c2 = st.columns([6, 4]) # 6:4 비율로 배치

with c1:
    st.subheader("연도별 리포트 발행 추이")
    yearly_data = filtered_df.groupby('연도').size().reset_index(name='건수')
    fig_line = px.line(yearly_data, x='연도', y='건수', markers=True, 
                       color_discrete_sequence=['#1f77b4'], template="plotly_white")
    st.plotly_chart(fig_line, use_container_width=True)

with c2:
    st.subheader("소속기관별 점유율 (Top 7)")
    top_orgs = filtered_df['소속'].value_counts().head(7)
    fig_pie = px.pie(values=top_orgs.values, names=top_orgs.index, hole=0.5,
                     color_discrete_sequence=px.colors.sequential.RdBu)
    st.plotly_chart(fig_pie, use_container_width=True)

st.markdown("---")
st.subheader("📋 상세 자료 리스트")
# 깔끔하게 보여줄 컬럼만 선택
display_cols = ['연도', '자료종류', '자료제목', '소속', '주저자']
st.dataframe(filtered_df[display_cols], use_container_width=True, hide_index=True)

# 하단 다운로드 섹션
st.download_button(
    label="📩 필터링된 데이터 CSV 다운로드",
    data=filtered_df.to_csv(index=False).encode('cp949'),
    file_name='nrf_analysis_report.csv',
    mime='text/csv',
)
