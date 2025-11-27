class AbstractOutput:
    def __init__(self):
        self.outputs = []

    def add_output(self, output):
        self.outputs.append(output)

    def clear(self):
        for output in self.outputs:
            output.clear()

    def text(self, x, y, text, color=None, font=None, size=1, nowrap=False):
        for output in self.outputs:
            output.text(x, y, text, color, font, size, nowrap)

    def fill(self, color=None):
        for output in self.outputs:
            output.fill(color)

    def fill_rect(self, x, y, width, height, color=None):
        for output in self.outputs:
            output.fill_rect(x, y, width, height, color)

    def rect(self, x, y, width, height, color=None):
        for output in self.outputs:
            output.rect(x, y, width, height, color)

    def show(self):
        for output in self.outputs:
            output.show()

    def print(self, message):
        for output in self.outputs:
            output.print(message)