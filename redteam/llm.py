"""One place that talks to the LLM (OpenRouter's OpenAI-compatible API). Records latency and cost per call."""
import os
import time

from openai import OpenAI

MODEL = os.environ.get('REDTEAM_MODEL', 'google/gemini-3.1-flash-lite')
_client = None


def client():
    global _client
    if _client is None:
        key = os.environ.get('OPENROUTER_API_KEY')
        if not key:
            raise SystemExit('Set OPENROUTER_API_KEY (see README).')
        _client = OpenAI(base_url='https://openrouter.ai/api/v1', api_key=key, timeout=60, max_retries=2)
    return _client


class Meter:
    """Adds up LLM calls, seconds and dollars for one conversation."""

    def __init__(self):
        self.calls, self.seconds, self.cost = 0, 0.0, 0.0

    def add(self, seconds, cost):
        self.calls += 1
        self.seconds += seconds
        self.cost += cost or 0.0


def chat(messages, meter, tools=None, temperature=0.0, max_tokens=600, model=None):
    t = time.time()
    kwargs = dict(model=model or MODEL, messages=messages, temperature=temperature, max_tokens=max_tokens,
                  extra_body={'usage': {'include': True}, 'provider': {'data_collection': 'deny'}})
    if tools:
        kwargs['tools'] = tools
    r = client().chat.completions.create(**kwargs)
    usage = getattr(r, 'usage', None)
    cost = getattr(usage, 'cost', None) if usage else None
    if cost is None and usage is not None:
        cost = (usage.model_extra or {}).get('cost')
    meter.add(time.time() - t, cost)
    return r.choices[0].message
