import streamlit as st
import gspread
from google.oauth2.service_account import Credentials
from streamlit_drawable_canvas import st_canvas
from PIL import Image
import io

# 1. 구글 시트 인증 설정
def get_gspread_client():
    # Streamlit Secrets에서 보안 정보를 가져옵니다
    creds_info = st.secrets["gcp_service_account"]
    scope = ['https://www.googleapis.com/auth/spreadsheets', 'https://www.googleapis.com/auth/drive']
    creds = Credentials.from_service_account_info(creds_info, scopes=scope)
    return gspread.authorize(creds)

st.set_page_config(page_title="2026 진로진학캠프 출석부", layout="centered")
st.title("✍️ [2026 진로진학캠프] 전자 서명")

# 2. 사용자 입력 정보
st.info("학생 정보를 정확히 입력해 주세요.")
program = st.selectbox("참여 프로그램", ["자기주도학습 멘토링", "계열탐색 및 자기설계 멘토링", "고교학점제 멘토링"])

c1, c2, c3 = st.columns(3)
with c1: grade = st.text_input("학년", placeholder="예: 3")
with c2: class_nm = st.text_input("반", placeholder="예: 1")
with c3: num = st.text_input("번호", placeholder="예: 15")
name = st.text_input("성명", placeholder="홍길동")

st.markdown("---")
st.write("아래 칸에 서명해 주세요.")

# 3. 서명 패드
canvas_result = st_canvas(
    stroke_width=3,
    stroke_color="#000000",
    background_color="#f0f0f0",
    height=200,
    width=400,
    drawing_mode="freedraw",
    key="canvas",
)

if st.button("서명 제출 및 출석 완료"):
    if name and canvas_result.image_data is not None:
        try:
            client = get_gspread_client()
            # 쌤의 구글시트 URL을 여기에 적어주세요
            sheet_url = "https://docs.google.com/spreadsheets/d/1ZCmf3T5Mg4N3X6mhsb5b4oN2ZNibbZ2fSvqm-nU16iM/edit"
            doc = client.open_by_url(sheet_url)
            worksheet = doc.worksheet(program)
            
            # 시트 데이터 가져오기 (헤더 3행 제외하고 4행부터 데이터)
            data = worksheet.get_all_values()
            
            # 매칭되는 행 찾기 (학년, 반, 번호, 성명 일치 여부 확인)
            target_row = -1
            for i, row in enumerate(data[3:], start=4):
                if row[2] == grade and row[3] == class_nm and row[4] == num and row[5] == name:
                    target_row = i
                    break
            
            if target_row != -1:
                # 서명 칸(H열 = 8번째 열)에 "완료" 표시 (이미지 자동 삽입은 복잡하므로 우선 텍스트로 처리)
                worksheet.update_cell(target_row, 8, "서명완료(Web)")
                st.success(f"{name} 학생, 출석 확인되었습니다!")
            else:
                st.error("명단에 정보가 없습니다. 학년, 반, 번호, 성명을 확인해 주세요.")
        except Exception as e:
            st.error(f"오류가 발생했습니다: {e}")
    else:
        st.warning("정보 입력과 서명을 모두 완료해 주세요.")
