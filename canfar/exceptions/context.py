"""Errors for an Authentication Record that a client cannot use."""


class _AuthStateError(Exception):
    """Base of the errors for an Authentication Record that does not work."""

    summary = "Auth Context '{idp}' invalid."

    def __init__(self, context: str, reason: str) -> None:
        self.idp = context
        self.message = f"{self.summary.format(idp=context)}\nReason: {reason}"
        super().__init__(self.message)


class AuthContextError(_AuthStateError):
    """The client cannot read the saved certificate, or it is not a certificate.

    Attributes:
        idp (str): Identity Provider of the Authentication Record.
        message (str): What is wrong. It is also the text of the error.
    """


class AuthRequiredError(AuthContextError):
    """The certificate file is missing, or the client cannot renew the saved token.

    ``except AuthContextError`` catches this error too.

    Attributes:
        idp (str): Identity Provider of the Authentication Record.
        message (str): What is wrong. It is also the text of the error.
    """

    summary = "Not authenticated with '{idp}'."


class AuthExpiredError(_AuthStateError):
    """The saved certificate has expired.

    ``except AuthContextError`` does not catch this error.

    Attributes:
        idp (str): Identity Provider of the Authentication Record.
        message (str): What is wrong. It is also the text of the error.
    """

    summary = "Authentication for '{idp}' expired."
