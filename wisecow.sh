#!/usr/bin/env bash

SRVPORT=4499
RSPFILE=response

rm -f "$RSPFILE"
mkfifo "$RSPFILE"

handleRequest() {
    local line
    local body

    IFS= read -r line || return

    # Read all HTTP request headers
    while IFS= read -r line; do
        line="${line%$'\r'}"
        [[ -z "$line" ]] && break
    done

    # Generate Wisecow response
    body="<pre>$(fortune | cowsay)</pre>"

    # Send a properly formatted HTTP response
    {
        printf 'HTTP/1.1 200 OK\r\n'
        printf 'Content-Type: text/html; charset=UTF-8\r\n'
        printf 'Content-Length: %s\r\n' "$(printf '%s' "$body" | wc -c)"
        printf 'Connection: close\r\n'
        printf '\r\n'
        printf '%s' "$body"
    } > "$RSPFILE"
}

prerequisites() {
    command -v cowsay >/dev/null 2>&1 &&
    command -v fortune >/dev/null 2>&1 &&
    command -v nc >/dev/null 2>&1 || {
        echo "Install prerequisites."
        exit 1
    }
}

main() {
    prerequisites
    echo "Wisdom served on port=$SRVPORT..."

    while true; do
        cat "$RSPFILE" | nc -lN "$SRVPORT" | handleRequest
        sleep 0.01
    done
}

main
