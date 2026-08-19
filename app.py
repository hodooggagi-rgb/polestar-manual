import streamlit as st
import google.generativeai as genai

# -------------------------------------------------------------------
# 1. 페이지 설정 및 사이드바 UI
# -------------------------------------------------------------------
st.set_page_config(page_title="Polestar 실시간 웹 매뉴얼", page_icon="🚗")

st.title("🚗 Polestar 실시간 음성 매뉴얼")
st.caption("Google 실시간 웹 검색(Grounding) + Gemini API 에이전트")

st.sidebar.header("⚙️ 검색 옵션")
api_key = st.sidebar.text_input("Gemini API Key 입력", type="password")

selected_model = st.sidebar.selectbox("차종 선택", ["Polestar 2", "Polestar 3", "Polestar 4"])

if not api_key:
    st.info("👈 시작하려면 사이드바에 Google Gemini API Key를 입력해 주세요.")
    st.stop()

genai.configure(api_key=api_key)

# -------------------------------------------------------------------
# 2. 실시간 구글 검색 기반 매뉴얼 답변 생성 함수
# -------------------------------------------------------------------
def ask_online_manual(user_query, car_model):
    # 구글 실시간 검색 도구(google_search_retrieval)를 연결한 Gemini 모델 설정
    try:
        model = genai.GenerativeModel(
            model_name="gemini-3.6-flash",
            tools="google_search_retrieval"
        )
    except Exception:
        model = genai.GenerativeModel(model_name="gemini-3.6-flash")

    prompt = f"""
    당신은 폴스타({car_model}) 차량 전문 안내 에이전트입니다.
    구글 실시간 검색을 활용하여 폴스타 공식 매뉴얼 웹사이트(https://www.polestar.com/kr/manual)의 최신 정보를 검색하세요.
    검색한 내용을 바탕으로 사용자의 질문에 대해 정확하고 친절하게 단계별 조치 방법을 설명해 주세요.

    [대상 차량]: {car_model}
    [사용자 질문]: {user_query}
    """
    
    response = model.generate_content(prompt)
    return response.text

# -------------------------------------------------------------------
# 3. 사용자 입력 (음성 / 텍스트)
# -------------------------------------------------------------------
tab_audio, tab_text = st.tabs(["🎙️ 음성 질문하기", "💬 텍스트 질문하기"])

user_question = None

with tab_audio:
    st.write("마이크 버튼을 눌러 질문을 녹음하세요.")
    audio_data = st.audio_input("음성 입력")
    
    if audio_data:
        with st.spinner("음성을 인식하고 있습니다..."):
            audio_bytes = audio_data.read()
            stt_model = genai.GenerativeModel("gemini-3.6-flash")
            stt_prompt = "이 음성을 들어보고, 발화된 한국어 질문만 텍스트로 그대로 변환해 주세요. 부연 설명은 하지 마세요."
            
            stt_result = stt_model.generate_content([
                stt_prompt,
                {"mime_type": "audio/wav", "data": audio_bytes}
            ])
            user_question = stt_result.text.strip()
            st.success(f"인식된 질문: **\"{user_question}\"**")

with tab_text:
    text_input = st.text_input("질문을 입력하세요", placeholder="예: 실내 조명이 어두워 / 와이퍼 작동 방법")
    if st.button("검색") and text_input:
        user_question = text_input

# -------------------------------------------------------------------
# 4. 최종 답변 출력
# -------------------------------------------------------------------
if user_question:
    st.info(f"🌐 온라인 실시간 매뉴얼 검색 중: **{selected_model}**")
    with st.spinner("폴스타 공식 매뉴얼을 검색하여 답변을 작성하고 있습니다..."):
        try:
            answer = ask_online_manual(user_question, selected_model)
            
            st.subheader("🤖 안내 답변")
            st.write(answer)
        except Exception as err:
            st.error(f"답변 처리 중 오류가 발생했습니다: {err}")