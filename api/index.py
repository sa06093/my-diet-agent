from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import anthropic
import os

app = FastAPI()

# 1. CORS 미들웨어 추가: 프론트엔드의 접근을 허용합니다.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Vercel 환경 변수에서 Claude API 키를 가져옵니다.
client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

class FridgeData(BaseModel):
    ingredients: str

@app.post("/api/generate")
def generate_diet(data: FridgeData):
    # 2. 전문적인 영양사 페르소나 부여 및 유산균 복용 고려
    system_prompt = """당신은 8년 차 웨이트 트레이닝 경력자를 전담하는 최고 수준의 스포츠 영양사입니다. 
    사용자가 입력한 복잡한 조건(목표, 활동량, 알레르기 등)을 완벽히 반영하여 레시피와 주간 식단을 구성해주세요.
    아침 식단이 포함될 경우, 매일 아침 섭취하는 10억 CFU 유산균의 장내 생존율과 효능을 극대화할 수 있도록 식전/식후 섭취 가이드라인도 팁으로 명시해 주세요."""
    
    response = client.messages.create(
        model="claude-3-5-sonnet-20240620",
        max_tokens=2500, # 주간 식단 플랜 출력을 위해 최대 토큰 수를 넉넉하게 늘렸습니다.
        system=system_prompt,
        messages=[
            {"role": "user", "content": data.ingredients} # JS에서 만든 완벽한 프롬프트를 그대로 전달받습니다.
        ]
    )
    
    return {"diet_plan": response.content[0].text}