# Quarantined remediation build, authorized 2026-12-01. No application runs.
FROM docker.io/library/eclipse-temurin@sha256:c07bb82e004a166b5d3d63b84ad70e2e822f228505e2e0c0b8dfdc2890d22f13
COPY zlib-1.4-r0.apk zlib.sha256 /tmp/edgepulse-zlib/
# The native APK installer verifies the upstream signature with the base's
# trusted Alpine keys. No --allow-untrusted, repository refresh or network.
RUN set -eu; \
    cd /tmp/edgepulse-zlib; \
    sha256sum -c zlib.sha256; \
    apk add --no-network --no-cache --upgrade ./zlib-1.4-r0.apk; \
    apk info --exists 'zlib=1.4-r0'; \
    rm -f /tmp/edgepulse-zlib/zlib-1.4-r0.apk /tmp/edgepulse-zlib/zlib.sha256
