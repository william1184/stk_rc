from click import Abort


class CustomAbort(Abort):
    def __init__(self, *args):
        super().__init__(*args)


class StkFailStateError(CustomAbort):
    pass


class AuthenticationError(CustomAbort):
    pass


class IntegrationContractError(CustomAbort):
    pass


class ManyRequestsError(CustomAbort):
    pass


class IntegrationError(CustomAbort):
    pass


class ServicePermissionError(CustomAbort):
    pass


def retry_if_integration_error(exception):
    """Return True if we should retry (in this case when it's an IntegrationError), False otherwise"""
    return (isinstance(exception, IntegrationError)
            or isinstance(exception, ManyRequestsError)
            or isinstance(exception, AuthenticationError))
