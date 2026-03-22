"""
Treeview with checkboxes at each item.
"""

from os.path import abspath, join, dirname, realpath

from tkinter import PhotoImage
from tkinter.ttk import Treeview


# assets directory
ASSETS = abspath(join(dirname(realpath(__file__)), "assets"))

# images of checkbox states
STATE_CHECKED = join(ASSETS, "checked.png")
STATE_UNCHECKED = join(ASSETS, "unchecked.png")
STATE_TRISTATE = join(ASSETS, "tristate.png")


class CheckboxTreeview(Treeview):
    """
    `tkinter.ttk.Treeview` widget with checkboxes left of each item.
    """

    def __init__(self, master=None, title='', **kw) -> None:
        """Create a CheckboxTreeview.

        Args:
            master (widget): master widget.
            title (str): text to be set in first heading.
            kw: options to be passed on to the class `tkinter.ttk.Treeview` initializer.
        """
        Treeview.__init__(self, master, style='Checkbox.Treeview', **kw)

        # put title text in heading '#0'
        self.heading('#0', text=title)

        # disable selection
        self.configure(selectmode='none')

        # change to a customizable theme
        # style = Style(self)
        # style.theme_use("clam")

        # load checkbox states images
        self.state_checked = PhotoImage(file=STATE_CHECKED)
        self.state_unchecked = PhotoImage(file=STATE_UNCHECKED)
        self.state_tristate = PhotoImage(file=STATE_TRISTATE)

        # set image to be displayed (left to the plus `+` icon) based on tag_name
        self.tag_configure('checked', image=self.state_checked)
        self.tag_configure('unchecked', image=self.state_unchecked)
        self.tag_configure('tristate', image=self.state_tristate)

        # bind left mouse click on an item to _checkbox_clicked method
        self.bind('<Button-1>', self._box_click, add=True)


    def insert(self, parent, index, iid=None, **kw) -> str:
        """Creates a new item and return the item identifier of the newly created item.

        Same method as for the standard `ttk.Treeview.insert` method
        but add the tag for the box state accordingly to the parent state
        if no tag among ('checked', 'unchecked', 'tristate') is given.

        Args:
            parent (str): identifier of the parent item.
            index (int | 'end'): where in the list of parent's children to insert the new item. aka order.
            iid (None | str): item identifier, iid must not already exist in the tree.
                If iid is None a new unique identifier is generated.
            kw: other options to be passed on to `ttk.Treeview.insert` method
        
        Returns:
            str: the item identifier of the newly created item
        """
        if self.tag_has('checked', parent):
            tag = 'checked'
        else:
            tag = 'unchecked'
        
        if 'tags' not in kw:
            kw['tags'] = (tag,)
        elif not (
            'unchecked' in kw['tags']
            or 'checked' in kw['tags']
            or 'tristate' in kw['tags']
        ):
            kw['tags'] += (tag,)
        
        return Treeview.insert(self, parent, index, iid, **kw)
    

    def expand_all(self):
        """Expand all items."""
        def aux(item):
            self.item(item, open=True)
            children = self.get_children(item)
            for c in children:
                aux(c)
        
        # get top level (aka root) children
        children = self.get_children('')
        for c in children:
            aux(c)


    def collapse_all(self):
        """Collapse all items."""
        def aux(item):
            self.item(item, open=False)
            children = self.get_children(item)
            for c in children:
                aux(c)
        
        # get top level (aka root) children
        children = self.get_children('')
        for c in children:
            aux(c)


    def state(self, statespec=None):
        """Modify or inquire widget state.

        Args:
            statespec (None or sequence[str]): sequence of states to b set.
            
        Returns:
            Widget state is returned if `statespec` is None,
            otherwise it is set according to the statespec flags
            and then a new state spec is returned indicating
            which flags were changed.
        """
        if statespec is None:
            return Treeview.state(self)
        
        if 'disabled' in statespec:
            self.bind('<Button-1>', lambda e: 'break')
        elif '!disabled' in statespec:
            self.unbind('<Button-1>')
            self.bind('<Button-1>', self._box_click, True)
            return Treeview.state(self, statespec)


    def change_state(self, item: str, state: str) -> bool:
        """Replace the current state of the item

        i.e. replace the current state tag but keeps the other tags.

        Args:
            item: item identifier aka iid.
            state: 'checked', 'unchecked' or 'tristate'
                the new state of the item.

        Returns:
            bool: False if state was unexpected,
                otherwise replaces item's state and returns True.
        """
        states = ('checked', 'unchecked', 'tristate')

        if state not in states:
            return False

        tags = self.item(item, 'tags')
        new_tags = [t for t in tags if t not in states]
        new_tags.append(state)
        self.item(item, tags=tuple(new_tags))

        return True


    def _tristate_ancestor(self, item: str) -> None:
        """Tristate the box of item and its ancestor boxes."""
        self.change_state(item, 'tristate')
        parent = self.parent(item)
        if parent:
            self._tristate_ancestor(parent)


    def _check_descendant(self, item: str) -> None:
        """Check the boxes of item's descendants."""
        children = self.get_children(item)
        for iid in children:
            self.change_state(iid, 'checked')
            self._check_descendant(iid)


    def _check_ancestor(self, item: str) -> None:
        """
        Check the box of item
        and check or tristate its ancestors accordingly.
        """
        self.change_state(item, 'checked')
        parent = self.parent(item)
        if parent:
            children = self.get_children(parent)
            all_checked = all(['checked' in self.item(c, 'tags') for c in children])
            if all_checked:
                self._check_ancestor(parent)
            else:
                self._tristate_ancestor(parent)


    def _uncheck_descendant(self, item: str) -> None:
        """Uncheck the boxes item's descendant."""
        children = self.get_children(item)
        for iid in children:
            self.change_state(iid, 'unchecked')
            self._uncheck_descendant(iid)
    

    def _uncheck_ancestor(self, item: str) -> None:
        """
        Uncheck the box of item
        and uncheck or tristate its ancestors accordingly.
        """
        self.change_state(item, 'unchecked')
        parent = self.parent(item)
        if parent:
            children = self.get_children(parent)
            all_unchecked = all(['unchecked' in self.item(c, 'tags') for c in children])
            if all_unchecked:
                self._uncheck_ancestor(parent)
            else:
                self._tristate_ancestor(parent)


    def _box_click(self, event) -> None:
        """Check or uncheck a box when clicked."""
        x, y, widget = event.x, event.y, event.widget
        element = widget.identify('element', x, y)
        if 'image' == element:
            iid = self.identify_row(y)
            if self.tag_has('unchecked', iid) or self.tag_has('tristate', iid):
                self._check_descendant(iid)
                self._check_ancestor(iid)
            else:
                self._uncheck_descendant(iid)
                self._uncheck_ancestor(iid)
