#
# Main window
#

from tkinter import Tk

from frames.specifiers import Specifiers
from frames.language import Language


class App(Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title('App')


if __name__ == '__main__':
    app = App()

    # frames
    Language(app)
    Specifiers(app)

    app.mainloop()
