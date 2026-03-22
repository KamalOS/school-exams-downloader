#
# Language Frame
#

from tkinter.ttk import LabelFrame, Radiobutton
from tkinter import IntVar

from translate.labels import labels

from json import load
from os.path import join

from definitions import ROOT_DIR


class Language(LabelFrame):
    AVAILABLE_LANGS = ['Français', 'English', 'Arabic']
    AVAILABLE_LANGS_SHORT = [lang[:2].lower() for lang in AVAILABLE_LANGS] # ['fr', 'en', 'ar']
    lang = AVAILABLE_LANGS[0][:2].lower() # Current
    dictionary = None

    def __init__(self, container) -> None:
        label_name = self.dictionary['language'] + ' :'
        super().__init__(container, text=label_name)
        self.selected_value = IntVar()

        for index, lang in enumerate(self.AVAILABLE_LANGS):
            if lang == "Arabic":
                lang = "عربية"
            
            Radiobutton(
                self,
                text=lang,
                value=index,
                variable=self.selected_value,
                command=self.translate_ui
            ).grid(column=index, row=0)
        
        self.grid(column=0, row=0)

        # add this FrameLabel's address to labels list
        labels.append(self)

        # french is the default
        self.selected_value.set(self.AVAILABLE_LANGS_SHORT.index(self.lang))


    def translate_ui(self):
        # update dictionary in Lang class
        selected_lang = self.AVAILABLE_LANGS_SHORT[self.selected_value.get()]
        self.set_lang(selected_lang)

        # update labels using the dictionary
        # TODO: There is a better way, iterate through keys
        labels[0]['text'] = self.dictionary['language'] + ' :'
        for i in range(0, len(labels)-2):
            labels[i+1]['text'] = self.dictionary['specifiers'][i] + ' :'
        labels[len(labels)-1]['text'] = self.dictionary['no-results']
        
        from frames.specifiers import Specifiers
        Specifiers.combobox_init()

        # TODO: maybe destory of widgets (frames) is faster
        # TODO: tkraise of frames is faster but more RAM


    @classmethod
    def set_lang(cls, lang):
        if lang not in cls.AVAILABLE_LANGS_SHORT:
            return
        
        # if same lang, no need to update
        if cls.lang == lang:
            return
        
        cls.lang = lang
        Language.update_dictionary()


    @classmethod
    def update_dictionary(cls):
        # get full path of lang folder
        lang_dir = join(ROOT_DIR, "translate")
        lang_dir = join(lang_dir, "dictionary")

        with open(f'{lang_dir}\\{cls.lang}.json', 'r', encoding='utf8') as fd:
            cls.dictionary = load(fd)

    
# inititialize dictionary
Language.update_dictionary()

