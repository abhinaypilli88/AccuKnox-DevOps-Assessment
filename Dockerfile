FROM debian:bookworm-slim

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    python3 \
    cowsay \
    fortune-mod \
    fortunes-min \
    && rm -rf /var/lib/apt/lists/*

ENV PATH="/usr/games:${PATH}"

WORKDIR /app

COPY server.py .

EXPOSE 4499

CMD ["python3", "-u", "server.py"]
