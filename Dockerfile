FROM node:22-bookworm-slim AS web
WORKDIR /web
COPY frontend/package*.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/index.html frontend/tsconfig.json frontend/vite.config.js ./
COPY frontend/public/ public/
COPY frontend/src/ src/
RUN npm run build && mkdir dist/swagger && \
    cp node_modules/swagger-ui-dist/swagger-ui-bundle.js \
       node_modules/swagger-ui-dist/swagger-ui.css \
       node_modules/swagger-ui-dist/favicon-32x32.png \
       node_modules/swagger-ui-dist/LICENSE node_modules/swagger-ui-dist/NOTICE \
       node_modules/swagger-ui-dist/swagger-ui-bundle.js.LICENSE.txt dist/swagger/

FROM python:3.13-slim-bookworm
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY backend/requirements.txt backend/
RUN python -m pip install --no-cache-dir -r backend/requirements.txt
COPY backend/scripts/ backend/scripts/
COPY data/raw/ data/raw/
COPY --from=web /web/dist/ frontend/dist/
USER 10001:10001
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "api:app", "--app-dir", "backend/scripts", "--host", "0.0.0.0", "--port", "8000"]

