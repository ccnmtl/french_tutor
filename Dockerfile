# Official Python image, mirrored on the AWS public gallery:
#   https://gallery.ecr.aws/docker/library/python
#
# Pinned to 3.12, the same as novice and CI. Binary wheels (psycopg,
# cryptography) lag new Python releases, so minor bumps are ignored in
# .github/dependabot.yml and taken deliberately.
FROM public.ecr.aws/docker/library/python:3.12-slim-trixie

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PORT=8080

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

# .dockerignore keeps .env, data/ and local state out of this copy. That file
# is what stops a generated .env being baked into an image layer.
COPY . .

RUN chmod +x entrypoint.sh \
    && adduser --system --group --no-create-home app

USER app

EXPOSE 8080

# CMD rather than ENTRYPOINT so `docker run <image> <cmd>` can still run
# something else in the image.
CMD ["./entrypoint.sh"]
