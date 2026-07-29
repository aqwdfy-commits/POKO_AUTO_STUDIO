from datetime import datetime


class AppLogger:
    def __init__(self):
        self.logs = []

    def add(self, message):
        now = datetime.now().strftime("%H:%M:%S")
        text = f"[{now}] {message}"
        print(text)      # コンソールにも表示
        self.logs.append(text)

        if len(self.logs) > 200:
            self.logs = self.logs[-200:]

    def get_text(self):
        return "\n".join(self.logs)

    def clear(self):
        self.logs.clear()