# What the palette can't reach: the Windows title bar, fields, buttons, menus and tooltips,
# the Tag browser's hover, lists' current cell, the cards of Preferences and the sections of
# Look & feel. Styled for the mode calibre is in (light or dark), and all undone when the theme
# is turned off.

import sys

from qt.core import (
    QAbstractItemView,
    QAbstractScrollArea,
    QApplication,
    QColor,
    QCursor,
    QEasingCurve,
    QEvent,
    QFont,
    QFontDatabase,
    QGraphicsEffect,
    QGroupBox,
    QIcon,
    QImage,
    QLinearGradient,
    QListView,
    QListWidget,
    QMouseEvent,
    QScrollArea,
    QStackedWidget,
    QTabWidget,
    QMenu,
    QObject,
    QPainter,
    QPainterPath,
    QPalette,
    QPen,
    QPixmap,
    QPoint,
    QPointF,
    QRect,
    QRectF,
    QSize,
    QStyle,
    QStyleOptionToolButton,
    QStyleOptionViewItem,
    Qt,
    QTextLayout,
    QToolButton,
    QTimer,
    QToolBar,
    QTransform,
    QVariantAnimation,
    QWidget,
)

from .lectrix_theme import (
    CARD_EASE,
    CARD_LIFT,
    CARD_MARGIN,
    CARD_MOTION_MS,
    CARD_PRESSED_SCALE,
    CARD_RIPPLE,
    CARD_RIPPLE_DOT,
    CARD_RIPPLE_GROWTH,
    CARD_RIPPLE_MS,
    CARD_RIPPLE_OPACITY,
    CSS_EASE_OUT,
    LABEL_BUTTON_ARROW_GAP,
    LABEL_BUTTON_ARROW_SIZE,
    LABEL_BUTTON_GAP,
    LABEL_BUTTON_PADDING,
    MODES,
    SECTION_ICON,
    SECTION_SPACING,
    arrow_images,
    card_edge,
    card_shadow,
    colorref,
    field_status_stylesheet,
    grid_selection,
    grid_frame,
    GRID_FRAME_RADIUS,
    GRID_HOVER_ALPHA,
    hover_text,
    pane_edge,
    popup_edge,
    shadow_extent,
    shadow_profile,
    TOOLBAR_ARROW_DROP,
    TOOLBAR_ARROW_GAP,
    TOOLBAR_ARROW_NUDGE,
    TOOLBAR_ARROW_SIZE,
    TOOLBAR_BUTTON_INSET,
    TOOLTIP_MAX_WIDTH,
    TREE_HOVER_RADIUS,
    TREE_INDENTATION,
    stylesheet,
    title_bar,
    tree_hover,
    tree_hover_stylesheet,
)

SEPARATOR = '\n/* Lectrix themes */'


MAIN_PREFS = ('lectrix_themes', 'proper_dark')  # the settings' name, and the project's old one
EDITOR_PREFS = ('lectrix_themes_editor', 'proper_dark_editor')


def plugin_prefs(names):
    "A plugin's settings, carried over once from the name the project had before."
    import os

    from calibre.utils.config import JSONConfig

    name, old_name = names
    prefs = JSONConfig(f'plugins/{name}')
    if not os.path.exists(prefs.file_path):
        old = JSONConfig(f'plugins/{old_name}')
        if os.path.exists(old.file_path):
            with prefs:
                for key, value in old.items():
                    prefs[key] = value
    return prefs


def theme_enabled():
    'The main plugin\'s "Use the Lectrix theme" setting, read afresh: the editor runs as its own program.'
    prefs = plugin_prefs(MAIN_PREFS)
    return bool(prefs.get('use_theme', prefs.get('use_palette', True)))


def font_enabled():
    """The "Use Lectrix's font" setting of the main plugin's button, read afresh like theme_enabled()."""
    return bool(plugin_prefs(MAIN_PREFS).get('use_font', True))


def current_mode(app):
    return 'dark' if getattr(app, 'is_dark_theme', False) else 'light'


# Lists that set this property have their current cell drawn by calibre's style in the
# selection color lightened, with black text in dark mode. The property is set aside while
# the theme is on, so the current cell looks like the rest of the selected row.
HIGHLIGHT_CURRENT = 'highlight_current_item'
SAVED_HIGHLIGHT_CURRENT = 'lectrix_themes_highlight_current_item'


def update_current_item_highlight(view, enabled):
    if enabled:
        value = view.property(HIGHLIGHT_CURRENT)
        if value:
            view.setProperty(SAVED_HIGHLIGHT_CURRENT, value)
            view.setProperty(HIGHLIGHT_CURRENT, None)
            view.viewport().update()
    else:
        value = view.property(SAVED_HIGHLIGHT_CURRENT)
        if value is not None:
            view.setProperty(HIGHLIGHT_CURRENT, value)
            view.setProperty(SAVED_HIGHLIGHT_CURRENT, None)
            view.viewport().update()


CHECKS = 'lectrix_themes_checks'
CHECKABLE_ROWS_LOOKED_AT = 50


def mark_checkable_list(view):
    """Mark a list whose rows have checkboxes, as it shows, for the stylesheet to give its
    rows room. A list still empty then, as calibre fills some only when their tab opens, is
    looked at again when its rows come. Lists of icons, such as the cover grid, are left
    alone."""
    if view.property(CHECKS) is not None or view.viewMode() != QListView.ViewMode.ListMode:
        return
    model = view.model()
    if model is None:
        return
    root = view.rootIndex()
    rows = min(model.rowCount(root), CHECKABLE_ROWS_LOOKED_AT)
    if not rows:
        if getattr(view, 'lectrix_themes_waiting', None) is not model:
            view.lectrix_themes_waiting = model

            def look_again():
                try:
                    if view.model() is model:
                        mark_checkable_list(view)
                except RuntimeError:
                    pass  # the list is gone

            model.modelReset.connect(lambda: QTimer.singleShot(0, look_again))
            model.rowsInserted.connect(lambda *args: QTimer.singleShot(0, look_again))
        return
    column = view.modelColumn()
    checkable = any(model.flags(model.index(r, column, root)) & Qt.ItemFlag.ItemIsUserCheckable for r in range(rows))
    view.setProperty(CHECKS, checkable)
    if checkable:
        style = view.style()
        style.unpolish(view)
        style.polish(view)
        view.doItemsLayout()


SECTIONS = 'lectrix_themes_sections'  # the property the stylesheet finds a list of sections by


def is_sections_view(obj):
    """A list of sections down the left of a Preferences page: Look & feel's, and that of the
    conversion pages (Common options, Input options, Output options)."""
    if isinstance(obj, QListWidget) and obj.objectName() == 'sections_view':
        return True
    cls = type(obj)
    return cls.__name__ == 'ListView' and cls.__module__ == 'calibre.gui2.preferences.conversion'


PAGE = 'lectrix_themes_page'  # the property the stylesheet finds a conversion page by


def mark_section_pages(view):
    """Mark the conversion pages beside a list of sections that have no tabs of their own, for
    the stylesheet to edge them as the tabs edge Look & feel's pages."""
    parent = view.parentWidget()
    stack = parent.findChild(QStackedWidget, None, Qt.FindChildOption.FindDirectChildrenOnly) if parent else None
    if stack is None:
        return
    for i in range(stack.count()):
        area = stack.widget(i)
        if not isinstance(area, QScrollArea) or area.property(PAGE) is not None:
            continue
        page = area.widget()
        area.setProperty(PAGE, page is not None and not isinstance(page, QTabWidget) and page.findChild(QTabWidget) is None)
        # The page and its view are styled by the mark too; a frame takes its new edge's width
        # only from a style change.
        for widget in (area, area.viewport(), page):
            if widget is not None:
                style = widget.style()
                style.unpolish(widget)
                style.polish(widget)
                QApplication.sendEvent(widget, QEvent(QEvent.Type.StyleChange))


def update_sections_view(view, enabled):
    """Give a list of sections the look of Lectrix's Settings groups while the theme is on: the
    stylesheet's rows, with their icon size, gap and plain text, and the list as wide as they
    are, as calibre fits Look & feel's. Put back calibre's when the theme is turned off."""
    saved = getattr(view, 'lectrix_themes_sections', None)  # (spacing, icon size, font, width) before
    if enabled and saved is None:
        view.lectrix_themes_sections = (view.spacing(), QSize(view.iconSize()), QFont(view.font()), view.maximumWidth())
        view.setProperty(SECTIONS, True)
        style = view.style()
        style.unpolish(view)
        style.polish(view)
        view.setSpacing(SECTION_SPACING)
        view.setIconSize(QSize(SECTION_ICON, SECTION_ICON))
        font = QFont(view.font())
        font.setBold(False)
        view.setFont(font)
        # The rows are as wide as the widest, with Qt's room round them; 2 px against rounding.
        view.setMaximumWidth(view.sizeHintForColumn(0) + 2 * (SECTION_SPACING + view.frameWidth()) + 2)
        mark_section_pages(view)
    elif not enabled and saved is not None:
        spacing, icon_size, font, width = saved
        view.lectrix_themes_sections = None
        view.setProperty(SECTIONS, False)
        view.setSpacing(spacing)
        view.setIconSize(icon_size)
        view.setFont(font)
        view.setMaximumWidth(width)


def arrow_files(mode):
    "Write a mode's arrow images to calibre's cache folder, as needed, and give their paths by name."
    import os

    from calibre.constants import cache_dir

    folder = os.path.join(cache_dir(), 'lectrix-themes')
    os.makedirs(folder, exist_ok=True)
    paths = {}
    for key, svg in arrow_images(mode).items():
        dest = os.path.join(folder, f'{mode}-{key}.svg')
        try:
            with open(dest, encoding='utf-8') as f:
                current = f.read()
        except OSError:
            current = None
        if current != svg:
            with open(dest, 'w', encoding='utf-8') as f:
                f.write(svg)
        paths[key] = dest.replace(os.sep, '/')
    return paths


def write_arrows(mode):
    "Write a mode's arrow images to calibre's cache folder, and give the stylesheet using them."
    return stylesheet(mode, arrow_files(mode).__getitem__, system_corners())


# DwmSetWindowAttribute attributes (Windows 11; the colors are ignored on Windows 10).
DWMWA_USE_IMMERSIVE_DARK_MODE = 20
DWMWA_BORDER_COLOR = 34
DWMWA_CAPTION_COLOR = 35
DWMWA_TEXT_COLOR = 36
DWMWA_COLOR_DEFAULT = 0xFFFFFFFF
DWMWA_WINDOW_CORNER_PREFERENCE = 33
DWMWCP_DEFAULT = 0
DWMWCP_ROUND = 2  # 8 px, as Lectrix's menus
DWMWCP_ROUNDSMALL = 3  # 4 px, for tooltips


def system_corners():
    "Whether Windows rounds windows' corners: Windows 11."
    return sys.platform == 'win32' and sys.getwindowsversion().build >= 22000


def _set_dwm(hwnd, attribute, value):
    import ctypes

    v = ctypes.c_uint(value)
    ctypes.windll.dwmapi.DwmSetWindowAttribute(ctypes.c_void_p(hwnd), attribute, ctypes.byref(v), ctypes.sizeof(v))


def style_title_bar(hwnd, mode, system_dark=False):
    'Color a title bar for a mode, or give it back to Windows when mode is None.'
    if mode is None:
        _set_dwm(hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE, int(system_dark))
        for attribute in (DWMWA_CAPTION_COLOR, DWMWA_TEXT_COLOR, DWMWA_BORDER_COLOR):
            _set_dwm(hwnd, attribute, DWMWA_COLOR_DEFAULT)
        return
    colors = title_bar(mode)
    # The caption buttons follow this: light ones in dark mode, dark ones in light.
    _set_dwm(hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE, int(mode == 'dark'))
    _set_dwm(hwnd, DWMWA_CAPTION_COLOR, colorref(colors['caption']))
    _set_dwm(hwnd, DWMWA_TEXT_COLOR, colorref(colors['text']))
    _set_dwm(hwnd, DWMWA_BORDER_COLOR, colorref(colors['border']))


def style_popup(hwnd, mode):
    'Round a menu or dropdown list, with an edge of its color, or give it back to Windows.'
    if mode is None:
        _set_dwm(hwnd, DWMWA_WINDOW_CORNER_PREFERENCE, DWMWCP_DEFAULT)
        _set_dwm(hwnd, DWMWA_BORDER_COLOR, DWMWA_COLOR_DEFAULT)
        return
    _set_dwm(hwnd, DWMWA_WINDOW_CORNER_PREFERENCE, DWMWCP_ROUND)
    _set_dwm(hwnd, DWMWA_BORDER_COLOR, colorref(popup_edge(mode)['border']))


def is_rounded_popup(widget):
    "A menu or a dropdown's list: the popups Lectrix draws with round corners."
    if not widget.isWindow() or widget.windowType() != Qt.WindowType.Popup:
        return False
    return isinstance(widget, QMenu) or widget.metaObject().className() == 'QComboBoxPrivateContainer'


def style_tooltip(tip, polishing, mode):
    '''Round a tooltip's corners and fit it to the stylesheet's box. A tooltip is made afresh
    each time it shows, and polished before its window exists: it loses the shadow Lectrix's
    tooltips don't have then. On Windows 11 the system rounds its window as it shows, with an
    edge of the stylesheet's color, as it does menus. Elsewhere its window is made see-through
    as it is polished, so the stylesheet's round corners show. A see-through window that
    Windows can't draw so shows black corners, so Windows 11 doesn't get one.
    As it shows, the margin Qt adds on top of the stylesheet's padding goes, and the
    tooltip takes the size of the stylesheet's box alone. Long text wraps at Lectrix's
    width, rather than at the narrow one Qt picks.'''
    if polishing:
        if not system_corners():
            tip.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        tip.setWindowFlag(Qt.WindowType.NoDropShadowWindowHint, True)
        return
    if system_corners():
        hwnd = int(tip.winId())
        _set_dwm(hwnd, DWMWA_WINDOW_CORNER_PREFERENCE, DWMWCP_ROUNDSMALL)
        _set_dwm(hwnd, DWMWA_BORDER_COLOR, colorref(popup_edge(mode)['border']))
    tip.setMargin(0)
    tip.setIndent(0)
    if not tip.wordWrap():
        tip.resize(tip.sizeHint())
        return
    tip.setWordWrap(False)
    width = min(tip.sizeHint().width(), TOOLTIP_MAX_WIDTH)
    tip.setWordWrap(True)
    tip.resize(width, tip.heightForWidth(width))


def update_tooltip_effect(enabled):
    """Fade tooltips in, as Lectrix does, where Windows rolls them in. Qt rolls a tooltip in
    through a copy of it in a window of its own that can't be see-through, so its round
    corners showed black; its fade works on the tooltip itself. Put back the roll when the
    theme is turned off."""
    app = QApplication.instance()
    roll, fade = Qt.UIEffect.UI_AnimateTooltip, Qt.UIEffect.UI_FadeTooltip
    swapped = getattr(app, 'lectrix_themes_tooltip_roll', False)
    if enabled and not swapped and QApplication.isEffectEnabled(roll) and not QApplication.isEffectEnabled(fade):
        app.lectrix_themes_tooltip_roll = True
        QApplication.setEffectEnabled(roll, False)
        QApplication.setEffectEnabled(fade, True)
    elif not enabled and swapped:
        app.lectrix_themes_tooltip_roll = False
        QApplication.setEffectEnabled(fade, False)
        QApplication.setEffectEnabled(roll, True)


class Chrome(QObject):
    def __init__(self, app):
        super().__init__(app)
        self.app = app
        self.enabled = theme_enabled()
        self.styled = {}  # hwnd: the mode its title bar has, or None when given back
        self.stylesheets = {mode: write_arrows(mode) for mode in MODES}
        self.dividers = ToolbarDividers(self)
        self.menu_buttons = ToolbarMenuButtons(self)
        self.label_buttons = LabelButtons(self)
        self.field_sheets = {}  # the stylesheets of fields calibre edges as checked: (ok, selector)
        app.palette_changed.connect(self.refresh)
        app.focusWindowChanged.connect(self.on_focus_window)
        app.focusChanged.connect(self.on_focus_widget)
        app.installEventFilter(self)  # popups are rounded as they show, tooltips as they're made

    def eventFilter(self, obj, event):
        t = event.type()
        if t == QEvent.Type.Show and sys.platform == 'win32' and obj.isWidgetType() and is_rounded_popup(obj):
            try:
                style_popup(int(obj.winId()), self.mode)
            except Exception:
                pass
        elif t == QEvent.Type.Show and isinstance(obj, QListView):
            # On show, as calibre sets its lists up after they are polished.
            try:
                if is_sections_view(obj):
                    update_sections_view(obj, self.mode is not None)
                else:
                    mark_checkable_list(obj)
            except Exception:
                import traceback

                traceback.print_exc()
        elif t == QEvent.Type.Polish and obj.isWidgetType() and obj.metaObject().className() == DIVIDER:
            self.dividers.attach(obj)
        elif t == QEvent.Type.Polish and isinstance(obj, QToolButton):
            if isinstance(obj.parentWidget(), QToolBar):
                self.menu_buttons.attach(obj)
            else:
                try:
                    self.label_buttons.attach(obj)
                except Exception:
                    import traceback

                    traceback.print_exc()
        elif t == QEvent.Type.Polish and isinstance(obj, QListView) and is_cover_grid(obj):
            try:
                attach_grid_frame(obj, self)
            except Exception:
                import traceback

                traceback.print_exc()
        elif t == QEvent.Type.Polish and isinstance(obj, QGroupBox):
            try:
                mark_plain_group(obj)
                if obj.property(PLAIN_GROUP):
                    update_plain_group(obj, self.mode is not None)
            except Exception:
                import traceback

                traceback.print_exc()
        elif t in (QEvent.Type.Polish, QEvent.Type.Show) and obj.isWidgetType() and obj.metaObject().className() == 'QTipLabel':
            if self.mode:
                try:
                    style_tooltip(obj, t == QEvent.Type.Polish, self.mode)
                except Exception:
                    pass
        return False

    @property
    def mode(self):
        'The mode to style for, or None while the theme is off.'
        return current_mode(self.app) if self.enabled else None

    def refresh(self):
        self.enabled = theme_enabled()
        mode = self.mode
        self.update_stylesheet(mode)
        update_font(self.app, self.enabled and font_enabled())
        update_tooltip_effect(self.enabled)
        refresh_preference_tiles(self.app)
        for window in self.app.topLevelWindows():
            if window.isVisible():
                self.update_title_bar(window, mode)
        for top in self.app.topLevelWidgets():
            views = top.findChildren(QAbstractItemView)
            if isinstance(top, QAbstractItemView):
                views.append(top)
            for view in views:
                update_current_item_highlight(view, self.enabled)
                if is_sections_view(view):
                    update_sections_view(view, self.mode is not None)
        self.attach_tree_hover()
        update_field_status(self)
        patch_cover_grid(self)  # once calibre has loaded the cover grid
        for top in self.app.topLevelWidgets():
            for bar in top.findChildren(QToolBar):
                for child in bar.children():
                    if child.isWidgetType() and child.metaObject().className() == DIVIDER:
                        self.dividers.attach(child)
                        child.update()
                    elif isinstance(child, QToolButton):
                        self.menu_buttons.attach(child)
                        child.update()
            for button in top.findChildren(QToolButton):
                if not isinstance(button.parentWidget(), QToolBar):
                    self.label_buttons.attach(button)
                    button.update()
            for view in top.findChildren(QListView):
                if is_cover_grid(view):
                    attach_grid_frame(view, self)
            for box in top.findChildren(QGroupBox):
                if box.property(PLAIN_GROUP):
                    update_plain_group(box, mode is not None)

    def attach_tree_hover(self):
        '''Give each Tag browser Lectrix's hover, once, and its indentation while the theme is
        on. The hover shows only while the theme is on.'''
        for top in self.app.topLevelWidgets():
            for view in top.findChildren(QAbstractItemView):
                if view.metaObject().className() != 'TagsView':
                    continue
                if not hasattr(view, 'lectrix_themes_hover'):
                    view.lectrix_themes_hover = TreeHover(view, self)
                if self.mode:
                    if view.indentation() != TREE_INDENTATION:
                        view.setIndentation(TREE_INDENTATION)
                else:
                    view.resetIndentation()

    def update_stylesheet(self, mode):
        # calibre sets its stylesheet afresh on every palette change, then emits
        # palette_changed: ours goes on the end of it.
        ss = self.app.styleSheet()
        base = ss.partition(SEPARATOR)[0]
        wanted = base + SEPARATOR + self.stylesheets[mode] if mode else base
        if wanted != ss:
            self.app.setStyleSheet(wanted)

    def on_focus_window(self, window):
        # A window gets focus as it opens: style its title bar then.
        if window is not None:
            self.update_title_bar(window, self.mode)

    def on_focus_widget(self, old, new):
        # The current cell is only highlighted while its list has focus.
        if isinstance(new, QAbstractItemView):
            update_current_item_highlight(new, self.enabled)

    def update_title_bar(self, window, mode):
        if sys.platform != 'win32':
            return
        try:
            hwnd = int(window.winId())
        except Exception:
            return
        if not hwnd:
            return
        if hwnd in self.styled and self.styled[hwnd] == mode:
            return
        if mode is None and hwnd not in self.styled:
            return  # never changed it: nothing to give back
        try:
            hints = self.app.styleHints()
            system_dark = hints is not None and hints.colorScheme() == Qt.ColorScheme.Dark
            style_title_bar(hwnd, mode, system_dark)
        except Exception:
            return
        self.styled[hwnd] = mode


def drawn_aligned(index):
    '''Whether a Tag browser row is drawn one place to the left, over the chevron's place it
    leaves empty: a tag inside a category, or a group, with nothing inside it. Its icon then
    lines up under its parent's.'''
    return index.parent().isValid() and not index.model().hasChildren(index)


DIVIDER = 'QToolBarSeparator'  # Qt's widget for a divider between a toolbar's buttons
DIVIDER_INSET = 8  # its line's room at each end, as the stylesheet's margin


class ToolbarDividers(QObject):
    """Paints the dividers between a toolbar's buttons as one line a screen pixel wide. The
    stylesheet's 1 px line is 1.5 screen pixels at 150 % scaling, which Qt draws one or two
    pixels wide by where the divider falls, so dividers side by side differed."""

    def __init__(self, chrome):
        super().__init__(chrome)
        self.chrome = chrome

    def attach(self, divider):
        divider.installEventFilter(self)  # once: Qt moves a filter installed again to the front

    def eventFilter(self, obj, event):
        if event.type() != QEvent.Type.Paint:
            return False
        mode = self.chrome.mode
        if mode is None:
            return False
        try:
            self.paint(obj, mode)
        except Exception:
            import traceback

            traceback.print_exc()
            return False
        return True

    def paint(self, divider, mode):
        pen = QPen(QColor(pane_edge(mode)['line']))
        pen.setWidth(0)  # a cosmetic pen: one screen pixel at any scaling
        p = QPainter(divider)
        p.setPen(pen)
        r = divider.rect()
        bar = divider.parentWidget()
        if not isinstance(bar, QToolBar) or bar.orientation() == Qt.Orientation.Horizontal:
            x = r.width() // 2
            p.drawLine(QPoint(x, DIVIDER_INSET), QPoint(x, r.height() - 1 - DIVIDER_INSET))
        else:
            y = r.height() // 2
            p.drawLine(QPoint(DIVIDER_INSET, y), QPoint(r.width() - 1 - DIVIDER_INSET, y))
        p.end()


class ToolbarMenuButtons(QObject):
    """Paints a toolbar button that has a menu, with its label under its icon, so that its icon
    is centered and its label and arrow are centered together, the arrow just right of the
    label on its line. Qt lays icon and label out as one, with the arrow at the side. calibre's
    style draws the button's tint, icon and label; this places them."""

    def __init__(self, chrome):
        super().__init__(chrome)
        self.chrome = chrome
        self.arrows = {}  # mode: the down arrow's icon

    def attach(self, button):
        button.installEventFilter(self)  # once: Qt moves a filter installed again to the front

    def eventFilter(self, obj, event):
        t = event.type()
        if t not in (QEvent.Type.Paint, QEvent.Type.MouseButtonPress, QEvent.Type.MouseButtonDblClick):
            return False
        mode = self.chrome.mode
        if mode is None or not self.applies(obj):
            return False
        try:
            if t == QEvent.Type.Paint:
                self.paint(obj, mode)
                return True
            return self.press(obj, event)
        except Exception:
            import traceback

            traceback.print_exc()
            return False

    def press(self, button, event):
        """Open the menu from where the arrow is drawn: the label's line, from just before the
        arrow to the button's right edge. Qt opens it only from a strip at the right edge, so
        a press in that strip elsewhere is passed on as a press on the button itself."""
        if button.popupMode() != QToolButton.ToolButtonPopupMode.MenuButtonPopup or event.button() != Qt.MouseButton.LeftButton:
            return False
        pos = event.position().toPoint()
        if self.layout(button)[1].contains(pos):
            button.showMenu()
            return True
        opt = QStyleOptionToolButton()
        button.initStyleOption(opt)
        strip = button.style().subControlRect(QStyle.ComplexControl.CC_ToolButton, opt, QStyle.SubControl.SC_ToolButtonMenu, button)
        if not strip.contains(pos):
            return False
        moved = QPointF(button.rect().center())
        QApplication.sendEvent(button, QMouseEvent(event.type(), moved, button.mapToGlobal(moved), event.button(), event.buttons(), event.modifiers()))
        return True

    @staticmethod
    def layout(button):
        "Where a button's arrow is drawn, and the part of the button that opens its menu."
        rect = button.rect()
        room = TOOLBAR_ARROW_GAP + TOOLBAR_ARROW_SIZE
        text = button.text().replace('&&', '\0').replace('&', '').replace('\0', '&')
        width = button.fontMetrics().horizontalAdvance(text)
        x = round((rect.width() - room) / 2 + width / 2 + TOOLBAR_ARROW_GAP + TOOLBAR_ARROW_NUDGE)
        y = round(rect.height() - TOOLBAR_BUTTON_INSET - TOOLBAR_ARROW_DROP - TOOLBAR_ARROW_SIZE)
        arrow = QRect(x, y, TOOLBAR_ARROW_SIZE, TOOLBAR_ARROW_SIZE)
        # The label's line: from under the icon to the bottom.
        top = TOOLBAR_BUTTON_INSET + button.iconSize().height() + 3
        menu = QRect(x - TOOLBAR_ARROW_GAP, top, rect.width() - x + TOOLBAR_ARROW_GAP, rect.height() - top)
        return arrow, menu

    @staticmethod
    def applies(button):
        modes = (QToolButton.ToolButtonPopupMode.MenuButtonPopup, QToolButton.ToolButtonPopupMode.InstantPopup)
        return (button.popupMode() in modes and button.toolButtonStyle() == Qt.ToolButtonStyle.ToolButtonTextUnderIcon
                and bool(button.text()))

    def arrow(self, mode):
        if mode not in self.arrows:
            self.arrows[mode] = QIcon(arrow_files(mode)['down'])
        return self.arrows[mode]

    def paint(self, button, mode):
        opt = QStyleOptionToolButton()
        button.initStyleOption(opt)
        style = button.style()
        p = QPainter(button)
        # The tint, as one shape: the button without its icon, label or menu part.
        panel = QStyleOptionToolButton(opt)
        panel.text = ''
        panel.icon = QIcon()
        panel.features &= ~(QStyleOptionToolButton.ToolButtonFeature.MenuButtonPopup | QStyleOptionToolButton.ToolButtonFeature.HasMenu)
        panel.subControls = QStyle.SubControl.SC_ToolButton
        style.drawComplexControl(QStyle.ComplexControl.CC_ToolButton, panel, p, button)
        # Icon and label go inside the button's edge and padding, as Qt puts them.
        label = QStyleOptionToolButton(panel)
        label.rect = opt.rect.adjusted(0, TOOLBAR_BUTTON_INSET, 0, -TOOLBAR_BUTTON_INSET)
        # The icon, centered: drawn with a blank label, so it sits where Qt puts it.
        icon_only = QStyleOptionToolButton(label)
        icon_only.icon = opt.icon
        icon_only.text = ' '
        style.drawControl(QStyle.ControlElement.CE_ToolButtonLabel, icon_only, p, button)
        # The label, moved left by half the arrow's room, so label and arrow are centered, then
        # right by the nudge, so they look centered; drawn with a blank icon of the same size, so
        # it sits on its usual line.
        room = TOOLBAR_ARROW_GAP + TOOLBAR_ARROW_SIZE
        blank = QPixmap(opt.iconSize * button.devicePixelRatioF())
        blank.setDevicePixelRatio(button.devicePixelRatioF())
        blank.fill(Qt.GlobalColor.transparent)
        text_only = QStyleOptionToolButton(label)
        text_only.icon = QIcon(blank)
        text_only.text = opt.text
        p.save()
        p.translate(-room / 2 + TOOLBAR_ARROW_NUDGE, 0)
        style.drawControl(QStyle.ControlElement.CE_ToolButtonLabel, text_only, p, button)
        p.restore()
        # The arrow, after the label, on its line.
        state = QIcon.Mode.Normal if opt.state & QStyle.StateFlag.State_Enabled else QIcon.Mode.Disabled
        self.arrow(mode).paint(p, self.layout(button)[0], Qt.AlignmentFlag.AlignCenter, state)
        p.end()


PLAIN_GROUP = 'lectrix_themes_plain'  # the property the stylesheet finds a group without an edge by
PLAIN_GROUP_GAP = 4  # between such a group's title and what it holds


def mark_plain_group(box):
    """Mark Edit metadata's Change cover group, for the stylesheet to show it without an edge:
    it holds only the cover's buttons, which have edges of their own. calibre gives it no name,
    so it is found by its buttons, of a class calibre makes for them alone."""
    if box.property(PLAIN_GROUP):
        return
    if not any(type(c).__name__ == 'CB' and type(c).__module__ == 'calibre.gui2.metadata.basic_widgets' for c in box.children()):
        return
    box.setProperty(PLAIN_GROUP, True)
    style = box.style()
    style.unpolish(box)
    style.polish(box)


def update_plain_group(box, enabled):
    """Line a group without an edge up with its title while the theme is on: no room at its
    sides and bottom, which the edge needed, and a small gap under the title. calibre's room
    comes back when the theme is turned off."""
    layout = box.layout()
    if layout is None:
        return
    saved = getattr(box, 'lectrix_themes_margins', None)
    if enabled and saved is None:
        box.lectrix_themes_margins = layout.contentsMargins()
        layout.setContentsMargins(0, PLAIN_GROUP_GAP, 0, 0)
    elif not enabled and saved is not None:
        box.lectrix_themes_margins = None
        layout.setContentsMargins(saved)


LABEL = 'lectrix_themes_label'  # the property the stylesheet finds such a button by


def is_preference_card(button):
    """A page's button in Preferences, which the stylesheet and patch_preference_tiles make a
    card, with its own room round the icon."""
    category = getattr(sys.modules.get('calibre.gui2.preferences.main'), 'Category', None)
    bar = button.parentWidget()
    return category is not None and bar is not None and isinstance(bar.parentWidget(), category)


class LabelButtons(QObject):
    """Paints a button with its label beside its icon, outside the toolbar, such as the cover's
    buttons in Edit metadata: a wider gap between icon and label than Qt's, and the arrow of
    one with a menu at its right, centered on its height, rather than small in its corner.
    The stylesheet gives the room for them, by the mark this puts on the button."""

    def __init__(self, chrome):
        super().__init__(chrome)
        self.chrome = chrome
        self.arrows = {}  # (mode, name): the arrow's icon

    def attach(self, button):
        if not getattr(button, 'lectrix_themes_label_painted', False):
            button.lectrix_themes_label_painted = True
            button.installEventFilter(self)
        self.mark(button)

    @staticmethod
    def applies(button):
        return (button.toolButtonStyle() == Qt.ToolButtonStyle.ToolButtonTextBesideIcon and bool(button.text())
                and not button.icon().isNull() and button.popupMode() != QToolButton.ToolButtonPopupMode.MenuButtonPopup
                and not isinstance(button.parentWidget(), QToolBar) and not is_preference_card(button))

    @staticmethod
    def has_menu(button):
        return button.menu() is not None

    def mark(self, button):
        value = ('menu' if self.has_menu(button) else 'plain') if self.applies(button) else None
        if button.property(LABEL) == value:
            return
        button.setProperty(LABEL, value)
        style = button.style()
        style.unpolish(button)
        style.polish(button)
        QApplication.sendEvent(button, QEvent(QEvent.Type.StyleChange))
        button.updateGeometry()

    def eventFilter(self, obj, event):
        t = event.type()
        if t == QEvent.Type.Show:
            # Again, as calibre may give a button its menu after Qt polished it.
            self.mark(obj)
            return False
        if t not in (QEvent.Type.Paint, QEvent.Type.MouseButtonPress, QEvent.Type.MouseButtonDblClick):
            return False
        mode = self.chrome.mode
        if mode is None or not obj.property(LABEL) or not self.applies(obj):
            return False
        try:
            if t == QEvent.Type.Paint:
                self.paint(obj, mode)
                return True
            return self.press(obj, event)
        except Exception:
            import traceback

            traceback.print_exc()
            return False

    @staticmethod
    def inner(button):
        "Inside the button's edge and padding, as the stylesheet has them."
        side = 1 + LABEL_BUTTON_PADDING
        return button.rect().adjusted(side, 4, -side, -4)

    def arrow_rect(self, button):
        inner = self.inner(button)
        size = LABEL_BUTTON_ARROW_SIZE
        return QRect(inner.right() + 1 - size, inner.center().y() + 1 - size // 2, size, size)

    def press(self, button, event):
        """Open the menu of a button that opens it only when held, on a click on its arrow, as
        the arrow says it would."""
        if (event.button() != Qt.MouseButton.LeftButton or not self.has_menu(button)
                or button.popupMode() != QToolButton.ToolButtonPopupMode.DelayedPopup):
            return False
        x = event.position().toPoint().x()
        if x < self.arrow_rect(button).left() - LABEL_BUTTON_ARROW_GAP:
            return False
        button.showMenu()
        return True

    def paint(self, button, mode):
        opt = QStyleOptionToolButton()
        button.initStyleOption(opt)
        style = button.style()
        p = QPainter(button)
        # The tint and edge, as the stylesheet has them, without icon, label or arrow.
        panel = QStyleOptionToolButton(opt)
        panel.text = ''
        panel.icon = QIcon()
        panel.features &= ~(QStyleOptionToolButton.ToolButtonFeature.MenuButtonPopup | QStyleOptionToolButton.ToolButtonFeature.HasMenu)
        panel.subControls = QStyle.SubControl.SC_ToolButton
        style.drawComplexControl(QStyle.ComplexControl.CC_ToolButton, panel, p, button)
        enabled = bool(opt.state & QStyle.StateFlag.State_Enabled)
        inner = self.inner(button)
        # The icon, at the left.
        size = opt.icon.actualSize(opt.iconSize)
        icon = QRect(inner.left(), inner.center().y() + 1 - (size.height() + 1) // 2, size.width(), size.height())
        on = QIcon.State.On if opt.state & QStyle.StateFlag.State_On else QIcon.State.Off
        opt.icon.paint(p, icon, Qt.AlignmentFlag.AlignCenter, QIcon.Mode.Normal if enabled else QIcon.Mode.Disabled, on)
        # The label after it, and the arrow at the right.
        menu = self.has_menu(button)
        right = inner.right() - (LABEL_BUTTON_ARROW_SIZE + LABEL_BUTTON_ARROW_GAP if menu else 0)
        text = QRect(icon.right() + 1 + LABEL_BUTTON_GAP, inner.top(), right - icon.right() - LABEL_BUTTON_GAP, inner.height())
        flags = Qt.AlignmentFlag.AlignLeft.value | Qt.AlignmentFlag.AlignVCenter.value | Qt.TextFlag.TextShowMnemonic.value
        if not style.styleHint(QStyle.StyleHint.SH_UnderlineShortcut, opt, button):
            flags |= Qt.TextFlag.TextHideMnemonic.value
        p.setFont(opt.font)
        style.drawItemText(p, text, flags, opt.palette, enabled, opt.text, QPalette.ColorRole.ButtonText)
        if menu:
            name = 'down' if enabled else 'down-disabled'
            if (mode, name) not in self.arrows:
                self.arrows[mode, name] = QIcon(arrow_files(mode)[name])
            self.arrows[mode, name].paint(p, self.arrow_rect(button), Qt.AlignmentFlag.AlignCenter)
        p.end()


class TreeHover(QObject):
    '''The Tag browser's hover, painted under the rows as one rounded shape over a category's
    chevron and its name, or over a tag drawn in the chevron's place. A stylesheet's hover covers the name alone, and Qt draws the
    chevron's place apart from it. Nothing is painted while the theme is off.'''

    def __init__(self, view, chrome):
        super().__init__(view)
        self.view, self.chrome = view, chrome
        self.last = None  # the row painted as hovered: (top, height)
        view.viewport().installEventFilter(self)

    def eventFilter(self, obj, event):
        t = event.type()
        try:
            if t == QEvent.Type.Paint:
                self.paint()
            elif t in (QEvent.Type.MouseMove, QEvent.Type.HoverMove, QEvent.Type.Leave, QEvent.Type.HoverLeave):
                self.track()
        except Exception:
            import traceback

            traceback.print_exc()
        return False

    def hovered(self):
        'The hover shape, in the viewport, or None.'
        view = self.view
        viewport = view.viewport()
        if not self.chrome.mode or not viewport.underMouse():
            return None
        index = view.indexAt(viewport.mapFromGlobal(QCursor.pos()))
        if not index.isValid():
            return None
        r = view.visualRect(index)
        if r.isEmpty():
            return None
        if view.model().hasChildren(index) or drawn_aligned(index):
            r.setLeft(max(0, r.left() - view.indentation()))
        return r

    def track(self):
        # Qt repaints only the name of the row the pointer leaves: repaint the whole row, so
        # the chevron's place doesn't keep the hover.
        r = self.hovered()
        now = None if r is None else (r.top(), r.height())
        if now != self.last:
            viewport = self.view.viewport()
            for row in (self.last, now):
                if row is not None:
                    viewport.update(QRect(0, row[0], viewport.width(), row[1]))
            self.last = now

    def paint(self):
        r = self.hovered()
        self.last = None if r is None else (r.top(), r.height())
        if r is None:
            return
        p = QPainter(self.view.viewport())
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(tree_hover(self.chrome.mode)))
        p.drawRoundedRect(QRectF(r), TREE_HOVER_RADIUS, TREE_HOVER_RADIUS)
        p.end()


def patch_tree_hover(chrome):
    # calibre's hover in tree views is the selection color lightened: in dark mode brighter
    # than the selection itself, with the Tag browser's text in black on it. Lectrix's hover
    # is a faint tint.
    try:
        from calibre.gui2.palette import PaletteManager
    except Exception:
        return False
    original = PaletteManager.tree_view_hover_style
    if getattr(original, 'lectrix_themes', False):
        return True

    def tree_view_hover_style(self):
        mode = chrome.mode
        if not mode:
            return original(self)
        try:
            arrow = arrow_files(mode).__getitem__
        except Exception:
            import traceback

            traceback.print_exc()
            return original(self)
        return tree_hover_stylesheet(mode, arrow)

    tree_view_hover_style.lectrix_themes = True
    PaletteManager.tree_view_hover_style = tree_view_hover_style

    # Only where the Tag browser is loaded already (calibre's main window).
    view = sys.modules.get('calibre.gui2.tag_browser.view')
    delegate = getattr(view, 'TagDelegate', None)
    if delegate is not None and hasattr(delegate, 'text_color'):
        original_color = delegate.text_color

        def text_color(self, hover, palette):
            mode = chrome.mode
            if hover and mode:
                return QColor(hover_text(mode))
            return original_color(self, hover, palette)

        delegate.text_color = text_color

        # A tag with nothing inside it has no chevron: draw it over the chevron's empty place,
        # so its icon lines up under its category's. Clicks there reach it already, as Qt
        # gives a row's whole width to its item.
        # The box for renaming it opens there too.
        def aligned(self, option, index):
            if chrome.mode:
                try:
                    if drawn_aligned(index):
                        option = QStyleOptionViewItem(option)
                        r = QRect(option.rect)
                        r.setLeft(r.left() - self.tags_view.indentation())
                        option.rect = r
                except Exception:
                    import traceback

                    traceback.print_exc()
            return option

        original_paint = delegate.paint
        original_geometry = delegate.updateEditorGeometry

        def paint(self, painter, option, index):
            return original_paint(self, painter, aligned(self, option, index), index)

        def updateEditorGeometry(self, editor, option, index):
            return original_geometry(self, editor, aligned(self, option, index), index)

        delegate.paint = paint
        delegate.updateEditorGeometry = updateEditorGeometry
    return True


def edge_side(handle):
    "The side of a panel's handle that faces the book list: 'left', 'right', 'top' or 'bottom'."
    book_list = getattr(handle.parent(), 'book_list', None)
    if book_list is None:
        return None
    h, b = handle.geometry(), book_list.geometry()
    if handle.orientation is Qt.Orientation.Vertical:  # a handle between columns
        if b.left() > h.right():
            return 'right'
        return 'left' if b.right() < h.left() else None
    if b.top() > h.bottom():
        return 'bottom'
    return 'top' if b.bottom() < h.top() else None


def middle_line(rect, side, width):
    "A line along the middle of a handle, as long as the handle."
    if side in ('left', 'right'):
        return QRect(rect.left() + (rect.width() - width) // 2, rect.top(), width, rect.height())
    return QRect(rect.left(), rect.top() + (rect.height() - width) // 2, rect.width(), width)


def patch_panel_edges(chrome):
    # The handles between the main window's panels and the book list are drawn by calibre's
    # style as a bar with dots. Here they are the window's color, as the book list has an edge
    # of its own, with an accent line along them while the pointer is on one, as Lectrix's
    # side panes' resizers have.
    central = sys.modules.get('calibre.gui2.central')
    handle_class = getattr(central, 'SplitterHandle', None)
    if handle_class is None:
        return
    original = handle_class.paintEvent
    if getattr(original, 'lectrix_themes', False):
        return

    def paintEvent(self, event):
        mode = chrome.mode
        collapsed = min(self.width(), self.height()) <= getattr(self, 'COLLAPSED_SIZE', 2)
        side = None if mode is None or collapsed else edge_side(self)
        if side is None:
            return original(self, event)
        if not self.testAttribute(Qt.WidgetAttribute.WA_Hover):
            self.setAttribute(Qt.WidgetAttribute.WA_Hover)  # repaint as the pointer comes and goes
        colors = pane_edge(mode)
        p = QPainter(self)
        r = self.rect()
        p.fillRect(r, QColor(colors['pane']))
        if self.underMouse() or self.drag_start is not None:
            p.fillRect(middle_line(r, side, 2), QColor(colors['hover']))
        p.end()

    paintEvent.lectrix_themes = True
    handle_class.paintEvent = paintEvent


def is_cover_grid(widget):
    cls = type(widget)
    return cls.__name__ == 'GridView' and cls.__module__ == 'calibre.gui2.library.alternate_views'


class GridFrame(QWidget):
    """The cover grid's edge with round corners, drawn over it: the window's color outside the
    corners and a thin line, smoothed. calibre paints the grid's color, or its texture, itself,
    so an edge from the stylesheet, with room inside it, would show neither in that room. The
    pointer goes through it. Nothing is drawn while the theme is off."""

    def __init__(self, view, chrome):
        super().__init__(view)
        self.chrome = chrome
        self.pending = False  # a sync is waiting for the event loop
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        view.installEventFilter(self)
        for child in view.children():
            if child.isWidgetType() and child is not self:
                child.installEventFilter(self)
        self.sync()
        self.show()

    def sync(self):
        self.setGeometry(self.parentWidget().rect())
        self.raise_()

    def eventFilter(self, obj, event):
        t = event.type()
        view = self.parentWidget()
        if obj is view:
            if t == QEvent.Type.ChildAdded:
                child = event.child()
                if child.isWidgetType() and child is not self:
                    child.installEventFilter(self)
            wanted = t in (QEvent.Type.Resize, QEvent.Type.Show, QEvent.Type.LayoutRequest, QEvent.Type.ChildAdded)
        else:
            # The scrollbars' parts are raised over all else as they show.
            wanted = t in (QEvent.Type.Show, QEvent.Type.ZOrderChange)
        if wanted and not self.pending:
            # After Qt is done with the change.
            self.pending = True
            QTimer.singleShot(0, self.synced)
        return False

    def synced(self):
        self.pending = False
        self.sync()

    def paintEvent(self, event):
        mode = self.chrome.mode
        if mode is None:
            return
        colors = grid_frame(mode)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect())
        edge = QPainterPath()
        edge.addRoundedRect(r.adjusted(0.5, 0.5, -0.5, -0.5), GRID_FRAME_RADIUS, GRID_FRAME_RADIUS)
        whole = QPainterPath()
        whole.addRect(r)
        p.fillPath(whole.subtracted(edge), QColor(colors['outside']))
        pen = QPen(QColor(colors['line']))
        pen.setWidthF(1)
        p.strokePath(edge, pen)
        p.end()


def attach_grid_frame(view, chrome):
    if getattr(view, 'lectrix_themes_frame', None) is None:
        view.lectrix_themes_frame = GridFrame(view, chrome)
    else:
        view.lectrix_themes_frame.update()


GRID_OUTLINE = 2  # the width of the accent line round a selected cover in the cover grid
GRID_RADIUS = 8  # its corners, when calibre's covers have square ones


def patch_cover_grid(chrome):
    """calibre's cover grid fills the place of a selected cover, of one under the pointer and
    of the current one with its style's highlight, cut to the covers' round corners by a clip, which Qt doesn't
    smooth. While the theme is on, a selected cover has an accent line round its place instead,
    and one under the pointer a fainter one, smoothly drawn, with corners that follow the
    covers' (Look & feel's cover corner radius)."""
    views = sys.modules.get('calibre.gui2.library.alternate_views')
    delegate = getattr(views, 'CoverDelegate', None)
    if delegate is None:
        return
    original = delegate.paint
    if getattr(original, 'lectrix_themes', False):
        return

    def paint(self, painter, option, index):
        mode = chrome.mode
        selected = bool(option.state & QStyle.StateFlag.State_Selected)
        hovered = bool(option.state & QStyle.StateFlag.State_MouseOver)
        if mode is None:
            return original(self, painter, option, index)
        rect = QRectF(option.rect)
        # Without the states the style fills a cover's place for: selected, under the pointer,
        # and current (the focus), for which it gives a faint fill of the selection's color.
        plain = QStyleOptionViewItem(option)
        plain.state &= ~(QStyle.StateFlag.State_Selected | QStyle.StateFlag.State_MouseOver | QStyle.StateFlag.State_HasFocus)
        original(self, painter, plain, index)
        if not (selected or hovered):
            return
        r, relative = cover_radius()
        half = GRID_OUTLINE / 2
        line = rect.adjusted(half, half, -half, -half)
        color = QColor(grid_selection(mode))
        if not selected:
            color.setAlphaF(GRID_HOVER_ALPHA)
        pen = QPen(color)
        pen.setWidthF(GRID_OUTLINE)
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        if r > 0:
            # The cover is drawn this far inside the place, with these corners: the line's,
            # the gap further out, follow them, so the gap is as wide at the corners as along
            # the sides. In percent, Qt takes a corner as that much of half each side.
            margin = getattr(self, 'MARGIN', 4)
            gap = margin - half
            if relative:
                rx = r / 100 * (rect.width() - 2 * margin) / 2 + gap
                ry = r / 100 * (rect.height() - 2 * margin) / 2 + gap
            else:
                rx = ry = r + gap
            painter.drawRoundedRect(line, rx, ry)
        else:
            painter.drawRoundedRect(line, GRID_RADIUS, GRID_RADIUS)
        painter.restore()

    paint.lectrix_themes = True
    delegate.paint = paint


def cover_radius():
    "Look & feel's cover corner radius: (radius, whether in percent)."
    try:
        from calibre.gui2 import gprefs

        return gprefs['cover_corner_radius'], gprefs['cover_corner_radius_unit'] == '%'
    except Exception:
        return 0, False


def patch_cover_corners(chrome):
    """calibre rounds the corners of covers (in the cover grid, Book details, Edit metadata) by
    clipping them to a shape with round corners, in its clip_border_radius(). Qt smooths a clip
    only when the painter antialiases, which the cover grid's doesn't: its covers' corners were
    jagged. While the theme is on, the clip is made with antialiasing on, and the painter is put
    back as it was after. Modules that took the function by name get the new one too."""
    import contextlib

    gui2 = sys.modules.get('calibre.gui2')
    original = getattr(gui2, 'clip_border_radius', None)
    if original is None or getattr(original, 'lectrix_themes', False):
        return

    @contextlib.contextmanager
    def clip_border_radius(painter, rect):
        if chrome.mode is None:
            with original(painter, rect):
                yield
            return
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        try:
            with original(painter, rect):
                yield
        finally:
            painter.restore()

    clip_border_radius.lectrix_themes = True
    for module in list(sys.modules.values()):
        if getattr(module, 'clip_border_radius', None) is original:
            module.clip_border_radius = clip_border_radius


def patch_field_status(chrome):
    """calibre edges a field it has checked (the title and authors in Edit metadata, the
    search box) in green or red, in a stylesheet of the field's own with 3 px corners, which
    the theme's can't override. While the theme is on, the edge it gives has the fields' round
    corners and the theme's colors. Modules that took the function by name get the new one
    too."""
    widgets = sys.modules.get('calibre.gui2.widgets')
    original = getattr(widgets, 'stylesheet_for_lineedit', None)
    if original is None or getattr(original, 'lectrix_themes', False):
        return

    def stylesheet_for_lineedit(ok, selector='QLineEdit'):
        ans = original(ok, selector)
        if ok is None or not ans:
            return ans
        chrome.field_sheets[ans] = (ok, selector)
        mode = chrome.mode
        if mode is None:
            return ans
        ours = field_status_stylesheet(mode, ok, selector)
        chrome.field_sheets[ours] = (ok, selector)
        return ours

    stylesheet_for_lineedit.lectrix_themes = True
    stylesheet_for_lineedit.original = original
    for module in list(sys.modules.values()):
        if getattr(module, 'stylesheet_for_lineedit', None) is original:
            module.stylesheet_for_lineedit = stylesheet_for_lineedit


def update_field_status(chrome):
    "Give the fields edged by calibre as checked the edge of the mode, or calibre's own."
    if not chrome.field_sheets:
        return
    widgets = sys.modules.get('calibre.gui2.widgets')
    make = getattr(widgets, 'stylesheet_for_lineedit', None)
    if make is None:
        return
    for widget in QApplication.allWidgets():
        ss = widget.styleSheet()
        if ss and ss in chrome.field_sheets:
            wanted = make(*chrome.field_sheets[ss])
            if wanted != ss:
                widget.setStyleSheet(wanted)


# A Preferences card is this many pixels high, with the room round it: the icon, and up to
# two lines of text beside it.
PREFERENCE_CARD_HEIGHT = 70
PREFERENCE_ICON = 32  # calibre's icon size there
# Qt puts 4 px between a button's icon and its text: the icon gets this much blank space on
# its right for a wider gap.
PREFERENCE_ICON_GAP = 8
# What the text can't use of a card's width: its margin, edge and padding (as the stylesheet
# has them), the icon with its gap, and Qt's 4 px.
PREFERENCE_CARD_INSET = 2 * CARD_MARGIN + 2 + 24 + PREFERENCE_ICON + PREFERENCE_ICON_GAP + 4
QWIDGETSIZE_MAX = 16777215


def patch_preference_tiles(chrome):
    # calibre's Preferences shows its pages as flat buttons, a row to a category, each as wide
    # as a column of the window, with the name under the icon, and a line between categories.
    # With the theme on they are cards of one height with Lectrix's shadow, the name beside
    # the icon, so the rows line up as a grid of rectangles, and the lines go. The stylesheet
    # draws the cards, CardShadows their shadows.
    main = sys.modules.get('calibre.gui2.preferences.main')
    category = getattr(main, 'Category', None)
    original = getattr(category, 'update_button_widths', None)
    if original is None or getattr(original, 'lectrix_themes', False):
        return
    separator = getattr(main, 'SectionSeparator', None)
    shadows = CardShadows(chrome, category)

    def update_button_widths(self, available_width=None):
        original(self, available_width)
        mode = chrome.mode
        shadows.watch(self)
        if separator is not None:
            for line in self.findChildren(separator):
                line.setVisible(mode is None)
        for button, text in getattr(self, 'buttons', ()):
            if mode is not None:
                button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
                button.setFixedHeight(PREFERENCE_CARD_HEIGHT)
                set_card_icon(button, True)
                set_card_lift(button, True, chrome)
                button.setText(wrap_card_text(text, button.minimumWidth() - PREFERENCE_CARD_INSET, button.font()))
            else:
                button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
                button.setMinimumHeight(0)
                button.setMaximumHeight(QWIDGETSIZE_MAX)
                set_card_icon(button, False)
                set_card_lift(button, False)

    update_button_widths.lectrix_themes = True
    category.update_button_widths = update_button_widths

    browser = getattr(main, 'Browser', None)
    original_widths = getattr(browser, 'update_category_widths', None)
    if original_widths is None or getattr(original_widths, 'lectrix_themes', False):
        return

    def update_category_widths(self):
        # Before calibre shares the width out, so it shares what the new margins leave.
        try:
            align_preference_page(self, chrome.mode is not None)
        except Exception:
            import traceback

            traceback.print_exc()
        original_widths(self)

    update_category_widths.lectrix_themes = True
    browser.update_category_widths = update_category_widths


def wrap_card_text(text, width, font):
    """A Preferences card's name in lines that fit its width. Measured as Qt measures a line
    before it cuts it short with an ellipsis, which can come out a few pixels wider than
    calibre's measure."""
    def advance(line):
        layout = QTextLayout(line.replace('&&', '&'), font)
        layout.beginLayout()
        row = layout.createLine()
        if row.isValid():
            row.setLineWidth(1e6)  # one line, unbroken
        layout.endLayout()
        return row.naturalTextWidth() if row.isValid() else 0

    lines, line = [], ''
    for word in text.split():
        candidate = word if not line else line + ' ' + word
        if line and advance(candidate) > width:
            lines.append(line)
            line = word
        else:
            line = candidate
    if line:
        lines.append(line)
    return '\n'.join(lines) or text


def align_preference_page(browser, card):
    """Line the categories' names and the cards' edges up with the icon in the window's
    header while the theme is on, at the left and as far in at the right. calibre's margins
    come back when it is turned off."""
    container = browser.widget()
    layout = container.layout() if container is not None else None
    if layout is None:
        return
    categories = [w for w in getattr(browser, 'widgets', ()) if w.layout() is not None]
    saved = getattr(browser, 'lectrix_themes_margins', None)
    if not card:
        if saved is not None:
            browser.lectrix_themes_margins = None
            layout.setContentsMargins(saved)
            for category in categories:
                margins = getattr(category, 'lectrix_themes_margins', None)
                if margins is not None:
                    category.lectrix_themes_margins = None
                    category.layout().setContentsMargins(margins)
                category.label.setIndent(-1)
        return
    if saved is not None and not browser.isVisible():
        return  # a page is open, with its own icon in the header: keep the cards where they are
    dialog = browser.window()
    left = header_icon_left(dialog)
    if left is None:
        return  # the dialog is still being made: again when it is laid out
    # The page starts where the dialog's layout puts it, as the header does.
    side = max(0, left - dialog.layout().contentsMargins().left() - browser.frameWidth() - CARD_MARGIN)
    if saved is None:
        browser.lectrix_themes_margins = layout.contentsMargins()
    m = layout.contentsMargins()
    layout.setContentsMargins(0, m.top(), 0, m.bottom())
    for category in categories:
        cl = category.layout()
        if getattr(category, 'lectrix_themes_margins', None) is None:
            category.lectrix_themes_margins = cl.contentsMargins()
        m = cl.contentsMargins()
        cl.setContentsMargins(side, m.top(), side, m.bottom())
        # The name over the card's edge, not the room round the card.
        category.label.setIndent(CARD_MARGIN)


def header_icon_left(dialog):
    "Where the visible part of the icon in Preferences' header starts, from the dialog's left."
    bar = getattr(dialog, 'title_bar', None)
    icon = getattr(bar, 'icon', None)
    if icon is None or bar.layout() is None or dialog.layout() is None:
        return None
    left = dialog.layout().contentsMargins().left() + bar.layout().contentsMargins().left()
    size = getattr(icon, 'icon_size', icon.sizeHint().width())
    left += (icon.sizeHint().width() - size) // 2  # calibre centers it in its widget
    pixmap = getattr(icon, 'pixmap', None)
    if pixmap is not None and not pixmap.isNull():
        # Skip the clear columns at the icon's left.
        image = pixmap.toImage()
        clear = 0
        for x in range(image.width()):
            if any(image.pixelColor(x, y).alpha() > 64 for y in range(image.height())):
                break
            clear += 1
        scale = image.width() / size if size else 1
        left += round(clear / scale)
    return left


def set_card_icon(button, card):
    "Give a Preferences button its icon with blank space on the right, or its own icon back."
    action = button.defaultAction()
    if action is None:
        return
    if not card:
        if getattr(button, 'lectrix_themes_icon', None) is not None:
            button.lectrix_themes_icon = None
            button.setIcon(action.icon())
            button.setIconSize(QSize(PREFERENCE_ICON, PREFERENCE_ICON))
        return
    dpr = button.devicePixelRatioF()
    if getattr(button, 'lectrix_themes_icon', None) == dpr:
        return
    size = PREFERENCE_ICON
    pixmap = QPixmap(round((size + PREFERENCE_ICON_GAP) * dpr), round(size * dpr))
    pixmap.setDevicePixelRatio(dpr)
    pixmap.fill(Qt.GlobalColor.transparent)
    p = QPainter(pixmap)
    action.icon().paint(p, QRect(0, 0, size, size))
    p.end()
    button.setIcon(QIcon(pixmap))
    button.setIconSize(QSize(size + PREFERENCE_ICON_GAP, size))
    button.lectrix_themes_icon = dpr


def bezier(points):
    "A CSS cubic-bezier() as a Qt easing curve."
    curve = QEasingCurve(QEasingCurve.Type.BezierSpline)
    x1, y1, x2, y2 = points
    curve.addCubicBezierSegment(QPointF(x1, y1), QPointF(x2, y2), QPointF(1, 1))
    return curve


class CardMotion(QObject):
    """A Preferences card's motion, eased toward what the pointer asks for as Lectrix's
    transitions are: how far it is lifted, how far it has sunk on a press, how far its shadow
    and edge have gone from rest to hover, and the ripples of its presses."""

    def __init__(self, button, page):
        super().__init__(button)
        self.button, self.page = button, page
        self.hovered = False
        self.focused = False  # by the keyboard
        self.lift = 0.0  # px
        self.scale = 1.0
        self.raised = 0.0  # 0 the resting shadow and edge, 1 the hover ones
        self.ripples = []  # [x, y, progress from 0 to 1], in the button
        self.animations = {name: self.animation(name) for name in ('lift', 'scale', 'raised')}
        button.pressed.connect(self.retarget)
        button.released.connect(self.retarget)

    def animation(self, name):
        a = QVariantAnimation(self)
        a.setDuration(CARD_MOTION_MS)
        a.setEasingCurve(bezier(CARD_EASE))
        a.valueChanged.connect(lambda value: self.moved(name, value))
        return a

    def moved(self, name, value):
        setattr(self, name, float(value))
        self.repaint()

    def repaint(self):
        self.button.update()
        pos = self.button.mapTo(self.page, QPoint(0, 0))
        reach = 48  # past the button, for the hover shadow
        self.page.update(QRect(pos, self.button.size()).adjusted(-reach, -reach, reach, reach))

    @property
    def moving(self):
        return any(a.state() == QVariantAnimation.State.Running for a in self.animations.values())

    def retarget(self):
        down = self.button.isDown()
        lit = self.hovered or self.focused  # Lectrix: :hover or :focus-visible
        state = 'pressed' if down else 'hover' if lit else 'rest'
        targets = {
            'lift': float(CARD_LIFT[state]),
            'scale': CARD_PRESSED_SCALE if down else 1.0,
            'raised': 1.0 if state != 'rest' else 0.0,
        }
        for name, target in targets.items():
            a = self.animations[name]
            current = getattr(self, name)
            if a.state() == QVariantAnimation.State.Running and a.endValue() == target:
                continue
            a.stop()
            if current != target:
                a.setStartValue(current)
                a.setEndValue(target)
                a.start()

    def ripple(self, x, y):
        "Send a ripple out from where the card was pressed."
        ripple = [x, y, 0.0]
        self.ripples.append(ripple)
        a = QVariantAnimation(self)
        a.setDuration(CARD_RIPPLE_MS)
        a.setEasingCurve(bezier(CSS_EASE_OUT))
        a.setStartValue(0.0)
        a.setEndValue(1.0)

        def step(value):
            ripple[2] = float(value)
            self.button.update()

        def done():
            if ripple in self.ripples:
                self.ripples.remove(ripple)
            self.button.update()
            a.deleteLater()

        a.valueChanged.connect(step)
        a.finished.connect(done)
        a.start()


class CardLift(QGraphicsEffect):
    """Draws a Preferences card as its CardMotion has it: lifted and sunk, smoothly while it
    moves and on whole pixels at rest so the text is sharp, with its ripples and its edge."""

    def __init__(self, button, chrome):
        super().__init__(button)
        self.chrome = chrome

    def draw(self, painter):
        button = self.parent()
        motion = getattr(button, 'lectrix_themes_motion', None)
        mode = self.chrome.mode
        if motion is None or mode is None:
            self.drawSource(painter)
            return
        card = QRectF(button.rect()).adjusted(CARD_MARGIN, CARD_MARGIN, -CARD_MARGIN, -CARD_MARGIN)
        lift, scale = motion.lift, motion.scale
        dpr = button.devicePixelRatioF()
        if not motion.moving:
            lift = round(lift * dpr) / dpr
        # The card is drawn from its image, never with drawSource(): after that the painter
        # can't be used for the edge. No save() and restore() either, as Qt paints the card
        # through this same painter: what is changed is put back by hand.
        world = QTransform(painter.worldTransform())  # a copy: Qt gives the painter's own
        hints = painter.renderHints()
        c = card.center()
        move = QTransform()
        move.translate(c.x(), c.y() - lift)
        move.scale(scale, scale)
        move.translate(-c.x(), -c.y())
        pixmap, offset = self.sourcePixmap(Qt.CoordinateSystem.DeviceCoordinates, QGraphicsEffect.PixmapPadMode.NoPad)
        if not pixmap.isNull():
            inverse, ok = world.inverted()
            painter.setWorldTransform(inverse * move * world if ok else QTransform())
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, motion.moving or scale != 1)
            painter.drawPixmap(QPointF(offset), pixmap)
        painter.setWorldTransform(move * world)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        outline = QPainterPath()
        outline.addRoundedRect(card, 12, 12)
        r, g, b, a = CARD_RIPPLE
        for x, y, t in motion.ripples:
            radius = CARD_RIPPLE_DOT / 2 * CARD_RIPPLE_GROWTH * t
            dot = QPainterPath()
            dot.addEllipse(QPointF(x, y), radius, radius)
            opacity = a * CARD_RIPPLE_OPACITY * (1 - t)
            painter.fillPath(dot.intersected(outline), QColor(r, g, b, round(255 * opacity)))
        pen = QPen(QColor(card_edge(mode, motion.raised)))
        pen.setWidthF(1)
        edge = QPainterPath()
        edge.addRoundedRect(card.adjusted(0.5, 0.5, -0.5, -0.5), 11.5, 11.5)
        painter.strokePath(edge, pen)
        painter.setWorldTransform(world)
        painter.setRenderHints(hints)


def set_card_lift(button, card, chrome=None):
    "Give a Preferences button the effect that moves and edges it, or take it away."
    effect = button.graphicsEffect()
    if card:
        if effect is None:
            button.setGraphicsEffect(CardLift(button, chrome))
    elif isinstance(effect, CardLift):
        button.setGraphicsEffect(None)


def shadow_image(width, height, shadow, dpr):
    """A CSS box-shadow of a width x height box, as an image reaching shadow_extent() past the
    box on each side. A blurred box is its blur across times its blur down, so a gradient
    across, cut by a gradient down, draws it."""
    x, y, blur, spread, (r, g, b, a) = shadow
    pad = shadow_extent(shadow)
    w, h = width + 2 * pad, height + 2 * pad
    image = QImage(max(1, round(w * dpr)), max(1, round(h * dpr)), QImage.Format.Format_ARGB32_Premultiplied)
    image.setDevicePixelRatio(dpr)
    image.fill(Qt.GlobalColor.transparent)
    sigma = blur / 2
    across = QLinearGradient(0, 0, w, 0)
    for t, v in shadow_profile(w, pad + x - spread, pad + x + width + spread, sigma, max(16, w // 3)):
        across.setColorAt(t, QColor(r, g, b, round(255 * a * v)))
    down = QLinearGradient(0, 0, 0, h)
    for t, v in shadow_profile(h, pad + y - spread, pad + y + height + spread, sigma, max(16, h // 3)):
        down.setColorAt(t, QColor(0, 0, 0, round(255 * v)))
    p = QPainter(image)
    p.fillRect(QRectF(0, 0, w, h), across)
    p.setCompositionMode(QPainter.CompositionMode.CompositionMode_DestinationIn)
    p.fillRect(QRectF(0, 0, w, h), down)
    p.end()
    return image, pad


class CardShadows(QObject):
    """Paints the shadows of the Preferences cards on the page behind them, where nothing
    between the cards clips them, and starts a card's motion as it is hovered."""

    def __init__(self, chrome, category):
        super().__init__(chrome)
        self.chrome = chrome
        self.category = category
        self.images = {}

    def watch(self, category):
        page = category.parentWidget()
        if page is None or isinstance(page, QAbstractScrollArea):
            return  # not in the page yet: calibre puts it there after making it
        if not getattr(page, 'lectrix_themes_shadows', False):
            page.lectrix_themes_shadows = True
            page.installEventFilter(self)
        for button, _ in getattr(category, 'buttons', ()):
            if getattr(button, 'lectrix_themes_motion', None) is None:
                button.lectrix_themes_motion = CardMotion(button, page)
                button.installEventFilter(self)
        page.update()

    def eventFilter(self, obj, event):
        t = event.type()
        if t == QEvent.Type.Paint and getattr(obj, 'lectrix_themes_shadows', False):
            mode = self.chrome.mode
            if mode is not None:
                try:
                    self.paint(obj, mode)
                except Exception:
                    import traceback

                    traceback.print_exc()
        elif isinstance(obj, QToolButton):
            motion = getattr(obj, 'lectrix_themes_motion', None)
            if motion is None or self.chrome.mode is None:
                return False
            if t in (QEvent.Type.Enter, QEvent.Type.Leave):
                motion.hovered = t == QEvent.Type.Enter
                motion.retarget()
            elif t in (QEvent.Type.FocusIn, QEvent.Type.FocusOut):
                # Lit only when Tab brought the focus, as :focus-visible is, not when the window
                # opened with the focus on it.
                keyboard = event.reason() in (Qt.FocusReason.TabFocusReason, Qt.FocusReason.BacktabFocusReason)
                motion.focused = t == QEvent.Type.FocusIn and keyboard
                motion.retarget()
            elif t == QEvent.Type.MouseButtonPress and event.button() == Qt.MouseButton.LeftButton:
                pos = event.position()
                motion.ripple(pos.x(), pos.y())
            elif t == QEvent.Type.KeyPress and event.key() == Qt.Key.Key_Space and not event.isAutoRepeat():
                c = QRectF(obj.rect()).center()
                motion.ripple(c.x(), c.y())
        return False

    def paint(self, page, mode):
        dpr = page.devicePixelRatioF()
        p = QPainter(page)
        for category in page.findChildren(self.category):
            for button, _ in getattr(category, 'buttons', ()):
                if not button.isVisible():
                    continue
                w = button.width() - 2 * CARD_MARGIN
                h = button.height() - 2 * CARD_MARGIN
                if w <= 0 or h <= 0:
                    continue
                motion = getattr(button, 'lectrix_themes_motion', None)
                lift = motion.lift if motion is not None else 0
                raised = motion.raised if motion is not None else 0
                shadow = card_shadow(mode, raised)
                if raised in (0, 1):  # kept: the two shadows a card rests at
                    key = (w, h, shadow, dpr)
                    if key not in self.images:
                        if len(self.images) > 64:
                            self.images.clear()
                        self.images[key] = shadow_image(w, h, shadow, dpr)
                    image, pad = self.images[key]
                else:
                    image, pad = shadow_image(w, h, shadow, dpr)
                pos = button.mapTo(page, QPoint(0, 0))
                top = pos.y() + CARD_MARGIN - lift
                p.drawImage(QPointF(pos.x() + CARD_MARGIN - pad, top - pad), image)
        p.end()


def refresh_preference_tiles(app):
    "Resize an open Preferences' buttons, and set its margins, when the theme is turned on or off."
    main = sys.modules.get('calibre.gui2.preferences.main')
    category = getattr(main, 'Category', None)
    browser = getattr(main, 'Browser', None)
    if category is None:
        return
    for top in app.topLevelWidgets():
        if browser is not None:
            browsers = top.findChildren(browser)
            for widget in browsers:
                try:
                    widget.update_category_widths()  # the categories' buttons too
                except Exception:
                    pass
            if browsers:
                continue
        for widget in top.findChildren(category):
            try:
                widget.update_button_widths()
            except Exception:
                pass


# Lectrix's interface font, in the plugin's zip (see tools/subset_fonts.py).
FONT_FAMILY = 'Google Sans Text'
FONT_FILES = tuple(f'fonts/GoogleSansText-{style}.ttf' for style in ('Regular', 'Italic', 'Bold', 'BoldItalic'))


def load_font(app):
    "Add the plugin's font to calibre's from its zip, once. Whether calibre has it."
    loaded = getattr(app, 'lectrix_themes_font_loaded', None)
    if loaded is not None:
        return loaded
    loaded = FONT_FAMILY in QFontDatabase.families()
    read = globals().get('get_resources')  # calibre gives it to the modules of a plugin's zip
    if not loaded and read is not None:
        try:
            for data in read(list(FONT_FILES)).values():
                if data and QFontDatabase.addApplicationFontFromData(data) != -1:
                    loaded = True
        except Exception:
            import traceback

            traceback.print_exc()
    app.lectrix_themes_font_loaded = loaded
    return loaded


def font_key(info):
    "A font as calibre saves it, (family, size, weight, italic), made comparable."
    family, size, weight, italic = info[:4]
    return str(family), int(size), int(getattr(weight, 'value', weight)), bool(italic)


def picked_font(app, gprefs):
    """The interface font picked in Look & feel, or None. calibre's own default doesn't count:
    it gets saved by pressing OK there without choosing anything."""
    saved = gprefs['font']
    if saved is None:
        return None
    ours = getattr(app, 'lectrix_themes_font', None)
    default = ours[1] if ours is not None else getattr(app, 'original_font', None)
    try:
        if default is not None and font_key(saved) == font_key(default):
            return None
    except Exception:
        pass
    return saved


def update_font(app, enabled):
    '''Make Lectrix's font calibre's interface font while the theme is on, unless one was picked
    in Look & feel, and calibre's default too, which Look & feel shows. Put back what was there
    when the theme is turned off.'''
    from calibre.gui2 import gprefs

    ours = getattr(app, 'lectrix_themes_font', None)  # (the font before, calibre's default before)
    wanted = enabled and picked_font(app, gprefs) is None and load_font(app)
    if wanted and ours is None:
        before = QFont(QApplication.font())
        font = QFont(before)
        font.setFamilies([FONT_FAMILY])
        # Drawn as browsers draw it, Lectrix's among them: smoothed in grey and unhinted.
        # ClearType's colored edges, made for Windows' own fonts, make its letters look off.
        font.setStyleStrategy(QFont.StyleStrategy.NoSubpixelAntialias)
        font.setHintingPreference(QFont.HintingPreference.PreferNoHinting)
        original = getattr(app, 'original_font', None)
        app.lectrix_themes_font = (before, original)
        if original is not None:
            app.original_font = (FONT_FAMILY,) + tuple(original[1:])
        QApplication.setFont(font)
    elif not wanted and ours is not None:
        before, original = ours
        app.lectrix_themes_font = None
        if original is not None:
            app.original_font = original
        if QApplication.font().family() == FONT_FAMILY:
            QApplication.setFont(before)


def install():
    app = QApplication.instance()
    if app is None or not hasattr(app, 'palette_changed'):
        return None
    existing = getattr(app, 'lectrix_themes_chrome', None)
    if existing is not None:
        return existing
    chrome = Chrome(app)
    app.lectrix_themes_chrome = chrome
    patch_panel_edges(chrome)
    patch_preference_tiles(chrome)
    patch_field_status(chrome)
    patch_cover_grid(chrome)
    patch_cover_corners(chrome)
    if patch_tree_hover(chrome):
        # Views that use the hover style restyle themselves on this signal.
        app.palette_changed.emit()
    else:
        chrome.refresh()
    return chrome


def restyle():
    'Apply a change of the setting at once: everything listening restyles on this signal.'
    app = QApplication.instance()
    if app is not None and hasattr(app, 'palette_changed'):
        app.palette_changed.emit()
