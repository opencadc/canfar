"""Error of the token refresh. It loads no HTTP library."""

from __future__ import annotations


class AuthenticationError(Exception):
    """The client could not renew a saved token.

    The Identity Provider gave no usable reply, or the client could not write your
    configuration file. Try again later. You need a new login only when the client
    raises [`AuthRequiredError`][canfar.exceptions.context.AuthRequiredError].

    This is not the error of the same name in
    [`canfar.authentication`][canfar.authentication.AuthenticationError].
    """
