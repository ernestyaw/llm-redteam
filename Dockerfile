# Small image without the local classifier (torch is large). GUARD_CONFIG: baseline, hardened_prompt, llm_self_check,
# tool_policy. Pass OPENROUTER_API_KEY at deploy time (Cloud Run: --set-secrets), never bake it into the image.
FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir "openai>=3.77" fastapi uvicorn[standard] pydantic
COPY redteam ./redteam
COPY server.py .
ENV GUARD_CONFIG=tool_policy PORT=8080
CMD exec uvicorn server:app --host 0.0.0.0 --port ${PORT}
