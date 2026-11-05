"""PSyTricks exception classes."""

import requests


class ResTricksConnectionError(requests.exceptions.ConnectionError, ConnectionError):
    """Communicating with the ResTricks server failed.

    Raised by `psytricks.wrapper.ResTricksWrapper` instead of the low-level
    exceptions of `requests` / `urllib3` in case the server couldn't be reached
    or didn't answer in time, using a concise message that states
    the request method, the URL and the root cause of the failure (e.g.
    `ConnectionRefusedError: [Errno 111] Connection refused`).

    The class derives from both, `requests.exceptions.ConnectionError` and the
    built-in `ConnectionError`, so existing code catching either of them will
    continue to work.

    The (potentially long) chain of underlying exceptions is suppressed when
    raising this exception to keep tracebacks short, but the original exception
    is still accessible through the `original` attribute (and `__context__`).

    Parameters
    ----------
    message : str
        The exception message.
    method : str, optional
        The HTTP method of the failed request (e.g. `GET`).
    url : str, optional
        The URL of the failed request.
    original : Exception, optional
        The exception that triggered this one.

    Attributes
    ----------
    method : str or None
        See the constructor for details.
    url : str or None
        See the constructor for details.
    original : Exception or None
        See the constructor for details.
    reason : Exception or None
        The innermost exception in the chain of `original`, i.e. the actual
        root cause (e.g. a `ConnectionRefusedError` or `TimeoutError`).
    """

    def __init__(
        self,
        message: str,
        method: str | None = None,
        url: str | None = None,
        original: Exception | None = None,
    ):
        super().__init__(message)
        self.method = method
        self.url = url
        self.original = original
        self.reason = root_cause(original) if original is not None else None


def root_cause(ex: BaseException) -> BaseException:
    """Find the innermost exception in the chain of the given one.

    Follows `__cause__` (explicit chaining via `raise ... from ...`) and falls
    back to `__context__` (implicit chaining, "during handling of the above
    exception...") until the end of the chain is reached.

    Parameters
    ----------
    ex : BaseException
        The exception to start from.

    Returns
    -------
    BaseException
        The innermost exception of the chain (`ex` itself if it isn't chained).
    """
    seen = {id(ex)}  # guard against (theoretically possible) cycles
    while True:
        nxt = ex.__cause__ or ex.__context__
        if nxt is None or id(nxt) in seen:
            return ex
        seen.add(id(nxt))
        ex = nxt
