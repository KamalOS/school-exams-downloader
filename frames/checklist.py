from tkinter.ttk import LabelFrame, Label

from frames.language import Language
from translate.labels import labels


class CheckList(LabelFrame):
    def __init__(self, container, label_name) -> None:
        super().__init__(container, text=label_name)
        
        result_label_name = Language.dictionary['no-results']
        result_label = Label(self, text=result_label_name)
        result_label.pack()

        # add to labels for easy translation
        labels.append(self)
        labels.append(result_label)
