FROM python:3.12-slim

LABEL maintainer="Irina Vetlugina <polutshe@mail.ru>"
LABEL version="11.2-bilingual"
LABEL description="CaseCompiler v11.2 Bilingual (RU + EN) Deterministic L7 Semantic Firewall"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    CASE_FILTER_HOST=0.0.0.0 \
    CASE_FILTER_PORT=8080 \
    CASE_FILTER_AUDIT_LOG=/var/log/case-filter/audit.jsonl

RUN groupadd -g 10001 casefilter && \
    useradd -u 10001 -g casefilter -s /bin/false -m casefilter && \
    mkdir -p /app /var/log/case-filter && \
    chown -R casefilter:casefilter /app /var/log/case-filter

WORKDIR /app

COPY --chown=casefilter:casefilter *.py *.md ./

USER casefilter

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health')" || exit 1

CMD ["python3", "server_v11_bilingual.py"]
