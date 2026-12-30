FROM python:3.12-slim
RUN apt-get update && apt-get upgrade -y && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/* \
 && pip install --no-cache-dir aiohttp "qrcode>=7.4" "mutagen>=1.46" && pip uninstall -y pip \
 && useradd -u 1000 -m site && mkdir /reglages && chown site /reglages
COPY . /app
USER site
EXPOSE 8090
CMD ["python", "-u", "/app/salle.py"]
