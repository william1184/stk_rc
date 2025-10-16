import logging
import time

import requests
from retrying import retry

from stk_rc.exceptions import (
    retry_if_integration_error,
    IntegrationContractError,
    AuthenticationError,
    IntegrationError,
    ServicePermissionError,
    StkFailStateError, ManyRequestsError,
)
from stk_rc.config import EnvConfig
from stk_rc.services.stk_token_service import StkTokenService
from stk_rc.utils.constants import APPLICATION_NAME

logger = logging.getLogger(APPLICATION_NAME)


class StkCallbackService:
    _stk_token_service: StkTokenService
    _url: str
    _retry_count_callback: int
    _retry_timeout: int
    _proxies = None

    def __init__(self, env_config: EnvConfig = None, stk_token_service=None):
        self._stk_token_service = stk_token_service
        self._url = (
            env_config.host_stk_ai + "/v1/quick-commands/callback/{execution_id}"
        )
        self._retry_count_callback = int(env_config.stk_retry_count_callback)
        self._retry_timeout = int(env_config.stk_retry_timeout)
        self._proxies = env_config.proxies

    @retry(
        retry_on_exception=retry_if_integration_error,
        stop_max_attempt_number=3,
        wait_exponential_multiplier=1000,
        wait_exponential_max=5000,
    )
    def find(self, execution_id: str):
        logger.debug(
            f"STK_CALLBACK_SERVICE__START", extra={"execution_id": execution_id}
        )

        url = self._url.format(execution_id=execution_id)
        headers = self._fill_headers()

        try:
            with requests.Session() as client:
                for attempt in range(self._retry_count_callback, 0, -1):
                    time.sleep(self._retry_timeout)

                    response = client.request(
                        "GET", url=url, headers=headers, proxies=self._proxies
                    )

                    if response.ok:
                        execution_data = response.json()

                        if execution_data["progress"]["status"] == "COMPLETED":

                            return {
                                "execution_id": execution_id,
                                "conversation_id": execution_data["conversation_id"],
                                "review": execution_data["result"],
                            }
                        elif (
                            execution_data["progress"]["status"] == "CREATED"
                            or execution_data["progress"]["status"] == "RUNNING"
                        ):

                            continue
                        else:

                            raise StkFailStateError(
                                f"STK AI - Status execution_id: {execution_id} - data: {execution_data}"
                            )

                    response.raise_for_status()
            raise ValueError("Maximum number of attempts reached")
        except requests.exceptions.HTTPError as e:
            response = e.response
            if e.response.status_code == 400:
                raise IntegrationContractError(
                    f"API contract failure for STK AI result: {response.text}"
                ) from e

            if e.response.status_code == 401:
                self._stk_token_service.invalidate_token()

                raise AuthenticationError(
                    f"Authentication failure with STK AI result API: {response.text}"
                ) from e

            if e.response.status_code == 403:
                raise ServicePermissionError(
                    f"Permission failure with STK AI result API: {response.text}"
                ) from e

            if e.response.status_code == 429:
                raise ManyRequestsError(
                    f"Too Many Requests on API: {response.text}"
                )

            if e.response.status_code >= 500:
                raise IntegrationError(
                    f"Failed to integrate with STK AI result API: status_code: {response.status_code}"
                    f' message: {response.text or "No message"}'
                ) from e
            raise
        finally:
            logger.debug(
                f"STK_CALLBACK_SERVICE__END", extra={"execution_id": execution_id}
            )

    def _fill_headers(self):
        return {"Authorization": self._stk_token_service.generate_token()}


__all__ = ["StkCallbackService"]
