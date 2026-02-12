ARG BUILD_FROM=ghcr.io/hassio-addons/base:15.0.1
FROM $BUILD_FROM

RUN apk add --no-cache python3

COPY app.py /
RUN chmod a+x /app.py

CMD [ "python3", "/app.py" ]
