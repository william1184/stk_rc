import sys
from unittest import TestCase
from unittest.mock import MagicMock, patch, Mock

from click.testing import CliRunner

FILE_CONTENT = "Hello World!"

EXECUTION_ID = "02HYRHKFPFAZK1FFF8HVKWYEDQ"
CONVERSATION_ID = "01JA1D0GG6N2KD348F5BRD1KYT"

FILE_NAME = "main.py"


class TestFileCommand(TestCase):
    _mock_read_file = None
    _runner = None
    _command = None
    _ctx = None

    def setUp(self):
        if "click.Path" in sys.modules:
            del sys.modules["click.Path"]
        self._mock_read_file = patch("stk_rc.utils.file_helper.read_file").start()

        from stk_rc.commands import file_command

        self._command = file_command.in_file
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
        del self._mock_read_file

        if "commands" in sys.modules:
            del sys.modules["commands"]

    def test_in_file__file_exists(self):
        self._mock_read_file.return_value = FILE_CONTENT
        self._ctx["stk_execution_service"].create.return_value = EXECUTION_ID
        self._ctx["stk_callback_service"].find.return_value = {
            "execution_id": EXECUTION_ID,
            "conversation_id": CONVERSATION_ID,
            "review": "review da LLM",
        }

        with self._runner.isolated_filesystem():
            with open(FILE_NAME, "w") as f:
                f.write(FILE_CONTENT)

            result = self._runner.invoke(
                cli=self._command,
                args=[FILE_NAME],
                obj=self._ctx,
            )

        self._mock_read_file.assert_called_once_with(
            file_path=FILE_NAME,
        )

        self._ctx["stk_execution_service"].create.assert_called_once_with(
            file_content=FILE_CONTENT
        )
        self._ctx["stk_callback_service"].find.assert_called_once_with(
            execution_id="02HYRHKFPFAZK1FFF8HVKWYEDQ"
        )

        self.assertEqual(result.exit_code, 0)

    def test_in_file__file_exists_and_is_empty(self):
        self._mock_read_file.return_value = ""

        with self._runner.isolated_filesystem():
            with open(FILE_NAME, "w") as f:
                f.write("")

            result = self._runner.invoke(
                self._command,
                [FILE_NAME],
                obj=self._ctx,
            )

        self._mock_read_file.assert_called_once_with(
            file_path=FILE_NAME,
        )

        self._ctx["stk_execution_service"].create.assert_not_called()
        self._ctx["stk_callback_service"].find.assert_not_called()

        self.assertIsNotNone(result.exception)
        self.assertIn("Aborted!", result.output)
        self.assertEqual(1, result.exit_code)

    def test_in_file__file_exists_and_is_blank_space(self):
        self._mock_read_file.return_value = " "

        with self._runner.isolated_filesystem():
            with open(FILE_NAME, "w") as f:
                f.write("Hello World!")

            result = self._runner.invoke(
                self._command,
                [FILE_NAME],
                obj=self._ctx,
            )

        self._mock_read_file.assert_called_once_with(
            file_path=FILE_NAME,
        )

        self._ctx["stk_execution_service"].create.assert_not_called()
        self._ctx["stk_callback_service"].find.assert_not_called()
        self.assertIsNotNone(result.exception)
        self.assertIn("Aborted!", result.output)
        self.assertEqual(1, result.exit_code)

    def test_in_file_file_no_exists(self):
        result = self._runner.invoke(
            self._command,
            ["file.txt"],
            obj=self._ctx,
        )

        self._mock_read_file.assert_not_called()
        self._ctx["stk_execution_service"].create.assert_not_called()
        self._ctx["stk_callback_service"].find.assert_not_called()
        self.assertEqual(result.exit_code, 2)
        self.assertIn(
            "Error: Invalid value for 'FILENAME': Path 'file.txt' does not exist.\n",
            str(result.output),
        )

    # Teste quando ocorre uma exceção genérica
    def test_in_file_generic_exception(self):
        # Simula uma exceção genérica
        self._mock_read_file.side_effect = Exception("Unexpected error")

        # Executa o comando
        with self._runner.isolated_filesystem():
            with open(FILE_NAME, "w") as f:
                f.write("Hello World!")

            result = self._runner.invoke(
                self._command,
                [FILE_NAME],
                obj=self._ctx,
            )
        self._ctx["stk_execution_service"].create.assert_not_called()
        self._ctx["stk_callback_service"].find.assert_not_called()
        self.assertIsNotNone(result.exception)
        self.assertIn("Aborted!", result.output)
        self.assertEqual(1, result.exit_code)
