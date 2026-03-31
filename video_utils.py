import re
from urllib.parse import urlparse, parse_qs
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import TextFormatter

def extract_video_id(url: str) -> str:
    """Youtube URL에서 Video ID를 추출합니다."""
    # 1. urllib을 통한 정형 파싱
    parsed = urlparse(url)
    if parsed.hostname == 'youtu.be':
        return parsed.path[1:]
    if parsed.hostname in ('www.youtube.com', 'youtube.com'):
        if parsed.path == '/watch':
            qs = parse_qs(parsed.query)
            return qs.get('v', [None])[0]
        if parsed.path.startswith('/embed/'):
            return parsed.path.split('/')[2]
        if parsed.path.startswith('/v/'):
            return parsed.path.split('/')[2]
        if parsed.path.startswith('/shorts/'):
            return parsed.path.split('/')[2]
            
    # 2. 정규식을 통한 백업 파싱 (11자리 ID 매칭)
    match = re.search(r"(?:v=|\/)([0-9A-Za-z_-]{11}).*", url)
    if match:
        return match.group(1)
    
    raise ValueError("유효한 유튜브 링크가 아닙니다. (video_id를 찾을 수 없음)")

def get_video_transcript(url: str) -> str:
    """유튜브 링크를 받아서 자막(Transcript) 문자열 전체를 반환합니다."""
    try:
        video_id = extract_video_id(url)
    except ValueError as e:
        raise Exception(f"오류: {str(e)}")
        
    try:
        # 한국어 우선, 없으면 영어 자막을 가져오도록 설정
        api = YouTubeTranscriptApi()
        fetched_transcript = api.fetch(video_id, languages=['ko', 'en'])
        
        # 딕셔너리 리스트 형태를 하나의 문자열 형태(text)로 변환
        formatter = TextFormatter()
        text_formatted = formatter.format_transcript(fetched_transcript)
        
        return text_formatted
    except Exception as e:
        raise Exception(f"자막을 추출할 수 없습니다. 동영상에 자막이 없거나 자동 생성 자막이 비활성화되었을 수 있습니다.\n상세 에러: {str(e)}")
