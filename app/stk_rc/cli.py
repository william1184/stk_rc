from __future__ import annotations

import importlib.metadata
import logging
import os
import sys
from typing import Any

import click
from click import pass_context

from stk_rc.commands import diff_command, folder_command, file_command
from stk_rc.utils.constants import (
    APPLICATION_NAME,
    DEFAULT_REPORT_FILENAME,
    DEFAULT_REPORT_DIRECTORY,
)

CONTEXT_SETTINGS = dict(token_normalize_func=lambda x: x.lower())

logger = logging.getLogger(APPLICATION_NAME)


def configure_logger(debug: bool):
    logging_level = logging.DEBUG if debug else logging.INFO
    if "LOG_LEVEL" in os.environ:
        logging_level = logging.getLevelNamesMapping().get(
            os.environ["LOG_LEVEL"].upper(), logging_level
        )
    logger.setLevel(logging_level)
    if logging.DEBUG != logging_level:
        sys.tracebacklimit = 0


def get_version():
    try:
        return importlib.metadata.version(APPLICATION_NAME)
    except Exception:
        return "0.0.0"


def common_auth_stk_options(function):
    function = click.option(
        "--https-proxy",
        type=click.STRING,
        envvar="HTTPS_PROXY",
        help="HTTPS proxy for requests.",
        metavar="<string>",
    )(function)

    function = click.option(
        "--http-proxy",
        type=click.STRING,
        envvar="HTTP_PROXY",
        help="HTTP proxy for requests.",
        metavar="<string>",
    )(function)

    function = click.option(
        "--retry-timeout",
        type=click.STRING,
        envvar="STK_RC_RETRY_TIMEOUT",
        default="10",
        help="Wait time in seconds between response checks.",
        metavar="<int>",
    )(function)

    function = click.option(
        "--retry-max-attempts",
        type=click.STRING,
        envvar="STK_RC_MAX_ATTEMPTS",
        default="10",
        help="Number of retries to wait for the callback",
        metavar="<int>",
    )(function)

    function = click.option(
        "--realm",
        type=click.STRING,
        envvar="STK_RC_REALM",
        default="zup",
        help="Domain where the token will be generated.",
        metavar="<string>",
    )(function)

    function = click.option(
        "--host-stk-ai",
        type=click.STRING,
        envvar="STK_RC_HOST",
        default="https://genai-code-buddy-api.stackspot.com",
        help="Host of the stk ai api.",
        metavar="<string>",
    )(function)

    function = click.option(
        "--host-token-stk-ai",
        type=click.STRING,
        envvar="STK_RC_HOST_TOKEN",
        default="https://idm.stackspot.com",
        help="Host of the token api.",
        metavar="<string>",
    )(function)

    function = click.option(
        "--client-secret",
        type=click.STRING,
        envvar="STK_RC_CLIENT_SECRET",
        help="Client secret generated on the StackSpot AI platform",
        required=True,
        metavar="<string>",
    )(function)

    function = click.option(
        "--client-id",
        type=click.STRING,
        envvar="STK_RC_CLIENT_ID",
        help="Client ID generated on the StackSpot AI platform",
        required=True,
        metavar="<string>",
    )(function)

    function = click.option(
        "--quick-command-id",
        type=click.STRING,
        envvar="STK_RC_ID_QUICK_COMMAND",
        help="Remote quick command identifier on the STK AI portal",
        required=True,
        metavar="<string>",
    )(function)

    return function


@click.group(invoke_without_command=False)
@common_auth_stk_options
@click.version_option(get_version(), prog_name=APPLICATION_NAME)
@click.option("--debug/--no-debug", default=False)
@click.option(
    "--create_report/--no-create_report",
    type=click.BOOL,
    default=True,
    help="Should create a report? Default: True",
)
@click.option(
    "--report-filename",
    type=click.STRING,
    default=DEFAULT_REPORT_FILENAME,
    help="Report file name",
    metavar="<string>",
)
@click.option(
    "--report-directory",
    type=click.STRING,
    default=DEFAULT_REPORT_DIRECTORY,
    help="Directory where the report will be saved",
    metavar="<string>",
)
@pass_context
def cli(
        ctx,
        quick_command_id,
        client_id,
        client_secret,
        host_stk_ai,
        host_token_stk_ai,
        realm,
        retry_max_attempts,
        retry_timeout,
        http_proxy,
        https_proxy,
        debug,
        create_report,
        report_filename,
        report_directory,
) -> Any:
    from stk_rc.services.stk_token_service import StkTokenService
    from stk_rc.services.stk_execution_service import StkExecutionService
    from stk_rc.services.stk_callback_service import StkCallbackService

    ctx.ensure_object(dict)

    configure_logger(debug=debug)

    from stk_rc.config import EnvConfig

    click.echo(f"Quick command id: {quick_command_id}")
    click.echo(f"Realm: {realm}")

    logger.debug(
        "Loading config ...",
        extra={
            "properties": {
                "client_id",
                client_id[:4],
                "client_secret",
                client_secret[:4],
                "host_stk_ai",
                host_stk_ai,
                "host_token_stk_ai",
                host_token_stk_ai,
                "retry_timeout",
                retry_timeout,
                "retry_max_attempts",
                retry_max_attempts,
                "http_proxy",
                http_proxy,
                "https_proxy",
                https_proxy,
            }
        },
    )

    ctx.obj["config"] = EnvConfig(args=ctx.params)
    ctx.obj["create_report"] = create_report
    ctx.obj["report_filename"] = report_filename
    ctx.obj["report_directory"] = report_directory

    stk_token_service = StkTokenService(env_config=ctx.obj["config"])

    stk_execution_service = StkExecutionService(
        env_config=ctx.obj["config"], stk_token_service=stk_token_service
    )

    stk_callback_service = StkCallbackService(
        env_config=ctx.obj["config"], stk_token_service=stk_token_service
    )

    ctx.obj["stk_execution_service"] = stk_execution_service
    ctx.obj["stk_callback_service"] = stk_callback_service


cli.add_command(diff_command.in_diff)
cli.add_command(file_command.in_file)
cli.add_command(folder_command.in_folder)
