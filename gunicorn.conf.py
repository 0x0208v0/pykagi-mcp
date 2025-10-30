# https://docs.gunicorn.org/en/latest/settings.html#settings

workers = 1

# https://www.uvicorn.org/deployment/#gunicorn
worker_class = 'uvicorn.workers.UvicornWorker'

worker_connections = 1024

max_requests = 200

max_requests_jitter = 20

timeout = 10

graceful_timeout = 1

loglevel = 'info'
errorlog = '-'
accesslog = '-'
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s"'
capture_output = True


# gunicorn -c gunicorn.conf.py -b '0.0.0.0:8867' -b '[::]:8867' pykagi_mcp.app:app

# gunicorn -c gunicorn.conf.py -b '0.0.0.0:8867' pykagi_mcp.app:app

# gunicorn -c gunicorn.conf.py -b '[::]:8867' pykagi_mcp.app:app
