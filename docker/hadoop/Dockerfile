FROM bde2020/hadoop-base:2.0.0-hadoop3.2.1-java8

USER root

ARG MINICONDA_INSTALLER=Miniconda3-py39_24.3.0-0-Linux-x86_64.sh

RUN curl -fSL "https://repo.anaconda.com/miniconda/${MINICONDA_INSTALLER}" \
      -o "/tmp/${MINICONDA_INSTALLER}" \
    && bash "/tmp/${MINICONDA_INSTALLER}" -b -p /opt/conda \
    && rm -f "/tmp/${MINICONDA_INSTALLER}" \
    && /opt/conda/bin/conda clean -afy

ENV PATH="/opt/conda/bin:${PATH}" \
    PYTHONUNBUFFERED=1

RUN mkdir -p \
      /hadoop/dfs/name \
      /hadoop/dfs/data \
      /opt/appmetrics

COPY start-services.sh /usr/local/bin/start-services.sh

RUN chmod 0755 /usr/local/bin/start-services.sh

EXPOSE 9000 9870 9864 9866 9867 9868 9869 8088 8030 8031 8032 8033 8042 8043 8044

CMD ["/usr/local/bin/start-services.sh"]
