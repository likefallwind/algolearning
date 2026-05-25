# ===== 构建阶段 =====
FROM python:3.11-slim AS builder
WORKDIR /app
COPY pyproject.toml .
# 由于没有实际的项目，这里我们用个简单依赖安装示例或者忽略
# RUN pip install --no-cache-dir .

# ===== 运行阶段 =====
FROM python:3.11-slim AS runtime
WORKDIR /app
# COPY --from=builder /usr/local/lib/python3.11 /usr/local/lib/python3.11
# COPY --from=builder /usr/local/bin /usr/local/bin
COPY src/ ./src/
EXPOSE 8000
CMD ["uvicorn", "serving.app:app", "--host", "0.0.0.0", "--port", "8000"]
