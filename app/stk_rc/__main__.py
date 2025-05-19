import sys

from stk_rc.cli import cli


def stk_rc():
    return cli(obj={})


if __name__ == "__main__":
    sys.exit(stk_rc())
