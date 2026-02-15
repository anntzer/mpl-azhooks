"""
Antony's custom Matplotlib figure hooks.
"""


import importlib.metadata
import functools


try:
    __version__ = importlib.metadata.version("mpl-azhooks")
except ImportError:
    __version__ = "0+unknown"


def small_qt_icons(fig):
    if any(tp.__module__.startswith(("PyQt", "PySide"))
           for tp in type(fig.canvas.toolbar).__mro__):
        from matplotlib.backends.backend_qt import QtCore
        old_icon_height = fig.canvas.toolbar.iconSize().height()
        new_icon_wh = 24
        fig.canvas.toolbar.setIconSize(QtCore.QSize(new_icon_wh, new_icon_wh))
        win_size = fig.canvas.window().size()
        win_size.setHeight(win_size.height() - old_icon_height + new_icon_wh)
        fig.canvas.window().resize(win_size)


def black_canvas(fig):
    if any(tp.__module__.startswith(("PyQt", "PySide"))
           for tp in type(fig.canvas).__mro__):
        from matplotlib.backends.backend_qt import QtGui
        fig.canvas.setPalette(QtGui.QPalette(QtGui.QColor("black")))


def _register_context_action(fig, gen_callbacks=None):
    if gen_callbacks is None:
        return functools.partial(register_context_action, fig)

    def on_button_press(event):
        tb = fig.canvas.toolbar
        if tb and str(tb.mode) or event.button.name != "RIGHT":
            return
        callbacks = gen_callbacks(event)
        if not callbacks:
            return

        gui_event = event.guiEvent
        pkg = type(gui_event).__module__.split(".")[0]

        if pkg == "tkinter":
            from tkinter import Menu
            menu = Menu(gui_event.widget, tearoff=0)
            for name, func in callbacks.items():
                menu.add_command(
                    label=name, command=functools.partial(func, event))
            try:
                menu.tk_popup(gui_event.x_root, gui_event.y_root)
            finally:
                menu.grab_release()
        elif pkg.startswith(("PyQt", "PySide")):
            from matplotlib.backends.qt_compat import QtWidgets
            menu = QtWidgets.QMenu()
            for name, func in callbacks.items():
                menu.addAction(name, functools.partial(func, event))
            menu.exec(
                event.guiEvent.globalPosition().toPoint()
                if hasattr(event.guiEvent, "globalPosition")
                else event.guiEvent.globalPos())  # Qt5.

    fig.canvas.mpl_connect("button_press_event", on_button_press)


def context_axes_edit(fig):
    from matplotlib.backends.backend_qt import figureoptions
    _register_context_action(fig, lambda e: (
        {"Edit Axes": lambda e: figureoptions.figure_edit(e.inaxes, e.canvas.toolbar)}
        if e.inaxes else {}))
