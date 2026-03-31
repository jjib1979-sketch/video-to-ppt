import json
import google.generativeai as genai
from pydantic import BaseModel, Field

class SlideContent(BaseModel):
    title: str = Field(description="슬라이드의 제목 (주제)")
    content: list[str] = Field(description="슬라이드 본문에 들어갈 텍스트 항목 (마크다운 불릿 포인트나 문장들. 원본 영상의 글만 그대로 인용할 것)")

class PPTContent(BaseModel):
    title: str = Field(description="전체 PPT의 메인 제목 (영상 제목 등)")
    slides: list[SlideContent] = Field(description="총 5장 내외의 슬라이드 목록")

def generate_ppt_content(api_key: str, transcript: str) -> dict:
    """
    영상 자막을 입력받아 Gemini API를 사용하여 내용 수정 없이 원본 텍스트를 발췌하여 
    약 5장 내외의 PPT 슬라이드를 구성할 JSON 포맷으로 생성합니다.
    """
    genai.configure(api_key=api_key)
    
    # Gemini 2.5 Flash 모델 설정 (최신 빠르고 진보된 모델)
    # Structured Output 사용 (response_schema)이 가능하면 적용,
    # 여기서는 JSON 모드 형식의 프롬프트를 사용하여 호환성 보장
    model = genai.GenerativeModel("gemini-2.5-flash")
    
    sys_prompt = """
    당신은 영상 자막 데이터를 분석하여 파워포인트(PPT) 슬라이드 자료를 구성하는 도우미입니다.
    사용자가 입력하는 자막 데이터만 사용하여 약 5장 내외의 슬라이드 내용을 생성해야 합니다.

    [중요 규칙]
    1. 원본 텍스트 인용: 영상의 내용을 자체적으로 해석하거나, 없는 내용을 지어내서는 안 됩니다. 원본 자막에 있는 글(문장이나 단어)을 그대로 인용하여 본문을 작성하세요.
    2. 분량: 약 5장의 주요 슬라이드로 요약/분할 하세요.
    3. 구조: 각 슬라이드의 제목("title")과 본문 항목들("content" 배열)로 구성하세요.
    4. 반드시 유효한 JSON 포맷으로만 응답해야 합니다. 마크다운(` ```json ` 등) 블록 껍데기가 있으면 벗겨내고 순수한 JSON 문자열 객체만 반환하세요.
    
    [응답 JSON 형태 예시]
    {
      "title": "영상의 전체 주제 제목",
      "slides": [
        {
          "title": "슬라이드 1 제목",
          "content": ["(원본 자막 그대로 인용 1)", "(원본 자막 그대로 인용 2)"]
        },
        ... (약 5개 슬라이드 반복)
      ]
    }
    """
    
    user_prompt = f"다음 자막을 읽고 분석하여 위의 규칙대로 JSON을 생성해주세요:\n\n{transcript}"
    
    response = model.generate_content(
        contents=[
            {"role": "user", "parts": [sys_prompt]},
            {"role": "user", "parts": [user_prompt]}
        ]
    )
    
    text = response.text.strip()
    # 파싱을 위해 앞뒤 ```json ... ``` 같은 마크다운 제거
    if text.startswith("```json"):
        text = text.replace("```json", "", 1)
    if text.startswith("```"):
        text = text.replace("```", "", 1)
    if text.endswith("```"):
        text = text[::-1].replace("```", "", 1)[::-1]
    
    text = text.strip()
    
    try:
        parsed_json = json.loads(text)
        return parsed_json
    except json.JSONDecodeError as e:
        raise Exception(f"AI의 응답을 JSON으로 변환할 수 없습니다.\n원시 응답:\n{text}\n에러: {str(e)}")
