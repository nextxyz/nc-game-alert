import os
import json
import requests

# 카카오 OAuth 토큰 발급 스크립트.
# 자격 증명은 코드에 하드코딩하지 말고 환경 변수로 전달합니다.
#   KAKAO_REST_API_KEY : 카카오 앱 REST API 키 (client_id)
#   KAKAO_AUTH_CODE    : 인증 URL로 발급받은 code
#   KAKAO_REDIRECT_URI : 등록된 Redirect URI (기본값 https://localhost.com)

uri = "https://kauth.kakao.com/oauth/token"

data = {
    "grant_type": "authorization_code",
    "client_id": os.environ["KAKAO_REST_API_KEY"],
    "redirect_uri": os.environ.get("KAKAO_REDIRECT_URI", "https://localhost.com"),
    "code": os.environ["KAKAO_AUTH_CODE"],
}

response = requests.post(uri, data=data)
tokens = response.json()
print(tokens)

with open("my_skills/kakao_token.json", "w") as fp:
    json.dump(tokens, fp)
