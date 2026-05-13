FROM stereolabs/zed:4.2-devel-jetson-jp6.1.0

WORKDIR /project

COPY ./requirements.txt .

RUN pip install --upgrade pip && \
    pip install -r requirements.txt && \
    pip install --force-reinstall opencv-python-headless==4.9.0.80

RUN apt-get update && \
    apt-get install --yes libgl1-mesa-glx
COPY . .


ENTRYPOINT [ "sh", "-c", "uvicorn --host 0.0.0.0 --port 8000 main:app"]