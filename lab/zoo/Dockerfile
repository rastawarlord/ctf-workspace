# theZoo (official ytisf/theZoo) in an isolated container. Samples stay as encrypted zips inside the image layer.
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git p7zip-full file binutils && rm -rf /var/lib/apt/lists/*
RUN git clone --depth 1 https://github.com/ytisf/theZoo /opt/theZoo \
 && pip install --no-cache-dir -r /opt/theZoo/requirements.txt
WORKDIR /opt/theZoo
CMD ["sleep","infinity"]
