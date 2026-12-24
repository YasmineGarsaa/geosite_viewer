"""Static file server that limits the download speed (for testing slow connections). Usage: slow_server.py <dir> <port> <Mbit/s>"""
import sys, time, functools, http.server
root, port, mbit = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
rate = mbit * 1e6 / 8          # bytes per second
class H(http.server.SimpleHTTPRequestHandler):
    def copyfile(self, src, dst):
        while True:
            chunk = src.read(16384)
            if not chunk: break
            dst.write(chunk); time.sleep(len(chunk) / rate)
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(('127.0.0.1', port), functools.partial(H, directory=root)).serve_forever()
