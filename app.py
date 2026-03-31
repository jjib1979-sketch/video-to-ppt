import streamlit as st
import os

from video_utils import get_video_transcript
from ai_utils import generate_ppt_content
from ppt_generator import create_ppt

# Streamlit 기본 설정
st.set_page_config(page_title="Video to PPT Generator", page_icon="📝", layout="centered")

st.title("🎥 YouTube to PPT Generator")
st.markdown("""
유튜브 영상 링크를 입력하면, 자막을 추출하고 **원본 내용만을 인용하여** 약 5장 내외의 PPT를 자동 생성합니다.  
*(주의: 이 서비스는 자막이 있는 YouTube 영상 및 Shorts에서만 동작합니다)*
""")

# API 키 보안 유지 및 자동 로드 (.streamlit/secrets.toml 파일 또는 환경변수에서 가져옴)
try:
    api_key = st.secrets.get("GEMINI_API_KEY", "")
except FileNotFoundError:
    api_key = ""

# 사용자 입력 받기
if not api_key or api_key == "여기에_키를_입력하세요":
    st.warning("🔒 힌트: 보안 파일(`.streamlit/secrets.toml`)에 API 키를 저장하면 매번 입력할 필요가 없습니다.")
    api_key = st.text_input("🔑 Google Gemini API Key", type="password", help="임시로 여기에 키를 입력할 수도 있습니다.")
else:
    st.success("✅ 시스템 내 안전한 보안 저장소에서 API 키가 자동으로 연결되었습니다.")

video_url = st.text_input("🔗 YouTube 링크 (일반 영상 혹은 Shorts)", placeholder="https://www.youtube.com/watch?v=...")

# 버튼을 눌러 실행
if st.button("🚀 분석 및 PPT 생성 시작"):
    if not api_key or api_key == "여기에_키를_입력하세요":
        st.error("Gemini API 키가 필요합니다. 보안 파일에 키를 저장하거나 창에 입력해 주세요.")
    elif not video_url:
        st.error("YouTube 영상 링크를 입력하셔야 합니다.")
    else:
        with st.spinner("1️⃣ 영상에서 자막을 추출하는 중입니다..."):
            try:
                transcript_text = get_video_transcript(video_url)
            except Exception as e:
                st.error(f"자막 추출 실패: {str(e)}")
                st.stop()
                
        # 추출된 자막 길이 정보 (디버그/정보용)
        st.info(f"자막 추출 완료! 총 {len(transcript_text)}자의 텍스트를 분석합니다.")
        
        with st.spinner("2️⃣ 인공지능이 텍스트를 분석하고 PPT 내용을 구성 중입니다... (1~2분 소요)"):
            try:
                # Gemini 호출. 시간이 걸릴 수 있습니다.
                ppt_data_json = generate_ppt_content(api_key, transcript_text)
            except Exception as e:
                st.error(f"AI 분석 실패: {str(e)}")
                st.stop()
        
        with st.expander("👀 분석된 PPT 구조(JSON) 미리보기"):
            st.json(ppt_data_json)
        
        with st.spinner("3️⃣ PPT 파일을 생성 중입니다..."):
            try:
                output_file = "output_presentation.pptx"
                create_ppt(ppt_data_json, output_file)
                
                # 완성된 PPT 다운로드 버튼 렌더링
                with open(output_file, "rb") as file:
                    btn = st.download_button(
                        label="📥 완성된 PPT 다운로드",
                        data=file,
                        file_name="video_summary.pptx",
                        mime="application/vnd.openxmlformats-officedocument.presentationml.presentation"
                    )
                st.success("✅ PPT 파일 생성이 완료되었습니다! 위 버튼을 눌러 다운로드하세요.")
            except Exception as e:
                st.error(f"PPT 생성 중 오류 발생: {str(e)}")
                st.stop()
