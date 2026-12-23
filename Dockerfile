# Official Python image, mirrored on the AWS public gallery:
#   https://gallery.ecr.aws/docker/library/python


FROM public.ecr.aws/docker/library/python:3.15-slim-trixie

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PORT=8080

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

RUN chmod +x entrypoint.sh \
    && adduser --system --group --no-create-home app \
    && install -d -o app -g app flask_session

USER app

EXPOSE 8080

CMD ["./entrypoint.sh"]
