ARG BUILD_FROM=ghcr.io/hassio-addons/base:15.0.1
FROM $BUILD_FROM

RUN apk add --no-cache python3 py3-numpy novnc bash

# VERWIJDER eventuele oude links en maak de juiste aan
RUN rm -rf /usr/share/novnc/index.html && \
    ln -s /usr/share/novnc/vnc.html /usr/share/novnc/index.html

COPY run.sh /
RUN chmod a+x /run.sh

CMD [ "/run.sh" ]
