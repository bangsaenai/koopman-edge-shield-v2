FROM public.ecr.aws/docker/library/python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY engine/ ./engine/
COPY calibration/ ./calibration/
COPY matrices/ ./matrices/
COPY sandbox/ ./sandbox/
COPY tests/ ./tests/

CMD ["sh", "-c", "pytest -p no:cacheprovider tests/test_parity.py -v && python sandbox/demo_runner.py"]