import os
import sys
from unittest import TestCase
from unittest.mock import MagicMock, patch, Mock, call

from click.testing import CliRunner
from unit_tests.commands.test_file_command import EXECUTION_ID, CONVERSATION_ID

FOLDER_NAME = "my_folder"
FILE_NAME = "main.txt"


class TestFolderCommand(TestCase):
    _mock_find_all_files = None
    _runner = None
    _command = None
    _ctx = None

    def setUp(self):
        if "click.Path" in sys.modules:
            del sys.modules["click.Path"]
        self._mock_find_all_files = patch(
            "stk_rc.utils.file_helper.find_all_files"
        ).start()

        from stk_rc.commands import folder_command

        self._command = folder_command.in_folder
        self._runner = CliRunner()

        self._ctx = MagicMock()
        self._ctx = {
            "stk_callback_service": Mock(),
            "stk_execution_service": Mock(),
            "create_report": False,
        }

    def tearDown(self):
        patch.stopall()
        del self._ctx
        del self._command
        del self._runner
        del self._mock_find_all_files

        if "commands" in sys.modules:
            del sys.modules["commands"]

    def test__when__then___folder_exist_and_has_one_file(self):
        file_path = os.path.join(FOLDER_NAME, FILE_NAME)

        self._mock_find_all_files.return_value = [
            {
                "name": file_path,
                "content": "file content",
            }
        ]

        self._ctx["stk_execution_service"].create.return_value = EXECUTION_ID

        self._ctx["stk_callback_service"].find.return_value = {
            "execution_id": EXECUTION_ID,
            "conversation_id": CONVERSATION_ID,
            "review": "review da LLM",
        }

        with self._runner.isolated_filesystem():
            # Create a folder
            os.makedirs(FOLDER_NAME)

            # Create a file inside the folder

            with open(file_path, "w") as f:
                f.write("Hello World!")

            result = self._runner.invoke(
                self._command,
                [FOLDER_NAME],
                obj=self._ctx,
            )

        self._mock_find_all_files.assert_called_once_with(
            directory="my_folder",
            extension=".py",
            ignored_directories={
                "venv",
                ".git",
                "__pycache__",
                "pytest_cache",
                "tests",
            },
            ignored_files={"__init__.py", "manage.py", "setup.py"},
        )
        self._ctx["stk_execution_service"].create.assert_called_with(
            file_content="file content", conversation_id=""
        )
        self._ctx["stk_callback_service"].find.assert_called_with(
            execution_id="02HYRHKFPFAZK1FFF8HVKWYEDQ"
        )

        self.assertEqual(result.exit_code, 0)

    def test__when__folder_name_with_dot_and_backslash__then___folder_exist_and_has_one_file(self):
        folder_name = ".\\" + FOLDER_NAME
        file_path = os.path.join(folder_name, FILE_NAME)

        self._mock_find_all_files.return_value = [
            {
                "name": file_path,
                "content": "file content",
            }
        ]

        self._ctx["stk_execution_service"].create.return_value = EXECUTION_ID

        self._ctx["stk_callback_service"].find.return_value = {
            "execution_id": EXECUTION_ID,
            "conversation_id": CONVERSATION_ID,
            "review": "review da LLM",
        }

        with self._runner.isolated_filesystem():
            # Create a folder
            os.makedirs(folder_name)

            # Create a file inside the folder

            with open(file_path, "w") as f:
                f.write("Hello World!")

            result = self._runner.invoke(
                self._command,
                [folder_name],
                obj=self._ctx,
            )

        self._mock_find_all_files.assert_called_once_with(
            directory=folder_name,
            extension=".py",
            ignored_directories={
                "venv",
                ".git",
                "__pycache__",
                "pytest_cache",
                "tests",
            },
            ignored_files={"__init__.py", "manage.py", "setup.py"},
        )
        self._ctx["stk_execution_service"].create.assert_called_with(
            file_content="file content", conversation_id=""
        )
        self._ctx["stk_callback_service"].find.assert_called_with(
            execution_id="02HYRHKFPFAZK1FFF8HVKWYEDQ"
        )

        self.assertEqual(result.exit_code, 0)
    def test__when__folder_name_with_backslash__then___folder_exist_and_has_one_file(self):
        folder_name = "\\" + FOLDER_NAME
        file_path = os.path.join(folder_name, FILE_NAME)

        self._mock_find_all_files.return_value = [
            {
                "name": file_path,
                "content": "file content",
            }
        ]

        self._ctx["stk_execution_service"].create.return_value = EXECUTION_ID

        self._ctx["stk_callback_service"].find.return_value = {
            "execution_id": EXECUTION_ID,
            "conversation_id": CONVERSATION_ID,
            "review": "review da LLM",
        }

        with self._runner.isolated_filesystem():
            # Create a folder
            os.makedirs(FOLDER_NAME)

            # Create a file inside the folder

            with open(file_path, "w") as f:
                f.write("Hello World!")

            result = self._runner.invoke(
                self._command,
                [folder_name],
                obj=self._ctx,
            )

        self._mock_find_all_files.assert_called_once_with(
            directory=folder_name,
            extension=".py",
            ignored_directories={
                "venv",
                ".git",
                "__pycache__",
                "pytest_cache",
                "tests",
            },
            ignored_files={"__init__.py", "manage.py", "setup.py"},
        )
        self._ctx["stk_execution_service"].create.assert_called_with(
            file_content="file content", conversation_id=""
        )
        self._ctx["stk_callback_service"].find.assert_called_with(
            execution_id="02HYRHKFPFAZK1FFF8HVKWYEDQ"
        )

        self.assertEqual(result.exit_code, 0)

    def test__when__folder_name_with_dot_and_slash__then___folder_exist_and_has_one_file(self):
        folder_name = "./" + FOLDER_NAME
        file_path = os.path.join(folder_name, FILE_NAME)

        self._mock_find_all_files.return_value = [
            {
                "name": file_path,
                "content": "file content",
            }
        ]

        self._ctx["stk_execution_service"].create.return_value = EXECUTION_ID

        self._ctx["stk_callback_service"].find.return_value = {
            "execution_id": EXECUTION_ID,
            "conversation_id": CONVERSATION_ID,
            "review": "review da LLM",
        }

        with self._runner.isolated_filesystem():
            # Create a folder
            os.makedirs(FOLDER_NAME)

            # Create a file inside the folder

            with open(file_path, "w") as f:
                f.write("Hello World!")

            result = self._runner.invoke(
                self._command,
                [folder_name],
                obj=self._ctx,
            )

        self._mock_find_all_files.assert_called_once_with(
            directory="./my_folder",
            extension=".py",
            ignored_directories={
                "venv",
                ".git",
                "__pycache__",
                "pytest_cache",
                "tests",
            },
            ignored_files={"__init__.py", "manage.py", "setup.py"},
        )
        self._ctx["stk_execution_service"].create.assert_called_with(
            file_content="file content", conversation_id=""
        )
        self._ctx["stk_callback_service"].find.assert_called_with(
            execution_id="02HYRHKFPFAZK1FFF8HVKWYEDQ"
        )

        self.assertEqual(result.exit_code, 0)
    def test__when__folder_name_with_slash__then___folder_exist_and_has_one_file(self):
        folder_name = "/" + FOLDER_NAME
        file_path = os.path.join(folder_name, FILE_NAME)

        self._mock_find_all_files.return_value = [
            {
                "name": file_path,
                "content": "file content",
            }
        ]

        self._ctx["stk_execution_service"].create.return_value = EXECUTION_ID

        self._ctx["stk_callback_service"].find.return_value = {
            "execution_id": EXECUTION_ID,
            "conversation_id": CONVERSATION_ID,
            "review": "review da LLM",
        }

        with self._runner.isolated_filesystem():
            # Create a folder
            os.makedirs(FOLDER_NAME)

            # Create a file inside the folder

            with open(file_path, "w") as f:
                f.write("Hello World!")

            result = self._runner.invoke(
                self._command,
                [folder_name],
                obj=self._ctx,
            )

        self._mock_find_all_files.assert_called_once_with(
            directory=folder_name,
            extension=".py",
            ignored_directories={
                "venv",
                ".git",
                "__pycache__",
                "pytest_cache",
                "tests",
            },
            ignored_files={"__init__.py", "manage.py", "setup.py"},
        )
        self._ctx["stk_execution_service"].create.assert_called_with(
            file_content="file content", conversation_id=""
        )
        self._ctx["stk_callback_service"].find.assert_called_with(
            execution_id="02HYRHKFPFAZK1FFF8HVKWYEDQ"
        )

        self.assertEqual(result.exit_code, 0)

    def test__when__folder_name_empty__then___folder_exist_and_has_one_file(self):
        folder_name = ""
        file_path = os.path.join(folder_name, FILE_NAME)

        self._mock_find_all_files.return_value = [
            {
                "name": file_path,
                "content": "file content",
            }
        ]

        self._ctx["stk_execution_service"].create.return_value = EXECUTION_ID

        self._ctx["stk_callback_service"].find.return_value = {
            "execution_id": EXECUTION_ID,
            "conversation_id": CONVERSATION_ID,
            "review": "review da LLM",
        }

        with self._runner.isolated_filesystem():
            # Create a file inside the folder

            with open(file_path, "w") as f:
                f.write("Hello World!")

            result = self._runner.invoke(
                self._command,
                [],
                obj=self._ctx,
            )

        self._mock_find_all_files.assert_called_once_with(
            directory=".",
            extension=".py",
            ignored_directories={
                "venv",
                ".git",
                "__pycache__",
                "pytest_cache",
                "tests",
            },
            ignored_files={"__init__.py", "manage.py", "setup.py"},
        )
        self._ctx["stk_execution_service"].create.assert_called_with(
            file_content="file content", conversation_id=""
        )
        self._ctx["stk_callback_service"].find.assert_called_with(
            execution_id="02HYRHKFPFAZK1FFF8HVKWYEDQ"
        )

        self.assertEqual(result.exit_code, 0)

    def test__when__then___folder_exist_and_has_two_files(self):
        file_path = os.path.join(FOLDER_NAME, FILE_NAME)

        self._mock_find_all_files.return_value = [
            {
                "name": file_path,
                "content": "file content",
            },
            {
                "name": file_path + "_2",
                "content": "file content 2",
            },
        ]

        self._ctx["stk_execution_service"].create.side_effect = [EXECUTION_ID, "id2"]

        self._ctx["stk_callback_service"].find.side_effect = [
            {
                "execution_id": EXECUTION_ID,
                "conversation_id": CONVERSATION_ID,
                "review": "review da LLM",
            },
            {
                "execution_id": "id2",
                "conversation_id": CONVERSATION_ID,
                "review": "review da LLM 2",
            },
        ]

        with self._runner.isolated_filesystem():
            # Create a folder
            os.makedirs(FOLDER_NAME)

            # Create a file inside the folder

            with open(file_path, "w") as f:
                f.write("Hello World!")

            result = self._runner.invoke(
                self._command,
                [FOLDER_NAME],
                obj=self._ctx,
            )

        self._mock_find_all_files.assert_called_once_with(
            directory="my_folder",
            extension=".py",
            ignored_directories={
                "venv",
                ".git",
                "__pycache__",
                "pytest_cache",
                "tests",
            },
            ignored_files={"__init__.py", "manage.py", "setup.py"},
        )

        self._ctx["stk_execution_service"].create.assert_has_calls(
            [
                call(file_content="file content", conversation_id=""),
                call(file_content="file content 2", conversation_id=""),
            ]
        )
        self._ctx["stk_callback_service"].find.assert_has_calls(
            [call(execution_id="02HYRHKFPFAZK1FFF8HVKWYEDQ"), call(execution_id="id2")]
        )

        self.assertEqual(result.exit_code, 0)

    def test__when__then___folder_exists_and_is_empty(self):
        self._mock_find_all_files.return_value = []

        with self._runner.isolated_filesystem():
            # Create a folder
            os.makedirs(FOLDER_NAME)

            result = self._runner.invoke(
                self._command,
                [FOLDER_NAME],
                obj=self._ctx,
            )

        self._mock_find_all_files.assert_called_once_with(
            directory="my_folder",
            extension=".py",
            ignored_directories={
                "venv",
                "pytest_cache",
                "tests",
                "__pycache__",
                ".git",
            },
            ignored_files={"manage.py", "__init__.py", "setup.py"},
        )

        self._ctx["stk_execution_service"].create.assert_not_called()
        self._ctx["stk_callback_service"].find.assert_not_called()
        self.assertIsNotNone(result.exception)
        self.assertIn("Aborted!", result.output)
        self.assertEqual(1, result.exit_code)

    def test__when__then__folder_no_exists(self):
        result = self._runner.invoke(
            self._command,
            [FOLDER_NAME + "_not_exists"],
            obj=self._ctx,
        )

        self._mock_find_all_files.assert_not_called()
        self._ctx["stk_execution_service"].create.assert_not_called()
        self._ctx["stk_callback_service"].find.assert_not_called()
        self.assertEqual(result.exit_code, 2)
        self.assertIn(
            "Error: Invalid value for '[DIRECTORY]': Path 'my_folder_not_exists' does not exist.",
            str(result.output),
        )

    def test__when__find_all_files_throws_exception__then__generic_exception(self):
        # Simula uma exceção genérica
        file_path = os.path.join(FOLDER_NAME, FILE_NAME)

        self._mock_find_all_files.side_effect = Exception("Unexpected error")

        # Executa o comando
        with self._runner.isolated_filesystem():
            # Create a folder
            os.makedirs(FOLDER_NAME)

            with open(file_path, "w") as f:
                f.write("Hello World!")

            result = self._runner.invoke(
                self._command,
                [FOLDER_NAME],
                obj=self._ctx,
            )

        self._mock_find_all_files.assert_called_once_with(
            directory="my_folder",
            extension=".py",
            ignored_directories={
                "venv",
                "pytest_cache",
                "tests",
                "__pycache__",
                ".git",
            },
            ignored_files={"manage.py", "__init__.py", "setup.py"},
        )

        self._ctx["stk_execution_service"].create.assert_not_called()
        self._ctx["stk_callback_service"].find.assert_not_called()
        self.assertIsNotNone(result.exception)
        self.assertIn("Aborted!", result.output)
        self.assertEqual(1, result.exit_code)

    def test__when__execution_create_throws_exception__then__generic_exception(self):
        # Simula uma exceção genérica
        file_path = os.path.join(FOLDER_NAME, FILE_NAME)

        self._mock_find_all_files.return_value = [
            {
                "name": file_path,
                "content": "file content",
            }
        ]

        self._ctx["stk_execution_service"].create.side_effect = Exception(
            "Unexpected error"
        )

        # Executa o comando
        with self._runner.isolated_filesystem():
            # Create a folder
            os.makedirs(FOLDER_NAME)

            with open(file_path, "w") as f:
                f.write("Hello World!")

            result = self._runner.invoke(
                self._command,
                [FOLDER_NAME],
                obj=self._ctx,
            )

        self._mock_find_all_files.assert_called_once_with(
            directory="my_folder",
            extension=".py",
            ignored_directories={
                "venv",
                "pytest_cache",
                "tests",
                "__pycache__",
                ".git",
            },
            ignored_files={"manage.py", "__init__.py", "setup.py"},
        )

        self._ctx["stk_execution_service"].create.assert_called_once()
        self._ctx["stk_callback_service"].find.assert_not_called()
        self.assertIsNotNone(result.exception)
        self.assertIn("Aborted!", result.output)
        self.assertEqual(1, result.exit_code)

    def test__when__callback_find_throws_exception__then__generic_exception(self):
        # Simula uma exceção genérica
        file_path = os.path.join(FOLDER_NAME, FILE_NAME)

        self._mock_find_all_files.return_value = [
            {
                "name": file_path,
                "content": "file content",
            }
        ]

        self._ctx["stk_execution_service"].create.return_value = EXECUTION_ID

        self._ctx["stk_callback_service"].find.side_effect = Exception(
            "Unexpected error"
        )

        # Executa o comando
        with self._runner.isolated_filesystem():
            # Create a folder
            os.makedirs(FOLDER_NAME)

            with open(file_path, "w") as f:
                f.write("Hello World!")

            result = self._runner.invoke(
                self._command,
                [FOLDER_NAME],
                obj=self._ctx,
            )

        self._mock_find_all_files.assert_called_once_with(
            directory="my_folder",
            extension=".py",
            ignored_directories={
                "venv",
                "pytest_cache",
                "tests",
                "__pycache__",
                ".git",
            },
            ignored_files={"manage.py", "__init__.py", "setup.py"},
        )

        self._ctx["stk_execution_service"].create.assert_called_once()
        self._ctx["stk_callback_service"].find.assert_called_once()
        self.assertIsNotNone(result.exception)
        self.assertIn("Aborted!", result.output)
        self.assertEqual(1, result.exit_code)
