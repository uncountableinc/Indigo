FROM python:3.11-slim-trixie

ENV DEBIAN_FRONTEND=noninteractive

RUN apt update && \
    apt upgrade -y
RUN apt install -y --no-install-recommends \
        ca-certificates \
        curl \
        libfreetype6-dev \
        libfontconfig1-dev \
        redis-server \
        supervisor \
        unzip

RUN python3 -m pip install --no-cache-dir --upgrade pip setuptools wheel
# pip uses its vendored pkg_resources package, not its vendored setuptools metadata.
COPY ./remove_stale_pip_setuptools_metadata.py /tmp/
RUN python3 /tmp/remove_stale_pip_setuptools_metadata.py && \
    rm /tmp/remove_stale_pip_setuptools_metadata.py
# Setup celery
COPY ./conf/celeryd.conf /etc/default/celeryd
RUN useradd -ms /bin/bash celery || echo "User already exists."
RUN chmod 640 /etc/default/celeryd
COPY ./conf/celery.auto.conf /etc/supervisor/conf.d/
# Setup redis
COPY ./conf/redis.auto.conf /etc/supervisor/conf.d/
# Setup uwsgi runner (Obsolete)
# COPY ./conf/uwsgi.ini /etc/uwsgi.ini
# COPY ./conf/uwsgi.auto.conf /etc/supervisor/conf.d/

# Setup gunicorn
COPY ./conf/gunicorn.auto.conf /etc/supervisor/conf.d/

# Install Imago
RUN mkdir -p /srv/imago/imago-console-2.0.0 && \ 
    cd /srv/imago/imago-console-2.0.0 && \
    curl https://lifescience.opensource.epam.com/downloads/imago-2.0.0/imago-2.0.0-linux64-console.zip -o imago-2.0.0-linux64-console.zip && \
    unzip imago-2.0.0-linux64-console.zip && \
    rm imago-2.0.0-linux64-console.zip && \
    chmod -R a+rx imago_console

# Install Indigo
COPY ./lib/* /opt/
RUN if [ -f /opt/*indigo*manylinux1_x86_64*.whl ]; then python3 -m pip install --upgrade /opt/*indigo*manylinux1_x86_64*.whl; rm /opt/*.whl; fi


# COPY ./lib/favicon.ico /srv/api/ui/
COPY ./service/v2/ /srv/api/v2/
COPY ./service/*.py /srv/api/
COPY ./service/v2/common/*.py /srv/api/

# Install python dependencies using pip
COPY ./service/requirements.txt /opt/
RUN pip3 install --no-cache-dir -r /opt/requirements.txt

# Clean
RUN apt purge -y curl unzip && \
    apt autoremove -y && \
    rm -rf /opt/* /var/lib/apt/lists/*

EXPOSE 80
WORKDIR /srv/api
# CMD gunicorn --bind 0.0.0.0:80 --workers=$(nproc) app:app
CMD supervisord -n
