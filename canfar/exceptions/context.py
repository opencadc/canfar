"""Errors for a saved login that a client cannot use."""


class _AuthStateError(Exception):
    """A saved login cannot be used, for the given reason."""

    summary = "Auth Context '{idp}' invalid."

    def __init__(self, context: str, reason: str) -> None:
        self.idp = context
        self.message = f"{self.summary.format(idp=context)}\nReason: {reason}"
        super().__init__(self.message)


class AuthContextError(_AuthStateError):
    """The saved certificate cannot be read, or is not a certificate.

    Attributes:
        idp (str): Identity Provider of the login.
        message (str): What is wrong. It is also the text of the error.
    """


class AuthRequiredError(AuthContextError):
    """The saved certificate is missing, or the saved token can no longer be renewed.

    ``except AuthContextError`` catches this error too.

    Attributes:
        idp (str): Identity Provider of the login.
        message (str): What is wrong. It is also the text of the error.
    """

    summary = "Not authenticated with '{idp}'."


class AuthExpiredError(_AuthStateError):
    """The saved certificate has expired.

    ``except AuthContextError`` does not catch this error.

    Attributes:
        idp (str): Identity Provider of the login.
        message (str): What is wrong. It is also the text of the error.
    """

    summary = "Authentication for '{idp}' expired."
