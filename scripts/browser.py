"""Just enough of a browser to sign in to things and click around"""

import json
import secrets
import socket
import sys
import time
import urllib.request
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode

look_up = socket.getaddrinfo


def closer_to_home(host, *args, **kwargs):
    """Every made-up sslip.io domain is really this machine"""
    local = str(host).endswith(".sslip.io")
    return look_up("127.0.0.1" if local else host, *args, **kwargs)


socket.getaddrinfo = closer_to_home


def password():
    """A new one with some of everything in it, as platforms get fussy"""
    return f"Aa1!{secrets.token_hex(16)}"


class Browser:
    """Keeps its cookies, and sends its headers with everything"""

    def __init__(self, address, **headers):
        self.address, self.headers = address, headers
        cookies = urllib.request.HTTPCookieProcessor()
        self.opener = urllib.request.build_opener(cookies)

    def open(self, path, data=None, form=None, method=None):
        """The page as text, posting whatever it's given first"""
        headers = dict(self.headers)
        if form is not None:
            data = urlencode(form)
        elif data is not None and not isinstance(data, str):
            data, headers["Content-Type"] = json.dumps(data), "application/json"
        request = urllib.request.Request(
            self.address + path,
            data=None if data is None else data.encode(),
            headers=headers,
            method=method,
        )
        try:
            with self.opener.open(request, timeout=300) as response:
                return response.read().decode()
        except HTTPError as err:
            err.msg += f" from {path}, {err.read(500)}"
            raise

    def ask(self, path, data=None, method=None):
        """The same, for something that answers in JSON"""
        return json.loads(self.open(path, data, method=method) or "null")


def wait_for(what, check, timeout=300):
    """Whatever check finds, once it finds something"""
    deadline, problem = time.monotonic() + timeout, None
    while time.monotonic() < deadline:
        try:
            if found := check():
                return found
        except (URLError, ConnectionError, TimeoutError) as err:
            problem = err
        time.sleep(3)
    sys.exit(f"gave up waiting for {what} ({problem})")
