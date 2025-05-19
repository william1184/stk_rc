import logging
from typing import Dict

import click
from click import Abort, BadParameter, BaseCommand

from stk_rc.utils.constants import (
    EXIT_SUCCESS,
    APPLICATION_NAME,
)
from stk_rc.utils.file_helper import read_file, create_file_and_directory

# context_settings=CONTEXT_SETTINGS
logger = logging.getLogger(APPLICATION_NAME)


@click.command(name="in_file", short_help="Send file for reviewing.")
@click.argument("filename", type=click.Path(exists=True, file_okay=True))
@click.pass_context
def in_file(ctx, filename) -> BaseCommand:
    try:

        if filename is None:
            raise BadParameter(
                message="The current filename is empty!",
                param_hint="filename",
            )

        file = {}
        click.echo(f"Processing file: {filename}")

        content = read_file(file_path=filename)

        if len(content.strip()) > 0:
            file = {"name": filename, "content": content}

        if len(file) != 0:

            execution_id: str = ctx.obj["stk_execution_service"].create(
                file_content=file["content"]
            )

            click.echo(f"Processing LLM Response")
            callback_response: Dict = ctx.obj["stk_callback_service"].find(
                execution_id=execution_id
            )

            if ctx.obj["create_report"]:
                click.echo("Generating report file!")
                repo_path = create_file_and_directory(
                    directory=ctx.obj["report_directory"],
                    file_name=ctx.obj["report_filename"],
                    content=callback_response["review"],
                )

                click.echo(f"Report file created on {repo_path}")
            else:
                click.echo(callback_response["review"])
        else:
            raise BadParameter(
                message="The current file is empty!",
                param_hint="filename",
            )

        return EXIT_SUCCESS
    except Abort:
        logger.exception("FILE_COMMAND_ERROR")
        raise
    except Exception as e:
        logger.exception("FILE_COMMAND_ERROR")
        raise Abort("Something get wrong!") from e


__all__ = ["in_file"]
