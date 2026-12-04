FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 TZ=Europe/Minsk
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY dopamine_bot ./dopamine_bot
COPY config.json faq.json ./
RUN python -m dopamine_bot.main --check
ENV DB_PATH=/app/state/dopamine.db HTTP_HOST=0.0.0.0 HTTP_PORT=8819
RUN useradd -m bot && mkdir -p /app/state && chown bot /app/state
USER bot
EXPOSE 8819
CMD ["python", "-m", "dopamine_bot.main"]
