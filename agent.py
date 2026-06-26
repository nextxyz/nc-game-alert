import os
from dotenv import load_dotenv
import openai
import json
from datetime import datetime

# .env.secret 파일에서 환경 변수를 로드합니다.
load_dotenv(".env.secret")

# 1. 아까 만든 Skill 함수들을 가져옵니다 (이미 정의되어 있다고 가정)

from my_skills.nc_dinos_agent import get_nc_game_info
from my_skills.send_kakao_message import send_kakao_message

class BaseballAgent:
    def __init__(self, api_key=None):
        # 인자로 전달된 api_key가 없으면 환경 변수에서 가져옵니다.
        self.api_key = api_key or os.getenv("OPENROUTER_API_KEY")
        self.client = openai.OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=self.api_key,
        )
        # 에이전트가 가진 도구(Skill) 목록 정의 (Meta 데이터)
        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": "get_nc_game_info",
                    "description": "오늘은 2026-04-09일이야. 오늘의 NC 다이노스 야구 경기 일정 및 정보를 불러 옵니다.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "target_date": {"type": "string", "description": "날짜(형식예시 : 2026-04-09)"}
                        }
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "send_kakao_message",
                    "description": "메세지를 카카오톡으로 전송합니다.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "text": {"type": "string", "description": "카카오톡으로 전송할 text"}
                        }
                    }
                }
            }

        ]

    def run(self, user_prompt):
        # 대화 기록을 관리할 리스트 (여기에 도구 실행 결과가 계속 쌓여야 함)
        messages = [{"role": "user", "content": user_prompt}]
        
        while True:  # LLM이 최종 답변을 줄 때까지 반복 (Loop)
            response = self.client.chat.completions.create(
                model="google/gemini-3-flash-preview",
                messages=messages,
                tools=self.tools,
                tool_choice="auto"
            )
            
            message = response.choices[0].message
            messages.append(message) # LLM의 답변(또는 도구 호출 요청)을 기록에 추가
            
            # 도구 호출 요청이 없다면? -> 최종 답변 완료이므로 루프 탈출
            if not message.tool_calls:
                return message.content

            # 도구 호출 요청이 있다면 처리
            for tool_call in message.tool_calls:
                function_name = tool_call.function.name
                # LLM이 추출한 인자값 (json string -> dict)
                args = json.loads(tool_call.function.arguments)
                
                print(f"🛠️ [도구 실행] {function_name}({args})")
                
                if function_name == "get_nc_game_info":
                    # 크롤링 및 요약 결과 가져오기
                    result = get_nc_game_info(args.get('target_date', '2026-04-09'))
                    
                elif function_name == "send_kakao_message":
                    # 앞선 결과를 text 인자로 전달받아 카톡 전송
                    success = send_kakao_message(args.get('text'))
                    result = "카카오톡 전송 성공" if success else "전송 실패"

                # 도구 실행 결과를 기록에 추가 (LLM이 다음 행동을 결정할 근거가 됨)
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": function_name,
                    "content": result
                })
                # 이 루프가 다시 while문 처음으로 돌아가서 LLM에게 전달됨

# --- 에이전트 가동 ---
agent = BaseballAgent()
answer = agent.run("오늘 NC 다이노스 경기 있으면 나한테 카톡 좀 보내줄래?")
print(f"🤖 에이전트 최종 답변: {answer}")