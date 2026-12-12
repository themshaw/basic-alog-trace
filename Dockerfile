FROM docker:29.10.1-cli@sha256:4e60c31615e83523afbb59773b25d055c0da9edcd5f80a4c6a6eebad49de1a25
WORKDIR /app
ENV HOME=/tmp DOCKER_HOST=unix:///var/run/docker.sock DOCKER_CONFIG=/tmp/docker-config
COPY --chmod=0555 bin/linux/algo-lab /usr/local/bin/algo-lab
COPY LICENSE LICENSING.md THIRD_PARTY_NOTICES.md /app/
COPY LICENSES/ /app/LICENSES/
COPY web/dist/ /app/web/dist/
COPY content/problems/ /app/content/problems/
RUN chmod -R a+rX /app
USER 501:20
EXPOSE 4317
HEALTHCHECK --interval=15s --timeout=5s --start-period=10s --retries=3 \
  CMD wget -q -O - http://127.0.0.1:4317/api/health | grep -q '"docker":true' || exit 1
ENTRYPOINT ["/usr/local/bin/algo-lab"]
CMD ["-container", "-addr", "0.0.0.0:4317", "-root", "/app", "-db", "/app/data/algo-lab.db"]
