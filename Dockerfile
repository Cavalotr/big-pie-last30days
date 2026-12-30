FROM python:3.12-slim

ARG LAST30DAYS_GIT_REF=main
ENV LAST30DAYS_HOME=/opt/last30days-skill \
    LAST30DAYS_PYTHON=/usr/local/bin/python \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    git curl ca-certificates gnupg build-essential \
    && mkdir -p /etc/apt/keyrings \
    && curl -fsSL https://deb.nodesource.com/gpgkey/nodesource-repo.gpg.key | gpg --dearmor -o /etc/apt/keyrings/nodesource.gpg \
    && echo "deb [signed-by=/etc/apt/keyrings/nodesource.gpg] https://deb.nodesource.com/node_22.x nodistro main" > /etc/apt/sources.list.d/nodesource.list \
    && apt-get update && apt-get install -y --no-install-recommends nodejs \
    && rm -rf /var/lib/apt/lists/*

RUN git clone https://github.com/mvanhorn/last30days-skill.git "$LAST30DAYS_HOME" \
    && cd "$LAST30DAYS_HOME" \
    && git checkout "$LAST30DAYS_GIT_REF"

WORKDIR /app
COPY server/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY server/main.py ./main.py

EXPOSE 8000
CMD ["python", "main.py"]
