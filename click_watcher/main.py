import time
import logging
import os
import json
import argparse
from collections import deque
from io import SEEK_END, SEEK_SET
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from queue import Queue
from threading import Event, Lock, Thread
from websockets.sync.client import connect

class FileWatcher(FileSystemEventHandler):
    def __init__(self, filepath, url, max_batch = 100000, max_wait = 1):
        self.filepath = filepath
        self.filepath_abs = os.path.abspath(self.filepath)
        self.url = url
        self.max_batch = max_batch
        self.max_wait = max_wait
        self.pos = 0
        self.buffer = deque()
        self.stop_event = Event()
        self.queue = Queue()
        self._lock = Lock()
        self.file = None
        self.timer_thread = Thread(target=self._timer_loop, daemon=True)
        self.timer_thread.start()
        self.ws = None
        self._seek_end()
        self._connect()

    def _connect(self):
        if self.ws:
            try:
                self.ws.close()
            except Exception:
                pass
            self.ws = None

        try:
            self.ws = connect(self.url)
            logging.info(f'Successfully connected to {self.url}')
            return True
        except Exception as ex:
            logging.error(f'Error in server connection: {str(ex)}')
            self.ws = None
            return False

    def _is_connected(self):
        if not self.ws:
            return False
        try:
            return self.ws.socket.fileno() != -1
        except Exception:
            return False

    def _seek_end(self):
        if not self.file and os.path.exists(self.filepath):
            self.file = open(self.filepath_abs, 'r')
            self.file.seek(0, SEEK_END)
            self.pos = self.file.tell()
            return True
        return False

    def _close_file(self):
        if self.file:
            self.file.close()
            self.file = None

    def _send(self, buffer):
        if not buffer:
            return

        logging.info(f'Preparing to send {len(buffer)} logs')

        if not self._is_connected():
            logging.warning('WebSocket not connected, attempting to reconnect')
            if not self._connect():
                logging.error('Failed to reconnect, discarding logs')
                return

        try:
            json_data = json.dumps({"event": "alerts", "data": buffer})
            # json_data = {"event": "alerts", "data": buffer}
            if not self.ws:
                raise
            self.ws.send(json_data)
            logging.info(f'Successfully sent {len(buffer)} logs')
        except Exception as ex:
            logging.error(f'Error sending logs: {str(ex)}, discarding logs')
            try:
                if self.ws:
                    self.ws.close()
            except Exception:
                pass
            self.ws = None

    def _flush_logs(self):
        logging.debug('Flushing logs')
        batch_logs = None
        with self._lock:
            logging.info(f'Buffer len: {len(self.buffer)}')
            batch_logs = list(self.buffer)
            self.buffer.clear()

        if batch_logs:
            self._send(batch_logs)

    def _process_log(self, log):
        flush = False
        with self._lock:
            try:
                log = json.loads(log)
            except Exception:
                return

            self.buffer.append(log)
            if len(self.buffer) >= self.max_batch:
                flush = True

        if flush:
            self._flush_logs()

    def _timer_loop(self):
        while not self.stop_event.is_set():
            logging.debug(f'Waiting {self.max_wait}')
            time.sleep(self.max_wait)
            logging.debug('Flushing logs')
            self._flush_logs()

    def _stop(self):
        self.stop_event.set()
        self.timer_thread.join()
        self._flush_logs()
        if self.ws:
            self.ws.close()

    def on_modified(self, event):
        if os.path.abspath(event.src_path) != self.filepath_abs:
            return

        logging.debug(f'File modified: {self.filepath_abs}')

        if not self.file:
            logging.error('No file desc, trying to reopen')
            if not self._seek_end():
                logging.error('No file desc...')
                return
            if not self.file:
                return

        logging.debug('Reading file lines')
        for log in self.file:
            log = log.strip()
            self._process_log(log)

    def on_deleted(self, event) -> None:
        if os.path.abspath(event.src_path) != self.filepath_abs:
            return

        logging.debug(f'File deleted: {self.filepath_abs}')
        self._close_file()

    def on_closed(self, event) -> None:
        if os.path.abspath(event.src_path) != self.filepath_abs:
            return
        logging.debug(f'File closed: {self.filepath_abs}')

    def on_moved(self, event) -> None:
        if os.path.abspath(event.src_path) != self.filepath_abs:
            return
        logging.debug(f'File moved: {self.filepath_abs}')
        self._close_file()

    def on_created(self, event) -> None:
        if os.path.abspath(event.src_path) != self.filepath_abs:
            return

        logging.debug(f'File created: {self.filepath_abs}')
        if not self._seek_end():
            logging.error('Failed to open file on creation')
            return
        if not self.file:
            logging.error('File not opened')
            return
        self.file.seek(0, SEEK_SET)

def daemonize():
    import sys
    import signal

    _t = os.fork()
    if _t != 0:
        sys.exit(0)

    os.setsid()
    signal.signal(signal.SIGCHLD, signal.SIG_IGN)
    signal.signal(signal.SIGHUP, signal.SIG_IGN)

    _t = os.fork()
    if _t != 0:
        sys.exit(0)

    os.chdir('/')
    os.umask(0)
    sys.stdout.flush()
    sys.stderr.flush()
    si = open(os.devnull, 'r')
    so = open(os.devnull, 'a+')
    se = open(os.devnull, 'a+')
    os.dup2(si.fileno(), sys.stdin.fileno())
    os.dup2(so.fileno(), sys.stdout.fileno())
    os.dup2(se.fileno(), sys.stderr.fileno())
    with open('/tmp/click_watcher.pid', 'w') as f:
        f.write(str(os.getpid()))

            

def main():
    filepath = './alerts.log'

    parser = argparse.ArgumentParser(prog=f'click_watcher', description='Send json events from log over websocket')
    parser.add_argument('-u', '--url', default='ws://127.0.0.1:3000/alerts', required=True, help='Websocket server to send logs like: ws://localhost/alerts')
    parser.add_argument('-f', '--file', default=filepath, help='File to watch for changes and send via websocket')
    parser.add_argument('-v', '--verbose', action='store_true', default=False)
    parser.add_argument('-b', '--batch', type=int, default=100000, help='Max buffer to send')
    parser.add_argument('-mw', '--max-wait', type=int, default=1, help='Max wait time before send the buffer')
    if os.name != 'nt':
        parser.add_argument('-bg', '--background', action='store_true', default=False, help='Daemonize the script for running in background')

    args = parser.parse_args()

    batch = args.batch
    max_wait = args.max_wait
    url = args.url
    filepath = args.file
    verbose_level = logging.INFO
    if args.verbose:
        verbose_level = logging.DEBUG
    if os.name != 'nt':
        if args.background:
            daemonize()


    logging.basicConfig(level=verbose_level, format='%(asctime)s [%(levelname)s] %(name)s.%(funcName)s:%(lineno)d - %(message)s', datefmt='%Y-%m-%d %H:%M:%S')


    watcher = FileWatcher(filepath, url, batch, max_wait)
    observer = Observer()
    observer.schedule(watcher, os.path.dirname(filepath) or '.', recursive=False)
    observer.start()
    try:
        while True:
            time.sleep(1)
    except Exception as ex:
        logging.error(f'main Exception: {str(ex)}')
        observer.stop()
        pass
    observer.join()


if __name__ == "__main__":
    try:
        main()
    except Exception as ex:
        logging.error(f'Fatal exception: {str(ex)}')
        raise
