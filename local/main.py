import multiprocessing
import os

from cli import cli
from local.server import run_mock_server

if __name__ == '__main__':
    _server = multiprocessing.Process(target=run_mock_server)
    _server.start()
    os.environ['STK_RC_HOST'] = 'http://localhost:3001'
    os.environ['STK_RC_HOST_TOKEN'] = 'http://localhost:3001'
    os.environ['STK_RC_CLIENT_SECRET'] = 'SECRET'
    os.environ['STK_RC_CLIENT_ID'] = 'TOKEN'
    cli(obj={})