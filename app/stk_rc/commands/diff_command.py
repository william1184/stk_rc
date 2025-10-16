import logging
from typing import Dict

import click
from click import BadParameter, Abort, BaseCommand
from git import InvalidGitRepositoryError

from stk_rc.utils.constants import (
    EXIT_SUCCESS,
    APPLICATION_NAME,
)
from stk_rc.utils.file_helper import create_file_and_directory
from stk_rc.utils.git_helper import find_all_changed_code

logger = logging.getLogger(APPLICATION_NAME)


@click.command(name="in_diff", short_help="Send the changes for reviewing.")
@click.option(
    "--base-branch",
    type=click.STRING,
    default="main",
    help="The Branch that should be the base for diff",
    metavar="<string>",
)
@click.option(
    "--compare-branch",
    type=click.STRING,
    default="develop",
    help="The Branch should be compared to base for diff",
    metavar="<string>",
)
@click.option(
    "--ignored-directories",
    type=click.STRING,
    multiple=True,
    help="List of directories to ignore",
)
@click.option(
    "--ignored-files",
    type=click.STRING,
    multiple=True,
    help="List of files to ignore",
)
@click.option(
    "--extension",
    type=click.STRING,
    help="File extension to be reviewed",
    metavar="<string>",
)
@click.argument("directory", type=click.Path(exists=True, dir_okay=True), default=".")
@click.pass_context
def in_diff(
        ctx,
        base_branch,
        compare_branch,
        ignored_directories,
        ignored_files,
        extension,
        directory,
) -> BaseCommand:
    click.echo(
        f"Processing diff base_branch: {base_branch} and compare_branch: {compare_branch}"
    )

    ignored_files_set = set(ignored_files)
    ignored_directories_set = set(ignored_directories)

    try:
        changes = find_all_changed_code(
            repository_path=directory,
            base=base_branch,
            compare=compare_branch,
            extension=extension,
            ignored_directories=ignored_directories_set,
            ignored_files=ignored_files_set,
        )

        if len(changes) == 0:
            raise BadParameter(
                message="The compare branch has no changes!",
                param_hint="--compare-branch",
            )

        content_unified = ""
        for change in changes:
            content_unified = content_unified.join(
                change["content"],
            )

        file = {"name": "all_content", "content": content_unified}

        execution_id: str = ctx.obj["stk_execution_service"].create(
            file_content=file["content"]
        )

        click.echo("Processing LLM Response")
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

        return EXIT_SUCCESS
    except BadParameter:
        raise
    except InvalidGitRepositoryError as e:
        raise BadParameter(
            message="Current repository is not a git repository!",
            param_hint="directory",
        )
    except Exception as e:
        logger.exception("DIFF_COMMAND_ERROR")
        raise Abort("Something get wrong!") from e


__all__ = ["in_diff"]
