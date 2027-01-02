import asyncio
from io import BytesIO
from wsgiref.util import setup_testing_defaults

from django.core.handlers.asgi import ASGIHandler
from django.core.handlers.wsgi import WSGIHandler

from ...utils import bench_setup


def start_response(status, headers, exc_info=None):
    pass


async def send(message):
    pass


class HandlerCallBench:
    """Measure a complete request through each handler's server interface."""

    def setup(self):
        bench_setup()
        self.wsgi_handler = WSGIHandler()
        self.asgi_handler = ASGIHandler()
        self.environ = {"REQUEST_METHOD": "GET", "PATH_INFO": "/inx-pg"}
        setup_testing_defaults(self.environ)
        self.scope = {
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": "GET",
            "scheme": "http",
            "path": "/inx-pg",
            "query_string": b"",
            "headers": [],
        }
        self.loop = asyncio.new_event_loop()

    def teardown(self):
        self.loop.close()

    def time_wsgi_request(self):
        environ = {**self.environ, "wsgi.input": BytesIO()}
        response = self.wsgi_handler(environ, start_response)
        try:
            for _ in response:
                pass
        finally:
            response.close()

    async def _asgi_request(self):
        body_sent = False

        async def receive():
            nonlocal body_sent
            if not body_sent:
                body_sent = True
                return {"type": "http.request", "body": b"", "more_body": False}
            # Django cancels this wait after it sends the response.
            await asyncio.Future()

        await self.asgi_handler(self.scope.copy(), receive, send)

    def time_asgi_request(self):
        self.loop.run_until_complete(self._asgi_request())
