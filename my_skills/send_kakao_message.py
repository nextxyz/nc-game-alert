import requests
import os
import json
# --- 1. 카카오톡 전송 클래스 ---
class KakaoMessenger:
    def __init__(self, token_path='my_skills/kakao_token.json'):
        self.token_path = token_path
        self.url = 'https://kapi.kakao.com/v2/api/talk/memo/default/send'
        self.access_token = self._load_token()

    def _load_token(self):
        """저장된 파일에서 access_token을 로드합니다."""
        if not os.path.exists(self.token_path):
            raise FileNotFoundError(f"{self.token_path} 파일이 없습니다. 토큰을 먼저 발급받으세요.")
            
        with open(self.token_path, 'r', encoding='utf-8') as f:
            auth_data = json.load(f)
            return auth_data.get('access_token')

    def send_text_message(self, text, button_title="확인", web_url="https://m.sports.naver.com/kbaseball/schedule/index"):
        """기본 텍스트 템플릿 메시지를 나에게 보냅니다."""
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/x-www-form-urlencoded;charset=utf-8"
        }

        payload = {
            "object_type": "text",
            "text": text,
            "link": {
                "web_url": web_url,
                "mobile_web_url": web_url
            },
            "button_title": button_title
        }

        data = {
            "template_object": json.dumps(payload)
        }

        response = requests.post(self.url, headers=headers, data=data)

        if response.status_code == 200:
            print("✅ 카카오톡 메시지 전송 성공!")
            return True
        else:
            print(f"❌ 전송 실패 (상태 코드: {response.status_code})")
            print(f"상세 내용: {response.text}")
            return False

def send_kakao_message(message):
    # 3. 카카오톡 전송
    messenger = KakaoMessenger()
    success = messenger.send_text_message(
        text=f"⚾ 경기 알림\n\n{message}"
    )
    
    if success:
        return f"카카오톡으로 성공적으로 보냈습니다."
    else:
        return "카카오톡 전송에 실패했습니다."

if __name__ == "__main__":
    send_kakao_message("Test")