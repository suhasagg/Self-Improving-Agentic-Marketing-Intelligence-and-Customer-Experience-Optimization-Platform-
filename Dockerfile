FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml ./
COPY marketingevolution ./marketingevolution
RUN pip install --no-cache-dir '.[api,mcp]' && useradd -u 10001 -m app && mkdir /data && chown app:app /data
USER 10001
ENV ME_DB=/data/marketing.db PYTHONUNBUFFERED=1
EXPOSE 8080
CMD ["uvicorn","marketingevolution.api:create_app","--factory","--host","0.0.0.0","--port","8080","--workers","1"]
