import unittest
from unittest import TestCase
from unittest.mock import Mock, PropertyMock

import requests_mock
from requests_mock import Mocker

from stk_rc.services.stk_callback_service import StkCallbackService
from stk_rc.exceptions import (
    IntegrationContractError,
    AuthenticationError,
    ServicePermissionError,
    IntegrationError,
    StkFailStateError,
)
from mock.mock_util import read_json_file


class TestStkCallbackService(TestCase):
    _mock_env_config: Mock = None
    _mock_stk_token_service = None
    _service = None

    def setUp(self):
        self._mock_env_config = Mock()
        self._mock_stk_token_service = Mock()

        type(self._mock_env_config).host_stk_ai = PropertyMock(
            return_value="http://localhost:8081"
        )
        type(self._mock_env_config).client_id = PropertyMock(
            return_value="client_id_value"
        )
        type(self._mock_env_config).proxies = PropertyMock(return_value={})
        type(self._mock_env_config).stk_retry_count_callback = PropertyMock(
            return_value="10"
        )
        type(self._mock_env_config).stk_retry_timeout = PropertyMock(return_value="0")

        self._service = StkCallbackService(
            env_config=self._mock_env_config,
            stk_token_service=self._mock_stk_token_service,
        )

    @requests_mock.Mocker()
    def test__when_required_fields_filled__then_return_response(
            self, mock_request: Mocker
    ):
        # arrange
        self._mock_stk_token_service.generate_token.return_value = "bearer token"

        mock_request.get(
            "http://localhost:8081/v1/quick-commands/callback/02HYRHKFPFAZK1FFF8HVKWYEDQ",
            [
                {
                    "json": read_json_file([
                        "response", "stk_callback_service", "success_running.json"],
                    ),
                    "status_code": 200,
                },
                {
                    "json": read_json_file([
                        "response", "stk_callback_service", "success_complete.json"],
                    ),
                    "status_code": 200,
                },
            ],
        )
        # act
        response = self._service.find(execution_id="02HYRHKFPFAZK1FFF8HVKWYEDQ")

        # assert
        self.assertEqual(
            {
                "conversation_id": "01HYRHKFPF9PNNJQ91AKRX98PZ",
                "execution_id": "02HYRHKFPFAZK1FFF8HVKWYEDQ",
                "review": "Points found:\\n'\n"
                          "           'I am not able to perform the code review of this "
                          "file. ",
            },
            response,
        )
        self._mock_stk_token_service.generate_token.assert_called_once()

    @requests_mock.Mocker()
    def test__when_hits_max_number_of_retries__then_return_error(
            self, mock_request: Mocker
    ):
        # arrange
        self._mock_stk_token_service.generate_token.return_value = "bearer token"
        type(self._mock_env_config).stk_retry_count_callback = PropertyMock(
            return_value="2"
        )
        mock_request.get(
            "http://localhost:8081/v1/quick-commands/callback/02HYRHKFPFAZK1FFF8HVKWYEDQ",
            [
                {
                    "json": read_json_file(["response", "stk_callback_service", "success_running.json"],
                    ),
                    "status_code": 200,
                }
            ],
        )
        # act
        with self.assertRaises(ValueError) as ctx:
            self._service.find(execution_id="02HYRHKFPFAZK1FFF8HVKWYEDQ")

        # assert
        self.assertEqual("Maximum number of attempts reached", ctx.exception.args[0])
        self._mock_stk_token_service.generate_token.assert_called_once()

    @requests_mock.Mocker()
    def test__when_return_execution_fail__then_return_response(
            self, mock_request: Mocker
    ):
        # arrange
        self._mock_stk_token_service.generate_token.return_value = "bearer token"

        mock_request.get(
            url="http://localhost:8081/v1/quick-commands/callback/02HYRHKFPFAZK1FFF8HVKWYEDQ",
            status_code=200,
            json=read_json_file([
                "response", "stk_callback_service", "success_execution_fail.json"],
            ),
        )
        # act
        with self.assertRaises(StkFailStateError) as ctx:
            self._service.find(execution_id="02HYRHKFPFAZK1FFF8HVKWYEDQ")

        # assert
        self.assertIn("status': 'FAILURE'", ctx.exception.args[0])
        self._mock_stk_token_service.generate_token.assert_called_once()

    @requests_mock.Mocker()
    def test__when_required_fields_filled_with_conversation_id_and_returns_400__then_return_error(
            self, mock_request: Mocker
    ):
        # arrange
        self._mock_stk_token_service.generate_token.return_value = "bearer token"

        mock_request.get(
            url="http://localhost:8081/v1/quick-commands/callback/02HYRHKFPFAZK1FFF8HVKWYEDQ",
            status_code=400,
        )
        # act
        with self.assertRaises(IntegrationContractError) as ctx:
            self._service.find(execution_id="02HYRHKFPFAZK1FFF8HVKWYEDQ")

        # assert
        self.assertIn("API contract failure for STK AI result", ctx.exception.args[0])
        self._mock_stk_token_service.generate_token.assert_called_once()

    @requests_mock.Mocker()
    def test__when_required_fields_filled_and_returns_401__then_return_error(
            self, mock_request: Mocker
    ):
        # arrange
        self._mock_stk_token_service.generate_token.return_value = "bearer token"

        mock_request.get(
            url="http://localhost:8081/v1/quick-commands/callback/02HYRHKFPFAZK1FFF8HVKWYEDQ",
            status_code=401,
        )
        # act
        with self.assertRaises(AuthenticationError) as ctx:
            self._service.find(execution_id="02HYRHKFPFAZK1FFF8HVKWYEDQ")

        # assert
        self.assertIn(
            "Authentication failure with STK AI result API", ctx.exception.args[0]
        )
        self.assertEqual(3, self._mock_stk_token_service.generate_token.call_count)

    @requests_mock.Mocker()
    def test__when_required_fields_filled_and_returns_403__then_return_error(
            self, mock_request: Mocker
    ):
        # arrange
        self._mock_stk_token_service.generate_token.return_value = "bearer token"

        mock_request.get(
            url="http://localhost:8081/v1/quick-commands/callback/02HYRHKFPFAZK1FFF8HVKWYEDQ",
            status_code=403,
        )
        # act
        with self.assertRaises(ServicePermissionError) as ctx:
            self._service.find(execution_id="02HYRHKFPFAZK1FFF8HVKWYEDQ")

        # assert
        self.assertIn(
            "Permission failure with STK AI result API", ctx.exception.args[0]
        )
        self._mock_stk_token_service.generate_token.assert_called_once()

    @requests_mock.Mocker()
    def test__when_required_fields_filled_and_returns_500__then_return_error(
            self, mock_request: Mocker
    ):
        # arrange
        self._mock_stk_token_service.generate_token.return_value = "bearer token"

        mock_request.get(
            url="http://localhost:8081/v1/quick-commands/callback/02HYRHKFPFAZK1FFF8HVKWYEDQ",
            status_code=500,
        )
        # act
        with self.assertRaises(IntegrationError) as ctx:
            self._service.find(execution_id="02HYRHKFPFAZK1FFF8HVKWYEDQ")

        # assert
        self.assertIn(
            "Failed to integrate with STK AI result API", ctx.exception.args[0]
        )
        self.assertEqual(3, self._mock_stk_token_service.generate_token.call_count)

    @requests_mock.Mocker()
    def test__when_generate_token_fails__then_return_error(self, mock_request: Mocker):
        # arrange
        self._mock_stk_token_service.generate_token.side_effect = IntegrationError(
            "Failed to generate token"
        )

        # act
        with self.assertRaises(IntegrationError) as ctx:
            self._service.find(execution_id="02HYRHKFPFAZK1FFF8HVKWYEDQ")

        # assert
        self.assertEqual("Failed to generate token", ctx.exception.args[0])
        self.assertEqual(3, self._mock_stk_token_service.generate_token.call_count)
        self.assertEqual(0, mock_request.call_count)


if __name__ == "__main__":
    unittest.main()
