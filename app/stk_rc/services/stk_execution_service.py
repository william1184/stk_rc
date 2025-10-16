import logging

import requests
from retrying import retry
from stk_rc.config import EnvConfig
from stk_rc.exceptions import (
    retry_if_integration_error,
    IntegrationContractError,
    AuthenticationError,
    IntegrationError, ManyRequestsError,
)
from stk_rc.services.stk_token_service import StkTokenService
from stk_rc.utils.constants import APPLICATION_NAME

logger = logging.getLogger(APPLICATION_NAME)


class StkExecutionService:
    _stk_token_service: StkTokenService
    _url: str
    _id_quick_command: str
    _proxies = None

    def __init__(self, env_config: EnvConfig, stk_token_service=None):
        self._stk_token_service = stk_token_service
        self._url = (
            env_config.host_stk_ai
            + "/v1/quick-commands/create-execution/{id_quick_command}"
        )
        self._id_quick_command = env_config.stk_quick_command_id
        self._proxies = env_config.proxies

    @retry(
        retry_on_exception=retry_if_integration_error,
        stop_max_attempt_number=3,
        wait_exponential_multiplier=1000,
        wait_exponential_max=5000,
    )
    def create(self, file_content: str, conversation_id: str = None) -> str:
        logger.debug(
            "STK_EXECUTION_SERVICE__START", extra={"conversation_id": conversation_id}
        )

        url = self._url.format(id_quick_command=self._id_quick_command)
        headers = self._fill_headers()
        file_content = file_content.replace("\n", r"\\n").replace('\\"', r'\\\\"')

        if conversation_id:
            url = f"{url}?conversation_id={conversation_id}"

        try:
            with requests.Session() as client:
                response = client.request(
                    "POST",
                    url=url,
                    json={"input_data": file_content},
                    headers=headers,
                    proxies=self._proxies,
                )

                if not response.ok:
                    response.raise_for_status()

                txt = response.text
                exec_id = txt[1:txt.rindex('"')]

                logger.debug(
                    "STK_EXECUTION_SERVICE__SUCCESSS",
                    extra={"id": exec_id},
                )

                return exec_id
        except requests.exceptions.HTTPError as e:
            response = e.response
            if e.response.status_code == 400:
                raise IntegrationContractError(
                    f"Execution API contract failure: {response.text}"
                )

            if e.response.status_code == 401:
                self._stk_token_service.invalidate_token()

                raise AuthenticationError(
                    f"Authentication failure with execution API: {response.text}"
                )

            if e.response.status_code == 429:
                raise ManyRequestsError(
                    f"Too Many Requests on API: {response.text}"
                )

            if e.response.status_code >= 500:
                raise IntegrationError(
                    f"Integration with execution API failed: status_code: {response.status_code}"
                    f' message: {response.text or "No message"}'
                )
            raise
        finally:
            logger.debug(
                "STK_EXECUTION_SERVICE__END",
                extra={"conversation_id": conversation_id},
            )

    def _fill_headers(self):

        return {
            "Authorization": self._stk_token_service.generate_token(),
            "User-Agent": "Mozilla/5.0 (compatible; StackSpotClient/1.0)",
        }


__all__ = ["StkExecutionService"]
