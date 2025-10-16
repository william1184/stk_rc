import sys
from unittest import TestCase
from unittest.mock import MagicMock, patch, Mock

from click.testing import CliRunner
from git import InvalidGitRepositoryError

DIFF_CONTENT = "diff content"

EXECUTION_ID = "02HYRHKFPFAZK1FFF8HVKWYEDQ"

FILE_NAME = "main.py"


class TestDiffCommand(TestCase):
    _mock_find_all_changed_code = None
    _runner = None
    _command = None
    _ctx = None

    def setUp(self):
        self._mock_find_all_changed_code = patch(
            "stk_rc.utils.git_helper.find_all_changed_code"
        ).start()
        from stk_rc.commands import diff_command

        self._command = diff_command.in_diff
        self._runner = CliRunner()

        self._ctx = MagicMock()
        self._ctx = {
            "stk_execution_service": Mock(),
            "stk_callback_service": Mock(),
            "create_report": False,
        }

    def tearDown(self):
        patch.stopall()
        del self._ctx
        del self._command
        del self._runner
        del self._mock_find_all_changed_code

        to_del = []
        for module in sys.modules:
            if "stk_rc" in module:
                to_del.append(module)

    def test_in_diff_with_changes(self):
        self._mock_find_all_changed_code.return_value = [
            {"name": "file1", "content": DIFF_CONTENT}
        ]
        self._ctx["stk_execution_service"].create.return_value = EXECUTION_ID
        self._ctx["stk_callback_service"].find.return_value = {
            "execution_id": EXECUTION_ID,
            "conversation_id": EXECUTION_ID,
            "review": "review da LLM",
        }

        result = self._runner.invoke(
            self._command,
            [
                "--base-branch",
                "main",
                "--compare-branch",
                "develop",
                ".",
            ],
            obj=self._ctx,
        )

        self._mock_find_all_changed_code.assert_called_once_with(
            repository_path=".",
            base="main",
            compare="develop",
            extension=None,
            ignored_directories=set(),
            ignored_files=set(),
        )

        self._ctx["stk_execution_service"].create.assert_called_once_with(
            file_content=DIFF_CONTENT
        )
        self._ctx["stk_callback_service"].find.assert_called_once_with(
            execution_id=EXECUTION_ID
        )

        self.assertEqual(result.exit_code, 0)

    def test_in_diff_no_changes(self):
        self._mock_find_all_changed_code.return_value = []

        result = self._runner.invoke(
            self._command,
            ["--base-branch", "main", "--compare-branch", "develop", "."],
            obj=self._ctx,
        )

        self._mock_find_all_changed_code.assert_called_once_with(
            repository_path=".",
            base="main",
            compare="develop",
            extension=None,
            ignored_directories=set(),
            ignored_files=set(),
        )

        self._ctx["stk_execution_service"].create.assert_not_called()
        self._ctx["stk_callback_service"].find.assert_not_called()
        self.assertIsNotNone(result.exception)
        self.assertIn(
            "Invalid value for --compare-branch: The compare branch has no changes!",
            result.output,
        )
        self.assertEqual(2, result.exit_code)

    def test_in_diff_invalid_git_repo(self):
        self._mock_find_all_changed_code.side_effect = InvalidGitRepositoryError()

        result = self._runner.invoke(
            self._command,
            ["--base-branch", "main", "--compare-branch", "develop", "."],
            obj=self._ctx,
        )

        self._ctx["stk_execution_service"].create.assert_not_called()
        self._ctx["stk_callback_service"].find.assert_not_called()
        self.assertIsNotNone(result.exception)
        self.assertIn("Current repository is not a git repository!", result.output)
        self.assertEqual(2, result.exit_code)

    # Teste quando ocorre uma exceção genérica
    def test_in_diff_generic_exception(self):
        # Simula uma exceção genérica
        self._mock_find_all_changed_code.side_effect = Exception("Unexpected error")

        # Executa o comando
        result = self._runner.invoke(
            self._command,
            ["--base-branch", "main", "--compare-branch", "develop", "."],
            obj=self._ctx,
        )

        self._ctx["stk_execution_service"].create.assert_not_called()
        self._ctx["stk_callback_service"].find.assert_not_called()
        self.assertIsNotNone(result.exception)
        self.assertIn("Aborted!", result.output)
        self.assertEqual(1, result.exit_code)
