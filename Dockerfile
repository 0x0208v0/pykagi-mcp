FROM python:3.13-alpine AS builder

WORKDIR /opt
COPY ./pykagi_mcp /opt/pykagi_mcp
COPY ./pyproject.toml /opt
RUN python -m pip install --upgrade build && python -m build


FROM python:3.13-alpine

ENV TZ=Asia/Shanghai

WORKDIR /opt/pykagi_mcp
COPY --from=builder /opt/dist /opt/pykagi_mcp/dist
RUN  apk add git && python -m pip install --no-cache-dir /opt/pykagi_mcp/dist/*.whl && rm -rf /opt/pykagi_mcp/dist

COPY ./supervisor.conf /opt/pykagi_mcp
COPY ./gunicorn.conf.py /opt/pykagi_mcp

EXPOSE 8866

CMD ["supervisord", "-c", "supervisor.conf", "-n"]
