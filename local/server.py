import multiprocessing

from flask import Flask, jsonify

from tests.files.mock_util import read_json_file


def run_mock_server():
    app = Flask(__name__)

    @app.route("/zup/oidc/oauth/token", methods=["POST"])
    def token():
        arquivo = read_json_file("response/stk_token_service/success.json")
        print(arquivo)
        return jsonify(arquivo)

    @app.route(
        "/v1/quick-commands/create-execution/code-review-python-ptbr", methods=["POST"]
    )
    def execution():
        arquivo = read_json_file("response/stk_execution_service/success.json")
        print(arquivo)
        return jsonify(arquivo)

    @app.route(
        "/v1/quick-commands/callback/01HYRHKFPFAZK1FFF8HVKWYEDN", methods=["GET"]
    )
    def callback():
        arquivo = read_json_file("response/stk_callback_service/success_complete.json")
        print(arquivo)
        return jsonify(arquivo)

    app.run(port=3001)

if __name__ == '__main__':
    _server = multiprocessing.Process(target=run_mock_server)
    _server.start()
