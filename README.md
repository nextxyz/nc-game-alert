# NC Game Alert ⚾

NC 다이노스(KBO) 경기 일정을 자동으로 조회하고, 결과를 요약해서 **카카오톡으로 알림**을 보내주는 LLM 에이전트입니다.

> "오늘 NC 다이노스 경기 있으면 나한테 카톡 좀 보내줄래?" 한 마디면 끝.

## 동작 방식

```
사용자 자연어 요청
      │
      ▼
┌─────────────────────┐
│  BaseballAgent      │  (agent.py)
│  OpenRouter LLM     │  ── tool calling 루프
└─────────────────────┘
      │ tool_call                    tool_call │
      ▼                                        ▼
get_nc_game_info()              send_kakao_message()
(nc_dinos_agent.py)            (send_kakao_message.py)
      │                                        │
      ▼                                        ▼
Selenium 크롤링                 카카오톡 "나에게 보내기" API
(네이버 스포츠 KBO 일정)          (talk/memo/default/send)
      │
      ▼
LLM 요약 (대진/시간/선발/장소)
```

1. `agent.py`의 `BaseballAgent`가 사용자 요청을 받아 OpenRouter LLM에 전달합니다.
2. LLM이 필요에 따라 두 개의 도구(tool)를 호출합니다.
   - **`get_nc_game_info`** — Selenium으로 네이버 스포츠 KBO 일정 페이지를 크롤링한 뒤, LLM이 NC 다이노스 경기 정보(경기 여부·대진·시간·선발·장소)를 요약합니다.
   - **`send_kakao_message`** — 요약 결과를 카카오톡 "나에게 보내기"로 전송합니다.
3. LLM이 더 이상 도구를 호출하지 않으면 최종 답변을 반환합니다.

## 프로젝트 구조

```
nc_game/
├── agent.py                      # 메인 에이전트 (LLM tool-calling 루프)
├── kakao_auth.py                 # 카카오 OAuth 토큰 발급 스크립트
├── skill_meta.json               # 도구(skill) 메타데이터 정의
├── my_skills/
│   ├── nc_dinos_agent.py         # KBO 일정 크롤링 + LLM 요약
│   └── send_kakao_message.py     # 카카오톡 메시지 전송
├── .env.secret                   # API 키 (git 추적 제외)
└── 카카오계정인증code받기.txt      # 카카오 인증 code 발급 URL 메모
```

## 사전 준비

### 1. 의존성 설치

```bash
pip install openai python-dotenv requests selenium beautifulsoup4
```

Selenium 크롤링에는 Chrome + ChromeDriver가 필요합니다.

### 2. 환경 변수 설정

프로젝트 루트에 `.env.secret` 파일을 만들고 OpenRouter API 키를 넣습니다. (이 파일은 `.gitignore`에 등록되어 있습니다.)

```
OPENROUTER_API_KEY=sk-or-v1-...
```

### 3. 카카오톡 토큰 발급

1. [카카오 개발자 콘솔](https://developers.kakao.com)에서 앱을 만들고 **REST API 키**와 **Redirect URI**를 확인합니다.
2. `카카오계정인증code받기.txt`의 인증 URL에 본인 값을 넣어 브라우저로 접속하고, 리다이렉트 URL에서 `code` 값을 얻습니다.
3. 발급받은 값을 환경 변수(`KAKAO_REST_API_KEY`, `KAKAO_AUTH_CODE`, `KAKAO_REDIRECT_URI`)로 설정한 뒤 `kakao_auth.py`를 실행하면 `my_skills/kakao_token.json`이 생성됩니다.

```bash
export KAKAO_REST_API_KEY=...      # 카카오 REST API 키
export KAKAO_AUTH_CODE=...         # 위 인증 URL로 발급받은 code
export KAKAO_REDIRECT_URI=https://localhost.com
python kakao_auth.py
```

> `kakao_token.json`에는 access/refresh 토큰이 담기므로 **절대 git에 커밋하지 마세요.** (`.gitignore`에 등록되어 있습니다.)

## 실행

```bash
python agent.py
```

## 사용 모델

- 일정 요약: `google/gemini-2.0-flash-001` (OpenRouter)
- 에이전트 오케스트레이션: `google/gemini-3-flash-preview` (OpenRouter)

## ⚠️ 보안 주의

- API 키와 카카오 토큰은 코드에 하드코딩하지 말고 `.env.secret` / `kakao_token.json`(git 제외)으로 분리합니다.
- 키가 노출되었다면 즉시 **OpenRouter 키 재발급**, **카카오 앱 키/토큰 폐기 및 재발급**을 진행하세요.
