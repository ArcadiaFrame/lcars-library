# LCARS Library for the homelab: the Library app plus the Python tools that
# build its index. The records are NOT baked in: docker-compose.yml mounts this
# repo read-only, and the index is rebuilt from it on start and whenever a
# record changes. See app/README.md ("Docker").

# ---- build the SvelteKit app ----
FROM node:22-bookworm-slim AS app
WORKDIR /app
COPY app/package.json app/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY app/ ./
COPY design/tokens.css /design/tokens.css
RUN npm run build

# ---- runtime: Python (index build) + Node (server) ----
FROM python:3.12-slim
COPY --from=app /usr/local/bin/node /usr/local/bin/node
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt && rm /tmp/requirements.txt \
 && useradd --create-home --uid 1000 lcars \
 && mkdir -p /data && chown lcars /data
WORKDIR /app
COPY --from=app /app/build ./build
COPY --from=app /app/package.json ./package.json
COPY docker/entrypoint.sh /entrypoint.sh
ENV NODE_ENV=production \
    NODE_NO_WARNINGS=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    LCARS_ROOT=/library \
    LIBRARY_DB=/data/library.sqlite \
    PORT=3000 \
    HOST=0.0.0.0 \
    BUILD_INDEX=1 \
    REINDEX_SECONDS=60
USER lcars
EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s \
  CMD node -e "fetch('http://127.0.0.1:'+process.env.PORT+'/').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"
ENTRYPOINT ["/bin/sh", "/entrypoint.sh"]
