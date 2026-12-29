from io import BytesIO


class LimitedStreamBench:
    params = ([8192, 65536], ["read", "readline"])
    param_names = ["chunk_size", "method"]

    def setup(self, chunk_size, method):
        from django.core.handlers.wsgi import LimitedStream

        self.stream_class = LimitedStream
        # Include lines longer than the smaller chunk size so readline()
        # exercises both bounded reads and reads ending at a newline.
        self.payload = (b"x" * 16383 + b"\n") * 64
        self.limit = len(self.payload) // 2

    def time_read_limited_stream(self, chunk_size, method):
        stream = self.stream_class(BytesIO(self.payload), self.limit)
        read = getattr(stream, method)
        while read(chunk_size):
            pass
