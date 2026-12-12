# Sandbox for the execution oracle: one MCP server per container, run under strace.
# Node 22 (TS/JS servers) + Python 3 (Python servers and the harness) + strace + git.
# v0.2: esbuild (one bundle per TS/JS server, so coverage offsets match the text that runs),
# tsx (fallback runner), build tools for native modules.
FROM node:22-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends \
        python3 python3-venv python3-pip python3-dev build-essential strace git sqlite3 ca-certificates \
    && rm -rf /var/lib/apt/lists/*
RUN npm install -g esbuild@0.24.0 tsx@4.19.2 && corepack enable
# the harness's own environment (MCP client, coverage), kept apart from the server's
RUN python3 -m venv /opt/harness && /opt/harness/bin/pip install --no-cache-dir "mcp==1.9.4" "pydantic==2.11.7" "coverage==7.6.1" "hypothesis==6.112.0" "uv==0.4.30"
COPY harness.py /opt/harness/harness.py
WORKDIR /app
