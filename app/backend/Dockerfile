FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
# Usuario sin privilegios (CM-6 / AC-6): el contenedor NO corre como root
RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin apiuser
USER 10001
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8080/health')"
CMD ["gunicorn", "-b", "0.0.0.0:8080", "-w", "2", "app:app"]
