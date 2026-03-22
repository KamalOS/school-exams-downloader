#
# Comboboxes frame
#

from tkinter.messagebox import showerror
from tkinter import StringVar
from tkinter.ttk import Frame, Label, Combobox

from frames.checklist import CheckList
from frames.language import Language
from translate.labels import labels
from getbeautifulsoup import get_beautifulsoup


class Specifiers(Frame):
    specifiers = []

    def __init__(self, container) -> None:
        # initialize this frame with master=container
        super().__init__(container)

        specifiers = Language.dictionary['specifiers']
        for index, specifier_name in enumerate(specifiers):
            
            # Checklist
            if index == len(specifiers) - 1:
                self.checklist = CheckList(container, specifier_name)
                self.checklist.grid(row=2, column=0)
                break

            specifier = Specifier(self, specifier_name, index)

            specifier.label.grid(row=index, column=0)
            specifier.combobox.grid(row=index, column=1)

            self.specifiers.append(specifier)


        # put this frame on window
        self.grid(row=1, column=0)
        
        self.combobox_init()


    @classmethod
    def combobox_init(cls):
        """ initialize comboboxes by filling the first one """

        # countries names and urls for the first combobx ('Country')
        countries = {
            Language.dictionary['countries'][0]: "https://www.alloschool.com/category/morocco",
            Language.dictionary['countries'][1]: "https://www.alloschool.com/category/france"
        }

        # fill first combobox (aka 'Country') with countries names and coresponding url
        cls.combobox_fill(0, countries)

    
    @classmethod
    def combobox_fill(cls, index, items):
        """ fill section.items at index with items and section.combobox with values """
        
        if index < 0 or index >= len(cls.specifiers):
            return False
        
        # make combobox of this section and after empty
        if not cls.combobox_clear(index, True):
            return False

        cls.specifiers[index].items = items

        values = list(items.keys())
        cls.specifiers[index].combobox.config(values=values, state='readonly')

        return True
    

    @classmethod
    def combobox_clear(cls, index, to_end=False):
        """ empty all comboboxe at index or from index to the end_index if to_end is true """
        
        end_index = index + 1 # default: range(index, index+1)
        fields_size = len(cls.specifiers)

        # when (index+1)=1 and size=1 in first iter of __init__ for loop
        if index == fields_size:
            return True

        if to_end:
            end_index = fields_size

        # is start_index out of range
        if index < 0 or index >= fields_size:
            return False

        for i in range(index, end_index):
            cls.specifiers[i].selected.set('')
            cls.specifiers[i].combobox.config(values=[], state='disable')

        return True



class Specifier:
    def __init__(self, container, label_text, index) -> None:
        self.index = index

        self.label = Label(container, text=label_text+' :')
        
        self.selected = StringVar()
        self.combobox = Combobox(container, textvariable=self.selected, state='disable')
        self.combobox.bind('<<ComboboxSelected>>', lambda event, section=self: Specifier.item_selected(section))

        self.items = dict()

        # add this section label's address to labels list
        labels.append(self.label)
    

    @staticmethod
    def item_selected(section):

        select = section.selected.get()
        url = section.items[select]

        doc = get_beautifulsoup(url, Language.lang)
        if doc is None:
            return
        
        # key=name, value=url
        items = dict()

        # last section aka 'option'
        if section.index == len(Specifiers.specifiers) - 1:
            
            return

        try:
            li_tags = doc.find(["div"], class_="col-sm-8 col-md-8 main-content category") \
                         .ul                                                              \
                         .find_all(["li"], recursive=False)
            if len(li_tags) == 0: raise Exception("li tags not found!")

            for li_tag in li_tags:
                a_tag = li_tag.a
                level_name = a_tag.div  \
                                  .text \
                                  .strip()
                items[level_name] = a_tag['href']

        except AttributeError as error:
            showerror("AttributeError", message=error)
        except Exception as exc:
            showerror("Exception", message=exc)
        # no except
        else:
            Specifiers.combobox_fill(section.index + 1, items)
            return
        # after any except
        section.label.winfo_toplevel().destroy()
        