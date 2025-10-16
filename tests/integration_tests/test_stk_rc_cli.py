import multiprocessing
import os
import shutil
import subprocess
import sys
import time
import unittest
from unittest import TestCase

from flask import Flask, jsonify

from tests.mock.mock_util import read_json_file, read_file

current_file = __file__
current_directory = os.path.dirname(os.path.abspath(current_file))
root_directory = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(current_file)))
)
os.chdir(root_directory)


def run_command(command, check=True):
    result = subprocess.run(command, shell=True, check=check)
    return result.returncode


def run_mock_server():
    app = Flask(__name__)

    @app.route("/zup/oidc/oauth/token", methods=["POST"])
    def token():
        arquivo = read_json_file(["response", "stk_token_service", "success.json"])
        print(arquivo)
        return jsonify(arquivo)

    @app.route(
        "/v1/quick-commands/create-execution/code-review-python-ptbr", methods=["POST"]
    )
    def execution():
        arquivo = read_file(["response", "stk_execution_service", "success.json"])
        print(arquivo)
        return jsonify(arquivo)

    @app.route(
        "/v1/quick-commands/callback/01HYRHKFPFAZK1FFF8HVKWYEDN", methods=["POST"]
    )
    def callback():
        arquivo = read_json_file(["response", "stk_callback_service", "success_complete.json"])
        print(arquivo)
        return jsonify(arquivo)

    app.run(port=3001)


class TestCliTests(TestCase):
    _active_command = ""
    _dist_dir = ""
    _venv_dir = ""
    _server = None

    @classmethod
    def setUpClass(cls):
        # Build the project
        print("Building the projectapp.stk_rc..")
        if run_command("poetry build"):
            print("Build failed", file=sys.stderr)
            sys.exit(1)

        # Create a virtual environment
        print("Creating a virtual environmentapp.stk_rc..")
        cls._venv_dir = f"{current_directory}/venv"
        if run_command(f"python -m venv {cls._venv_dir}"):
            print("Failed to create virtual environment", file=sys.stderr)
            raise EnvironmentError("environment create fail")

        # Activate the virtual environment
        if os.name == "nt":  # Windows
            activate_script = os.path.join(
                current_directory, "venv", "Scripts", "activate.bat"
            )
            cls._active_command = f"{activate_script}"
        else:  # Unix-like
            activate_script = os.path.join(current_directory, "venv", "bin", "activate")
            cls._active_command = f"source {activate_script}"

        # Install the built package
        print("Installing the packageapp.stk_rc..")
        cls._dist_dir = os.path.join(root_directory, "dist")
        wheel_file = [f for f in os.listdir(cls._dist_dir) if f.endswith(".whl")][0]
        if run_command(
                f"{cls._active_command} && pip install {os.path.join(cls._dist_dir, wheel_file)} "
                "--force-reinstall --no-cache-dir"
        ):
            print("Failed to install the package", file=sys.stderr)
            sys.exit(1)

    @classmethod
    def tearDownClass(cls):

        print("Removing directory venvapp.stk_rc..")
        shutil.rmtree(cls._venv_dir)
        print("Removed directory venvapp.stk_rc..")

        print("Removing directory distapp.stk_rc..")
        shutil.rmtree(cls._dist_dir)
        print("Removed directory distapp.stk_rc..")
        #
        # if cls._server:
        #     cls._server.terminate()
        #     cls._server.join()

    def test_cli_version(self):
        result = subprocess.run(
            [
                f"{self._active_command}",
                "&&",
                "python",
                "-m",
                "stk_rc",
                "--version",
            ],
            capture_output=True,
            text=True,
        )
        print(result.stdout)
        print(result.stderr)
        self.assertIn("stk_rc, version 0.0.3\n", result.stdout)

    def test_cli_help(self):
        result = subprocess.run(
            [
                f"{self._active_command}",
                "&&",
                "python",
                "-m",
                "stk_rc",
                "--help",
            ],
            capture_output=True,
            text=True,
        )

        print(result.stderr)

        self.assertIn(
            "python -m stk_rc [OPTIONS] COMMAND [ARGS]app.stk_rc..",
            result.stdout,
        )

    # def test_when_default_command__call_in_file(self):
    #     result = subprocess.run(
    #         [
    #             f"{self._active_command}",
    #             "&&",
    #             "python",
    #             "-m",
    #             "stk_rc",
    #             "--host-stk-ai"
    #             "http://localhost:3001",
    #             "--host-token-stk-ai",
    #             "http://localhost:3001",
    #             "--quick-command-id",
    #             "code-review-python-ptbr",
    #             "--client-id",
    #             "123",
    #             "--client-secret",
    #             "assa",
    #             f"{current_directory}/files/test_dir/main.py",
    #         ],
    #         capture_output=True,
    #         text=True,
    #     )
    #
    #     print(result.stdout)
    #
    #     self.assertIn(
    #         "Report file created on",
    #         result.stdout,
    #     )
    #
    # def test_cli_in_file_with_report_when_default_command(self):
    #     result = subprocess.run(
    #         [
    #             f"{self._active_command}",
    #             "&&",
    #             "python",
    #             "-m",
    #             "stk_rc",
    #             "--host-stk-ai",
    #             "http://localhost:3001",
    #             "--host-token-stk-ai",
    #             "http://localhost:3001",
    #             "--quick-command-id",
    #             "code-review-python-ptbr",
    #             "--client-id",
    #             "123",
    #             "--client-secret",
    #             "assa",
    #             "--create_report",
    #         ],
    #         capture_output=True,
    #         text=True,
    #     )
    #
    #     print(result.stderr)
    #     print(result.stdout)
    #
    #     self.assertIn(
    #         "Report file created on",
    #         result.stdout,
    #     )

    def test_cli_in_folder_command(self):
        # self._server = multiprocessing.Process(target=run_mock_server)
        # self._server.start()
        # time.sleep(1)  # Aguarda o servidor subir

        result = subprocess.run(
            [
                f"{self._active_command}",
                "&&",
                "python",
                "-m",
                "stk_rc",
                "--host-stk-ai",
                "http://localhost:3001",
                "--host-token-stk-ai",
                "http://localhost:3001",
                "--quick-command-id",
                "code-review-python-ptbr",
                "--client-id",
                "123",
                "--client-secret",
                "assa",
                "in_folder",
                f"{current_directory}/../../app/stk_rc/commands",
            ],
            capture_output=True,
            text=True,
        )

        print(result.stdout)
        print(result.stderr)

        self.assertIn(
            "Report file created on report/",
            result.stdout,
        )

    def test_cli_in_folder_command_current(self):
        # self._server = multiprocessing.Process(target=run_mock_server)
        # self._server.start()
        # time.sleep(1)  # Aguarda o servidor subir

        result = subprocess.run(
            [
                f"{self._active_command}",
                "&&",
                "python",
                "-m",
                "stk_rc",
                "--host-stk-ai",
                "http://localhost:3001",
                "--host-token-stk-ai",
                "http://localhost:3001",
                "--quick-command-id",
                "code-review-python-ptbr",
                "--client-id",
                "123",
                "--client-secret",
                "assa",
                "in_folder",
                f".",
            ],
            capture_output=True,
            text=True,
        )

        print(result.stdout)
        print(result.stderr)

        self.assertIn(
            "Report file created on report/",
            result.stdout,
        )

    def test_cli_in_file_command(self):
        result = subprocess.run(
            [
                f"{self._active_command}",
                "&&",
                "python",
                "-m",
                "stk_rc",
                "--host-stk-ai",
                "http://localhost:3001",
                "--host-token-stk-ai",
                "http://localhost:3001",
                "--quick-command-id",
                "code-review-python-ptbr",
                "--client-id",
                "123",
                "--client-secret",
                "assa",
                "in_file",
                f"{current_directory}/../../app/stk_rc/commands/diff_command.py",
            ],
            capture_output=True,
            text=True,
        )

        print(result.stdout)

        self.assertIn(
            "Report file created on report/",
            result.stdout,
        )

    def test_cli_in_diff_command(self):
        result = subprocess.run(
            [
                f"{self._active_command}",
                "&&",
                "python",
                "-m",
                "stk_rc",
                "--host-stk-ai",
                "http://localhost:3001",
                "--host-token-stk-ai",
                "http://localhost:3001",
                "--quick-command-id",
                "code-review-python-ptbr",
                "--client-id",
                "123",
                "--client-secret",
                "assa",
                "in_diff",
                f"{current_directory}/files/test_changes",
            ],
            capture_output=True,
            text=True,
        )

        print(result.stderr)

        self.assertIn(
            "Processing diff base_branch: main and compare_branch: develop",
            result.stdout,
        )

        self.assertIn(
            "Points found:",
            result.stdout,
        )

    def test_cli_in_diff_command__with_branch_release(self):
        result = subprocess.run(
            [
                f"{self._active_command}",
                "&&",
                "python",
                "-m",
                "stk_rc",
                "--host-stk-ai",
                "http://localhost:3001",
                "--host-token-stk-ai",
                "http://localhost:3001",
                "--quick-command-id",
                "code-review-python-ptbr",
                "--client-id",
                "123",
                "--client-secret",
                "assa",
                "in_diff",
                "--compare-branch",
                "release",
                f"{current_directory}/files/test_changes",
            ],
            capture_output=True,
            text=True,
        )

        print(result.stderr)

        self.assertIn(
            "Processing diff base_branch: main and compare_branch: release",
            result.stdout,
        )
        self.assertIn(
            "Points found:",
            result.stdout,
        )


if __name__ == "__main__":
    unittest.main()
