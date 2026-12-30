FROM alpine:3.23
RUN apk upgrade --no-cache && apk add --no-cache nginx git python3 py3-markdown py3-pygments tini ca-certificates \
 && adduser -D -u 1000 site && mkdir /data /messages /reglages && chown site /data /messages /reglages && chmod 700 /messages
COPY . /app
RUN chmod 755 /app/demarrer.sh
USER site
VOLUME /data
EXPOSE 8080
ENTRYPOINT ["/sbin/tini", "--", "/app/demarrer.sh"]
CMD ["web"]
