from prometheus_client import Counter, Histogram
import time

http_requests_total = Counter("http_requests_total", "Total HTTP requests")
http_request_duration_seconds = Histogram("http_request_duration_seconds", "HTTP request duration")
db_query_duration_seconds = Histogram("db_query_duration_seconds", "DB query duration")

START_TIME = time.time()

def uptime():
    return time.time() - START_TIME
