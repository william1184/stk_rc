import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Dict

import click
from click import Abort, BadParameter, BaseCommand

from stk_rc.utils.constants import (
    DEFAULT_IGNORED_DIRECTORIES,
    DEFAULT_IGNORED_FILES,
    EXIT_SUCCESS,
    DEFAULT_EXTENSION,
    APPLICATION_NAME,
    TEMP_PATH,
)
from stk_rc.utils.file_helper import (
    find_all_files,
    create_file_and_directory,
    merge_tmp_files,
)

logger = logging.getLogger(APPLICATION_NAME)


@click.command(name="in_folder", short_help="Send all files on dir for reviewing.")
@click.argument("directory", type=click.Path(exists=True, dir_okay=True), default=".")
@click.option(
    "--ignored-directories",
    type=click.STRING,
    multiple=True,
    default=DEFAULT_IGNORED_DIRECTORIES,
    help="List of directories to ignore",
)
@click.option(
    "--ignored-files",
    type=click.STRING,
    multiple=True,
    default=DEFAULT_IGNORED_FILES,
    help="List of files to ignore",
)
@click.option(
    "--extension",
    type=click.STRING,
    default=DEFAULT_EXTENSION,
    help="File extension to be reviewed",
    metavar="<string>",
)
@click.pass_context
def in_folder(
        ctx,
        directory,
        ignored_directories,
        ignored_files,
        extension,
) -> BaseCommand:
    try:
        ignored_files_set = set(ignored_files)
        ignored_directories_set = set(ignored_directories)

        if "py" in extension:
            ignored_files_set.update(DEFAULT_IGNORED_FILES)
            ignored_directories_set.update(DEFAULT_IGNORED_DIRECTORIES)

        click.echo(f"Searching files in_folder: {directory}")
        click.echo(f"Filters:")
        click.echo(f"   ignored_directories: {ignored_directories}")
        click.echo(f"   ignored_files: {extension}")

        files = find_all_files(
            directory=directory,
            extension=extension,
            ignored_directories=ignored_directories_set,
            ignored_files=ignored_files_set,
        )

        files_len = len(files)

        click.echo(f"Number of files found in_folder: {files_len}")
        if files_len == 0:
            raise BadParameter(
                message="The directory is empty!",
                param_hint="directory",
            )

        results = []
        try:

            conversation_id = ""
            results.append(
                _process_review(ctx=ctx, conversation_id=conversation_id, file=files[0])
            )
            if files_len > 1:
                remaining_files = files[1:]

                with click.progressbar(
                        length=len(remaining_files),
                        label="Processing LLM Responses",
                        show_percent=True
                ) as bar:
                    with ThreadPoolExecutor() as executor:
                        future_to_file = {
                            executor.submit(
                                _process_review, ctx, conversation_id, file
                            ): file
                            for file in remaining_files
                        }

                        for future in as_completed(future_to_file):
                            result = future.result()
                            results.append(result)
                            bar.update(1, result)

        except Exception:
            logger.exception("Multithreading error")
            raise
        finally:
            logger.debug("Review execution ended!")

        content = merge_tmp_files(TEMP_PATH)

        if ctx.obj["create_report"]:
            click.echo("Generating report file!")
            repo_path = create_file_and_directory(
                directory=ctx.obj["report_directory"],
                file_name=ctx.obj["report_filename"],
                content=content,
            )

            click.echo(f"Report file created on {repo_path}")
        else:
            click.echo(content)

        logger.info(msg=f"Processed {len(files)} files!")

        click.echo()

        return EXIT_SUCCESS
    except Abort:
        logger.exception("FOLDER IS EMPTY")
        raise

    except Exception as e:
        logger.exception("FOLDER_COMMAND_ERROR")
        raise Abort("Something get wrong!") from e


def _process_review(ctx, conversation_id, file: Dict) -> Dict:
    execution_id: str = ctx.obj["stk_execution_service"].create(
        file_content=file["content"], conversation_id=conversation_id
    )

    callback_response: Dict = ctx.obj["stk_callback_service"].find(
        execution_id=execution_id
    )

    if conversation_id is None:
        conversation_id = callback_response["conversation_id"]

    response_tmp_file_path = _store_temp_review(
        execution_id=execution_id,
        file_name=file["name"],
        llm_review=callback_response["review"],
    )

    return {
        "file_name": file["name"],
        "execution_id": execution_id,
        "conversation_id": conversation_id,
        "response_tmp_file_path": response_tmp_file_path,
    }


def _store_temp_review(execution_id: str, file_name: str, llm_review: str):
    tmp_file_name = f"{Path(file_name).name}_{execution_id}"
    return create_file_and_directory(TEMP_PATH, tmp_file_name, llm_review)


__all__ = ["in_folder"]
