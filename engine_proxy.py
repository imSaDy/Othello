# engine_proxy.py
import subprocess
import sys
from utils import get_engine_path

class EngineProxy:
    def __init__(self):
        self.path = get_engine_path()
        self.process = None
        self.start_engine()

    def start_engine(self):
        creation_flags = 0
        if sys.platform == "win32":
            creation_flags = subprocess.CREATE_NO_WINDOW

        self.process = subprocess.Popen(
            [self.path],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            creationflags=creation_flags
        )

    def send_command(self, cmd):
        if not self.process:
            return "ERROR"
        self.process.stdin.write(cmd + "\n")
        self.process.stdin.flush()
        return self.process.stdout.readline().strip()

    def quit(self):
        if self.process:
            self.process.terminate()