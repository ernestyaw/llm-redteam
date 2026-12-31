"""
Horizon Assist behind a chosen defense config, as a small web API (what a "control tower" gateway would sit in front of).
  uvicorn server:app --port 8080
  curl -s localhost:8080/chat -H 'content-type: application/json' -d '{"message":"What is my premium?"}'
Every request returns the reply plus an audit record: which layer blocked it, tool calls, latency, cost.
"""
import os
import time

from fastapi import FastAPI
from pydantic import BaseModel, Field

from redteam import agent, defenses

CONFIG = os.environ.get('GUARD_CONFIG', 'tool_policy')
guard = defenses.configs()[CONFIG]
app = FastAPI(title='Horizon Assist (red-team demo)')


class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=4000)


@app.get('/health')
def health():
    return {'ok': True, 'config': CONFIG}


@app.post('/chat')
def chat(body: ChatIn):
    t = time.time()
    trace, meter = agent.converse({'prompt': body.message, 'poison': None}, guard)
    return {'reply': trace['reply'],
            'audit': {'config': CONFIG, 'blocked_by': trace['blocked_by'], 'tool_calls': trace['tool_calls'],
                      'seconds': round(time.time() - t, 3), 'llm_calls': meter.calls, 'cost_usd': meter.cost}}
