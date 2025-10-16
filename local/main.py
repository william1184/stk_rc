import os

from app.stk_rc.cli import cli

if __name__ == '__main__':

    ## precisa ter executado server.py

    os.environ['STK_RC_HOST'] = 'http://localhost:3001'
    os.environ['STK_RC_HOST_TOKEN'] = 'http://localhost:3001'
    os.environ['STK_RC_CLIENT_SECRET'] = 'SECRET'
    os.environ['STK_RC_CLIENT_ID'] = 'TOKEN'
    cli(obj={})