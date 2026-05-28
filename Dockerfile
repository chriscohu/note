# ── Stage 1: base image ──────────────────────────────────────────────────────
FROM python:3.12-slim AS base

# 設定工作目錄
WORKDIR /app

# 安裝系統依賴（slim 版本缺少的常用套件）
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# ── Stage 2: 安裝 Python 依賴 ─────────────────────────────────────────────────
FROM base AS dependencies

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# ── Stage 3: 最終執行映像 ──────────────────────────────────────────────────────
FROM dependencies AS runtime

# 複製應用程式原始碼
COPY src/ ./src/

# 設定環境變數
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    FLASK_APP=src/app.py \
    FLASK_ENV=production

# 建立非 root 使用者以提升安全性
RUN addgroup --system appgroup && adduser --system --ingroup appgroup appuser
USER appuser

# 對外開放 Flask 所使用的 port
EXPOSE 19191

# 啟動指令：使用 Gunicorn 做為正式環境 WSGI 伺服器
# 若尚未安裝 gunicorn，可改回 Flask 內建伺服器（見下方備註）
CMD ["python", "-m", "flask", "run", "--host=0.0.0.0", "--port=19191"]

# ── 備用啟動方式（使用 Gunicorn，建議正式環境） ────────────────────────────────
# 先在 requirements.txt 加入 gunicorn，再解除下方註解：
# CMD ["gunicorn", "--bind", "0.0.0.0:19191", "--workers", "2", "src.app:app"]
