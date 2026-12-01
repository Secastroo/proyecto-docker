FROM python:3.12-slim
WORKDIR /notebooks
RUN pip install --no-cache-dir jupyterlab psycopg2-binary pandas
EXPOSE 8888
CMD jupyter lab --ip=0.0.0.0 --port=8888 --no-browser --allow-root --ServerApp.token="${JUPYTER_TOKEN}" --notebook-dir=/notebooks
