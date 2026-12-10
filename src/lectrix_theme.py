# Lectrix's light and dark themes for calibre: every color in one place.
#
# The values are Lectrix's design tokens (lectrix/src/app.css): Neo's light theme and its
# Midnight dark theme, tinted toward Lectrix blue, the Lectrix blue accent, and Neo's named
# colors. build.py writes the palette file from here, and both plugins carry a copy of this
# module. Everything below is given per mode: 'light' or 'dark'.

MODES = ('light', 'dark')

TOKENS = {
    'light': {
        'chrome': '#f2f4f7',  # title bar, toolbars and panes
        'surface': '#f9fafb',  # lists, fields, the editor
        'menu': '#e4e9f1',  # menus, tooltips
        'raised': '#f9fafb',  # cards
        'card_hover_line': '#6fa3ef',  # a card's edge under the pointer
        'tab_active': '#f9fafb',  # the selected tab, a raised pill
        'tab_active_line': '#ccd3dd',  # its ring, in the light theme only
        'button': '#f2f4f7',
        'button_hover': '#e4e9f1',
        'line': '#ccd3dd',
        'line_strong': '#bec5cf',
        'fg': '#22252a',
        'fg_muted': '#505762',
        'fg_strong': '#121417',  # headings and titles
        'accent': '#2f5daa',
        'accent_fg': '#ffffff',  # text on the accent
        'danger': '#c9303a',
        # Neo's named colors, deepened here to 4.5:1 on the surface for text in the editor.
        'blue': '#4c71c0',
        'pink': '#bf4385',
        'green': '#0a842f',
        'orange': '#b55719',
        'purple': '#6f55f1',
        'teal': '#207e87',
        'diff_inserted': '#136429',
        'diff_deleted': '#a61f1f',
    },
    'dark': {
        'chrome': '#131416',
        'surface': '#0c0d0e',
        'menu': '#1c1e22',
        'raised': '#1c1e22',
        'card_hover_line': '#6fa3ef',
        'tab_active': '#2a2f37',
        'tab_active_line': '#2a2f37',
        'button': '#262a31',
        'button_hover': '#2a2f37',
        'line': '#303540',
        'line_strong': '#3a404a',
        'fg': '#a9b0bc',
        'fg_muted': '#929baa',
        'fg_strong': '#e1e5ea',
        'accent': '#6fa3ef',
        'accent_fg': '#0f1a33',
        'danger': '#e85a5f',
        'blue': '#7ab0f7',
        'pink': '#ff97cf',
        'green': '#22d0a2',
        'orange': '#ed8b4f',
        'purple': '#9580ff',
        'teal': '#3eb4bf',
        'diff_inserted': '#4ac26b',
        'diff_deleted': '#f47067',
    },
}

# Blends that CSS works out with color-mix() or opacity, precomputed for Qt.
BLENDS = {
    'light': {
        'selected': '#d3dceb',  # --lectrix-row-selected (accent at 16%) on the chrome
        'hover_surface': '#e1e7f1',  # --lectrix-hover (rgb(77 116 179 / 0.14)) on each background
        'hover_menu': '#cfd9e8',
        'hover_chrome': '#dbe2ed',
        'disabled': '#94979b',  # the text at 45% opacity on the chrome
        'button_disabled': '#f2f4f7',  # the button at 45% opacity on the chrome
        'accent_hover': '#294e8d',  # --lectrix-accent-hover: 80% accent, toward the strong text
        'accent_disabled': '#9ab0d4',  # the accent at 45% opacity on the chrome
        'text_selection': '#b8c8e1',  # --lectrix-selection (accent at 32%) on the surface
        'emphasis': '#e4e9f1',  # a matching bracket, a non-breaking space in the editor
        'line_number': '#8a8c90',
        'comment': '#6d7073',
        'diff_deleted_bg': '#f6dedf',
        'diff_inserted_bg': '#d9ecde',
        'diff_replaced_bg': '#e1e7f1',
    },
    'dark': {
        'selected': '#222b39',
        'hover_surface': '#1d2024',
        'hover_menu': '#2b2f36',
        'hover_chrome': '#23262b',
        'disabled': '#565a61',
        'button_disabled': '#1c1e22',
        'accent_hover': '#86b0ee',
        'accent_disabled': '#3c5478',
        'text_selection': '#2c3d56',
        'emphasis': '#2a2f37',
        'line_number': '#666a71',
        'comment': '#72777f',
        'diff_deleted_bg': '#311d1c',
        'diff_inserted_bg': '#162a1d',
        'diff_replaced_bg': '#1c2532',
    },
}


def palette(mode):
    "calibre's palette (Preferences > Look & feel > Adjust colors) for a mode."
    T, B = TOKENS[mode], BLENDS[mode]
    ans = {
        'Window': T['chrome'],
        'Base': T['surface'],
        'AlternateBase': T['chrome'],
        'Button': T['button'],
        'ToolTipBase': T['menu'],
        'Highlight': B['selected'],
        'Accent': T['accent'],
        'WindowText': T['fg'],
        'Text': T['fg'],
        'ButtonText': T['fg'],
        'ToolTipText': T['fg'],
        'PlaceholderText': T['fg_muted'],
        'HighlightedText': T['fg_strong'],
        'BrightText': T['fg_strong'],
        'Link': T['accent'],
        'LinkVisited': T['purple'],
    }
    for key in [k for k in ans if 'Text' in k]:
        ans[key + '-disabled'] = B['disabled']
    return ans


def palette_version():
    'Changes whenever a palette color does, so the plugin knows to apply the palettes again.'
    import hashlib
    import json

    data = json.dumps({mode: palette(mode) for mode in MODES}, sort_keys=True)
    return hashlib.sha1(data.encode('utf-8')).hexdigest()[:12]


def colorref(hex_color):
    'A #rrggbb color as a Windows COLORREF (0x00bbggrr).'
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    return r | (g << 8) | (b << 16)


def popup_edge(mode):
    "The edge of menus and dropdown lists, which Windows 11 rounds as Lectrix's menus are."
    return {'border': TOKENS[mode]['line_strong']}


GRID_FRAME_RADIUS = 8  # the cover grid's corners, as the book list's


def grid_frame(mode):
    """The cover grid's edge, which chrome.py draws over it: the window's color outside its round
    corners, and the line, as the book list's edge."""
    T = TOKENS[mode]
    return {'outside': T['chrome'], 'line': T['line']}


# The line round a cover in the cover grid under the pointer: the accent, this opaque.
GRID_HOVER_ALPHA = 0.45


def grid_selection(mode):
    "The line round a selected cover in the cover grid, and round one under the pointer, fainter."
    return TOKENS[mode]['accent']


def title_bar(mode):
    'The Windows title bar, for every calibre window.'
    T = TOKENS[mode]
    return {'caption': T['chrome'], 'text': T['fg_strong'], 'border': T['line']}


def pane_edge(mode):
    '''The handle between a side panel and the book list: the panel's color, and the accent
    line of Lectrix's side panes' resizers under the pointer. The line color is the toolbar
    dividers'.'''
    T = TOKENS[mode]
    return {'pane': T['chrome'], 'line': T['line'], 'hover': T['accent']}


# Scrollbars are WebView2's thin ones, as Lectrix shows them: no track, a thumb in the text
# color at 35% (70% under the pointer), and a small triangle at each end.
SCROLL_THUMB_ALPHA = 0.35
SCROLL_THUMB_HOVER_ALPHA = 0.7


def rgba(hex_color, alpha):
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    return f'rgba({r}, {g}, {b}, {alpha})'


# Arrows for dropdowns, number fields, sorted columns and scrollbars, and the tick and dash
# of checkboxes: Qt stylesheets need image files, which chrome.py writes to calibre's cache
# folder.
ARROWS = {
    'down': 'M3 6l5 5 5-5',
    'up': 'M3 10l5-5 5 5',
}
SCROLL_ARROWS = {
    'scroll-up': 'M0 5.25L3 0.75L6 5.25Z',
    'scroll-down': 'M0 0.75L3 5.25L6 0.75Z',
    'scroll-left': 'M5.25 0L0.75 3L5.25 6Z',
    'scroll-right': 'M0.75 0L5.25 3L0.75 6Z',
}
CHECKS = {
    'check': 'M3.5 8.5l3 3 6-7',
    'partial': 'M4 8h8',
}
MENU_CHECK_SCALE = 0.75  # a menu item's tick, to a checkbox's
# The Tag browser's chevrons: Lucide's chevron-right and chevron-down, on its 24 px grid.
CHEVRONS = {
    'chevron-right': 'm9 18 6-6-6-6',
    'chevron-down': 'm6 9 6 6 6-6',
}
CHEVRON_WIDTH = 10


def arrow_images(mode):
    "Every image of a mode, as {name: svg}, for names such as 'down', 'up-disabled' and 'check'."
    T, B = TOKENS[mode], BLENDS[mode]
    ans = {}
    for name, path in ARROWS.items():
        for suffix, color in (('', T['fg_muted']), ('-disabled', B['disabled'])):
            ans[name + suffix] = (
                '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16">'
                f'<path d="{path}" fill="none" stroke="{color}" stroke-width="1.6" '
                'stroke-linecap="round" stroke-linejoin="round"/></svg>'
            )
    for name, path in SCROLL_ARROWS.items():
        ans[name] = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="6" height="6" viewBox="0 0 6 6">'
            f'<path d="{path}" fill="{T["fg"]}" fill-opacity="{SCROLL_THUMB_ALPHA}"/></svg>'
        )
    for name, path in CHECKS.items():
        ans[name] = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16">'
            f'<path d="{path}" fill="none" stroke="{T["accent_fg"]}" stroke-width="2" '
            'stroke-linecap="round" stroke-linejoin="round"/></svg>'
        )
    # A menu item's check mark, as Lectrix's menus show one: the tick alone, in the text color.
    # Smaller than a checkbox's, in the middle of the same room, with a line as thick.
    tick, scale = CHECKS['check'], MENU_CHECK_SCALE
    for suffix, color in (('', T['fg']), ('-disabled', B['disabled'])):
        ans['menu-check' + suffix] = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16">'
            f'<g transform="translate(8 8) scale({scale}) translate(-8 -8)">'
            f'<path d="{tick}" fill="none" stroke="{color}" stroke-width="{1.6 / scale:.2f}" '
            'stroke-linecap="round" stroke-linejoin="round"/></g></svg>'
        )
    for name, path in CHEVRONS.items():
        # At Lectrix's 16 px, cut down to the 10 px the chevrons take up, so nothing empty
        # sits between a chevron and its category.
        ans[name] = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{CHEVRON_WIDTH}" height="16" viewBox="5 0 15 24">'
            f'<path d="{path}" fill="none" stroke="{T["fg_muted"]}" stroke-width="2" '
            'stroke-linecap="round" stroke-linejoin="round"/></svg>'
        )
    return ans


# The shadows of Lectrix's tool cards, as CSS box-shadows: (x, y, blur, spread, (r, g, b, a)).
# At rest --lectrix-shadow-rest, a soft glow under the card; under the pointer, and pressed,
# --lectrix-shadow-hover.
CARD_SHADOWS = {
    'light': {
        'rest': (0, 6, 20, -10, (15, 37, 88, 0.1)),
        'hover': (0, 8, 24, 0, (15, 37, 88, 0.14)),
    },
    'dark': {
        'rest': (0, 6, 20, -10, (0, 0, 0, 0.5)),
        'hover': (0, 8, 24, 0, (0, 0, 0, 0.55)),
    },
}
# A card lifts this many pixels under the pointer, and pressed (translateY(-3px), (-1px)),
# and pressed it sinks back a little (scale(0.98)).
CARD_LIFT = {'rest': 0, 'hover': 3, 'pressed': 1}
CARD_PRESSED_SCALE = 0.98
# The ripple a press sends across a card (--lectrix-ripple, in both modes): a 10 px dot where
# it was pressed, grown 48 times as it fades from 55% (--lectrix-duration-slow, ease-out).
CARD_RIPPLE = (111, 163, 239, 0.35)
CARD_RIPPLE_DOT = 10
CARD_RIPPLE_GROWTH = 48
CARD_RIPPLE_OPACITY = 0.55
CARD_RIPPLE_MS = 400
CSS_EASE_OUT = (0, 0, 0.58, 1)
# How a card moves between them, and its shadow changes: --lectrix-duration-base and
# --lectrix-ease-out, a cubic-bezier().
CARD_MOTION_MS = 250
CARD_EASE = (0.2, 0.8, 0.2, 1)
# The room round a card: half of the 12 px gap between Lectrix's cards.
CARD_MARGIN = 6

# How far a toolbar button's menu arrow sits from the bottom of the part it is drawn in, to
# line up with the label under the icon.
TOOLBAR_ARROW_DROP = 6
TOOLBAR_ARROW_ROOM = 12  # the arrow's room, on each side of such a button
TOOLBAR_ARROW_PULL = 4  # how far the arrow is drawn in toward the label
TOOLBAR_ARROW_GAP = 4  # between a label and its arrow, where chrome.py draws the arrow
TOOLBAR_ARROW_SIZE = 10
# How far a label and its arrow are moved right together, from where they would be centered:
# the thin arrow looks lighter than its room, so the label looked left of the icon.
TOOLBAR_ARROW_NUDGE = 3
TOOLBAR_BUTTON_INSET = 3  # a toolbar button's edge and padding, top and bottom

# A button with an icon and its label beside it, outside the toolbar, as chrome.py paints it:
# its padding at each side, the gap between icon and label, and the room of the arrow of one
# with a menu, at its right, after the label.
LABEL_BUTTON_PADDING = 8
LABEL_BUTTON_GAP = 6
LABEL_BUTTON_ARROW_GAP = 6
LABEL_BUTTON_ARROW_SIZE = 10
LABEL_BUTTON_QT_GAP = 4  # the gap Qt sizes such a button for

COMMENTS_PADDING = 8  # the room round the comments editor's buttons and text box


def label_button_padding(menu):
    "The stylesheet's padding of such a button: room for what chrome.py paints more than Qt."
    right = LABEL_BUTTON_PADDING + LABEL_BUTTON_GAP - LABEL_BUTTON_QT_GAP
    if menu:
        right += LABEL_BUTTON_ARROW_GAP + LABEL_BUTTON_ARROW_SIZE
    return f'3px {right}px 3px {LABEL_BUTTON_PADDING}px'

# The sections of Look & feel, as the groups of Lectrix's Settings: rows 32 px high with a
# 16 px icon and 2 px between them. Their padding (top and bottom, sides), and Qt's room round
# each row, which is half the gap.
SECTION_PADDING = (7, 8)
SECTION_ICON = 16
SECTION_SPACING = 1


def field_status_stylesheet(mode, ok, selector):
    '''The edge calibre gives a field it has checked, such as the title in Edit metadata: green
    when it is fine, red when not. calibre's is 2 px with 3 px corners; this one has the fields'
    round corners and the theme's colors, and gives back in the padding the pixel the wider edge
    takes, as an open dropdown does.'''
    T = TOKENS[mode]
    color = T['green'] if ok else T['danger']
    padding = {'QLineEdit': '2px 5px', 'QComboBox': '2px 5px 2px 7px'}.get(selector)
    pad = f' padding: {padding};' if padding else ''
    return f'{selector} {{ border: 2px solid {color}; border-radius: 6px;{pad} }}'


def stylesheet(mode, arrow, system_corners=False):
    '''Added to calibre's own stylesheet. arrow(name) gives an arrow's image path, for the
    names arrow_images() gives. system_corners: Windows rounds the tooltips' windows, so their
    box is square.'''
    T, B = TOKENS[mode], BLENDS[mode]
    return f'''
/* Fields: the surface with a thin edge, a step stronger under the pointer, the accent when
   focused. */
QLineEdit, QAbstractSpinBox, QComboBox {{
    background-color: {T['surface']};
    color: {T['fg']};
    border: 1px solid {T['line']};
    border-radius: 6px;
    padding: 3px 6px;
    selection-background-color: {B['text_selection']};
    selection-color: {T['fg_strong']};
}}
QLineEdit:hover, QAbstractSpinBox:hover, QComboBox:hover {{
    border-color: {T['line_strong']};
}}
QLineEdit:focus, QAbstractSpinBox:focus, QComboBox:focus, QComboBox:on {{
    border-color: {T['accent']};
}}
QLineEdit:disabled, QAbstractSpinBox:disabled, QComboBox:disabled {{
    color: {B['disabled']};
    border-color: {T['line']};
}}
/* The text box inside an editable dropdown or a number field: the outer box has the edge. */
QComboBox QLineEdit, QAbstractSpinBox QLineEdit {{
    background-color: transparent;
    border: none;
    border-radius: 0;
    padding: 0;
}}
/* Dropdowns, as Lectrix's: one you can't type in is a button showing the choice, a step
   lighter under the pointer. Open, a dropdown has a 2 px accent edge, and so does one you
   type in while it has the focus, as Lectrix's fields do. The padding gives back the pixel
   the edge takes. The list opens below, rather than over the dropdown with the choice on
   top. */
QComboBox {{
    padding: 3px 6px 3px 8px;
    combobox-popup: 0;
}}
QComboBox:!editable {{
    background-color: {T['button']};
}}
QComboBox:!editable:hover {{
    background-color: {T['button_hover']};
}}
QComboBox:!editable:disabled {{
    background-color: {B['button_disabled']};
}}
QComboBox:on, QComboBox:editable:focus {{
    border: 2px solid {T['accent']};
    padding: 2px 5px 2px 7px;
}}
/* Editing a cell in a list: no room for padding, round corners or a wider edge. */
QAbstractItemView QLineEdit, QAbstractItemView QAbstractSpinBox, QAbstractItemView QComboBox,
QAbstractItemView QComboBox:on, QAbstractItemView QComboBox:editable:focus {{
    border-width: 1px;
    border-radius: 0;
    padding: 0 2px;
}}
QComboBox::drop-down {{
    subcontrol-origin: padding;
    subcontrol-position: center right;
    width: 22px;
    border: none;
}}
QComboBox::down-arrow {{
    image: url({arrow('down')});
    width: 12px;
    height: 12px;
}}
QComboBox::down-arrow:disabled {{
    image: url({arrow('down-disabled')});
}}
/* The list: a menu, with 28 px rows and the menus' faint tint under the pointer. */
QComboBox QAbstractItemView {{
    background-color: {T['menu']};
    color: {T['fg']};
    border: 1px solid {T['line_strong']};
    padding: 4px;
    selection-background-color: {B['hover_menu']};
    selection-color: {T['fg']};
    outline: 0;
}}
QComboBox QAbstractItemView::item {{
    min-height: 28px;
    padding: 0 8px 0 10px;
    border: none;
    border-radius: 4px;
    color: {T['fg']};
}}
QComboBox QAbstractItemView::item:selected, QComboBox QAbstractItemView::item:hover {{
    background-color: {B['hover_menu']};
    color: {T['fg']};
}}
QComboBox QAbstractItemView::item:disabled {{
    color: {B['disabled']};
}}
QAbstractSpinBox {{
    padding-right: 20px;
}}
QAbstractSpinBox::up-button, QAbstractSpinBox::down-button {{
    subcontrol-origin: border;
    width: 20px;
    border: none;
    background-color: transparent;
}}
QAbstractSpinBox::up-button {{
    subcontrol-position: top right;
    border-top-right-radius: 6px;
}}
QAbstractSpinBox::down-button {{
    subcontrol-position: bottom right;
    border-bottom-right-radius: 6px;
}}
QAbstractSpinBox::up-button:hover, QAbstractSpinBox::down-button:hover {{
    background-color: {B['hover_surface']};
}}
QAbstractSpinBox::up-arrow {{
    image: url({arrow('up')});
    width: 10px;
    height: 10px;
}}
QAbstractSpinBox::down-arrow {{
    image: url({arrow('down')});
    width: 10px;
    height: 10px;
}}
QAbstractSpinBox::up-arrow:disabled, QAbstractSpinBox::up-arrow:off {{
    image: url({arrow('up-disabled')});
}}
QAbstractSpinBox::down-arrow:disabled, QAbstractSpinBox::down-arrow:off {{
    image: url({arrow('down-disabled')});
}}
/* A date field that opens a calendar, such as Date and Published in Edit metadata: its arrow
   part as a dropdown's, without the edge Qt draws round it. */
QDateTimeEdit::drop-down {{
    subcontrol-origin: padding;
    subcontrol-position: center right;
    width: 22px;
    border: none;
    background-color: transparent;
}}
QDateTimeEdit::down-arrow {{
    width: 12px;
    height: 12px;
}}

/* Checkboxes, as Lectrix's: a box with round corners on the fields' color, edged in the muted
   text color, a step stronger under the pointer, filled with the accent and ticked when on.
   Checkable rows in lists and checkable groups have the same box. */
QCheckBox {{
    spacing: 6px;
}}
QCheckBox::indicator, QGroupBox::indicator, QAbstractItemView::indicator {{
    width: 14px;
    height: 14px;
    background-color: {T['surface']};
    border: 1px solid {T['fg_muted']};
    border-radius: 4px;
}}
/* Lists of checkable rows (chrome.py marks them): room round each box, so the boxes don't
   touch each other or the list's edge. */
QListView[lectrix_themes_checks="true"]::item {{
    padding: 3px 4px;
}}
QCheckBox::indicator:hover, QGroupBox::indicator:hover, QAbstractItemView::indicator:hover {{
    border-color: {T['fg']};
}}
QCheckBox::indicator:checked, QGroupBox::indicator:checked, QAbstractItemView::indicator:checked {{
    background-color: {T['accent']};
    border-color: {T['accent']};
    image: url({arrow('check')});
}}
QCheckBox::indicator:indeterminate, QAbstractItemView::indicator:indeterminate {{
    background-color: {T['accent']};
    border-color: {T['accent']};
    image: url({arrow('partial')});
}}
QCheckBox::indicator:checked:hover, QGroupBox::indicator:checked:hover,
QAbstractItemView::indicator:checked:hover, QCheckBox::indicator:indeterminate:hover,
QAbstractItemView::indicator:indeterminate:hover {{
    background-color: {B['accent_hover']};
    border-color: {B['accent_hover']};
}}
QCheckBox::indicator:disabled, QGroupBox::indicator:disabled, QAbstractItemView::indicator:disabled {{
    background-color: transparent;
    border-color: {B['disabled']};
}}
QCheckBox::indicator:checked:disabled, QGroupBox::indicator:checked:disabled,
QAbstractItemView::indicator:checked:disabled, QCheckBox::indicator:indeterminate:disabled,
QAbstractItemView::indicator:indeterminate:disabled {{
    background-color: {B['accent_disabled']};
    border-color: {B['accent_disabled']};
}}

/* Buttons: flat, with the same thin edge. The default button of a dialog takes the accent,
   as Lectrix's primary buttons do. */
QPushButton {{
    background-color: {T['button']};
    color: {T['fg']};
    border: 1px solid {T['line']};
    border-radius: 6px;
    padding: 4px 12px;
    min-width: 56px;
}}
QPushButton:hover {{
    background-color: {T['button_hover']};
    border-color: {T['line_strong']};
}}
QPushButton:pressed, QPushButton:checked {{
    background-color: {B['selected']};
    border-color: {T['line_strong']};
}}
QPushButton:default {{
    background-color: {T['accent']};
    color: {T['accent_fg']};
    border-color: {T['accent']};
}}
QPushButton:default:hover {{
    background-color: {B['accent_hover']};
    border-color: {B['accent_hover']};
}}
QPushButton:disabled {{
    background-color: {B['button_disabled']};
    color: {B['disabled']};
    border-color: {T['line']};
}}
QPushButton:focus {{
    border-color: {T['accent']};
}}
QPushButton::menu-indicator {{
    image: url({arrow('down')});
    subcontrol-origin: padding;
    subcontrol-position: center right;
    width: 10px;
    height: 10px;
    right: -6px;
}}
/* calibre's buttons with an icon, such as those of Edit metadata (the cover's buttons, the
   small ones beside the fields), look the same. One with a menu and no label has a small arrow
   in its corner. The toolbar's buttons and the Preferences cards are styled below, and take back
   each state here. */
QToolButton {{
    background-color: {T['button']};
    color: {T['fg']};
    border: 1px solid {T['line']};
    border-radius: 6px;
    padding: 3px;
}}
QToolButton:hover {{
    background-color: {T['button_hover']};
    border-color: {T['line_strong']};
}}
QToolButton:pressed, QToolButton:checked {{
    background-color: {B['selected']};
    border-color: {T['line_strong']};
}}
QToolButton:disabled {{
    background-color: {B['button_disabled']};
    color: {B['disabled']};
    border-color: {T['line']};
}}
/* One with its label beside its icon: chrome.py marks it and paints its icon, its label and
   its arrow, with this room for them. */
QToolButton[lectrix_themes_label="plain"] {{
    padding: {label_button_padding(False)};
}}
QToolButton[lectrix_themes_label="menu"] {{
    padding: {label_button_padding(True)};
}}
/* One that Qt keeps flat until pointed at (an auto-raise button), such as those over the
   comments editor: as the toolbar's buttons. */
QToolButton[autoRaise="true"] {{
    background-color: transparent;
    border-color: transparent;
}}
QToolButton[autoRaise="true"]:hover {{
    background-color: {B['hover_chrome']};
    border-color: transparent;
}}
QToolButton[autoRaise="true"]:pressed, QToolButton[autoRaise="true"]:checked {{
    background-color: {B['selected']};
    border-color: transparent;
}}
QToolButton[autoRaise="true"]:disabled {{
    background-color: transparent;
    border-color: transparent;
}}
QToolButton::menu-indicator {{
    image: url({arrow('down')});
    subcontrol-origin: padding;
    subcontrol-position: bottom right;
    width: 8px;
    height: 8px;
}}
QToolButton::menu-indicator:disabled {{
    image: url({arrow('down-disabled')});
}}
QToolButton::menu-button {{
    background-color: transparent;
    border: none;
    width: 14px;
}}
QToolButton::menu-arrow {{
    image: url({arrow('down')});
    width: 10px;
    height: 10px;
}}

/* Scrollbars: 10 px, no track, a 6 px rounded thumb, and a triangle in a 12 px button at
   each end. */
QScrollBar {{
    background: transparent;
    border: none;
}}
QScrollBar:vertical {{
    width: 10px;
    padding: 12px 0;
}}
QScrollBar:horizontal {{
    height: 10px;
    padding: 0 12px;
}}
QScrollBar::handle {{
    background: {rgba(T['fg'], SCROLL_THUMB_ALPHA)};
    border-radius: 3px;
}}
QScrollBar::handle:vertical {{
    margin: 0 2px;
    min-height: 24px;
}}
QScrollBar::handle:horizontal {{
    margin: 2px 0;
    min-width: 24px;
}}
QScrollBar::handle:hover, QScrollBar::handle:pressed {{
    background: {rgba(T['fg'], SCROLL_THUMB_HOVER_ALPHA)};
}}
QScrollBar::add-page, QScrollBar::sub-page {{
    background: transparent;
}}
QScrollBar::add-line, QScrollBar::sub-line {{
    background: transparent;
    border: none;
    subcontrol-origin: border;
}}
QScrollBar::sub-line:vertical {{
    subcontrol-position: top;
    height: 12px;
}}
QScrollBar::add-line:vertical {{
    subcontrol-position: bottom;
    height: 12px;
}}
QScrollBar::sub-line:horizontal {{
    subcontrol-position: left;
    width: 12px;
}}
QScrollBar::add-line:horizontal {{
    subcontrol-position: right;
    width: 12px;
}}
QScrollBar::up-arrow, QScrollBar::down-arrow, QScrollBar::left-arrow, QScrollBar::right-arrow {{
    width: 6px;
    height: 6px;
}}
QScrollBar::up-arrow {{
    image: url({arrow('scroll-up')});
}}
QScrollBar::down-arrow {{
    image: url({arrow('scroll-down')});
}}
QScrollBar::left-arrow {{
    image: url({arrow('scroll-left')});
}}
QScrollBar::right-arrow {{
    image: url({arrow('scroll-right')});
}}
QAbstractScrollArea::corner {{
    background: transparent;
    border: none;
}}
/* The track is the background of what scrolls: the surface of lists and text, the chrome of
   the Tag browser and Book details (calibre's TagsView and BookInfo). */
QAbstractItemView QScrollBar, QAbstractItemView::corner,
QTextEdit QScrollBar, QTextEdit::corner, QPlainTextEdit QScrollBar, QPlainTextEdit::corner {{
    background: {T['surface']};
}}
TagsView QScrollBar, TagsView::corner, BookInfo QScrollBar, BookInfo::corner {{
    background: {T['chrome']};
}}
QComboBox QAbstractItemView QScrollBar {{
    background: {T['menu']};
}}

/* The book list: a thin edge with round corners all round, as the tabs' pages have, with room
   inside it so its header and rows keep clear of the corners. The handles between it and the
   side panels draw no line of their own (chrome.py). */
BooksView {{
    background-color: {T['surface']};
    border: 1px solid {T['line']};
    border-radius: 8px;
    padding: 3px;
}}

/* The cover grid (calibre's GridView): no frame, as chrome.py draws its edge with round corners
   over it, which leaves calibre's color or texture to fill it to the edge. */
GridView {{
    border: none;
}}

/* Lists in dialogs, such as the formats in Edit metadata: a thin edge with round corners, as
   fields have, rather than Qt's square frame. Only those with Qt's usual frame (frameShape 6,
   a styled panel); the room inside keeps the list's rows clear of the corners. */
QListView[frameShape="6"] {{
    background-color: {T['surface']};
    border: 1px solid {T['line']};
    border-radius: 6px;
    padding: 2px;
}}

/* Column headers, the book list's among them: no fill of their own, muted text over a thin
   line, as Lectrix's tables have, with faint lines between columns to resize them by. */
QHeaderView {{
    background-color: {T['surface']};
    border: none;
}}
QHeaderView::section, QTableCornerButton::section {{
    background-color: {T['surface']};
    color: {T['fg_muted']};
    border: none;
    border-right: 1px solid {T['line']};
    border-bottom: 1px solid {T['line']};
    padding: 4px 6px;
}}
QHeaderView::section:hover {{
    background-color: {B['hover_surface']};
    color: {T['fg']};
}}
QHeaderView::up-arrow, QHeaderView::down-arrow {{
    subcontrol-origin: padding;
    subcontrol-position: center right;
    width: 10px;
    height: 10px;
    padding-right: 4px;
}}
QHeaderView::up-arrow {{
    image: url({arrow('up')});
}}
QHeaderView::down-arrow {{
    image: url({arrow('down')});
}}

/* Tabs, as Lectrix's: pills, the selected one raised (ringed with a line in the light theme),
   the others plain until hovered. The page under them is the window's color in a thin
   edge, rather than the grey Qt lightens from the buttons' color. Look & feel in
   Preferences is such a page, with its tabs hidden. */
QTabWidget::pane {{
    background-color: {T['chrome']};
    border: 1px solid {T['line']};
    border-radius: 8px;
}}
QTabWidget::tab-bar {{
    left: 4px;
}}
/* Room inside the edge, so that a page that fills itself, such as the pages of Edit metadata,
   which scroll, keeps clear of the edge's round corners rather than covering them. */
QTabWidget::pane {{
    padding: 3px;
}}
/* The comments editor (calibre's Editor), whose text box has its own edge: no edge round its
   tabs as well, but room round its buttons and text box. */
Editor > QTabWidget::pane {{
    border: none;
    padding: {COMMENTS_PADDING}px;
}}
/* Its text boxes, as fields: the surface in a thin edge with round corners, a step stronger
   under the pointer, the accent when focused, with room round the text. */
Editor > QTabWidget QTextEdit, Editor > QTabWidget QPlainTextEdit {{
    background-color: {T['surface']};
    border: 1px solid {T['line']};
    border-radius: 6px;
    padding: 4px 6px;
}}
Editor > QTabWidget QTextEdit:hover, Editor > QTabWidget QPlainTextEdit:hover {{
    border-color: {T['line_strong']};
}}
Editor > QTabWidget QTextEdit:focus, Editor > QTabWidget QPlainTextEdit:focus {{
    border-color: {T['accent']};
}}

/* Groups of settings, such as Comments in Edit metadata: a thin edge with round corners, as the
   tabs' pages have, under the group's title, and room inside it, as they have, so what fills
   the group keeps clear of the round corners. A flat group has only a line under its title. */
QGroupBox {{
    border: 1px solid {T['line']};
    border-radius: 8px;
    margin-top: 1.5em;
    padding: 3px;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 2px;
}}
/* Edit metadata's Change cover group (chrome.py marks it): its buttons have edges of their own,
   so it has none, and its title lines up with them (chrome.py takes away the room round
   them). */
QGroupBox[lectrix_themes_plain="true"] {{
    border: none;
    padding: 0;
}}
QGroupBox[flat="true"] {{
    border: none;
    border-top: 1px solid {T['line']};
    border-radius: 0;
    padding: 0;
}}
QTabBar::tab {{
    background-color: transparent;
    color: {T['fg_muted']};
    border: 1px solid transparent;
    border-radius: 6px;
    padding: 4px 12px;
    margin: 2px;
}}
QTabBar::tab:top {{
    margin-bottom: 4px;
}}
QTabBar::tab:bottom {{
    margin-top: 4px;
}}
QTabBar::tab:hover {{
    background-color: {B['hover_chrome']};
    color: {T['fg']};
}}
QTabBar::tab:selected {{
    background-color: {T['tab_active']};
    color: {T['fg_strong']};
    border-color: {T['tab_active_line']};
}}
QTabBar::tab:disabled {{
    color: {B['disabled']};
}}

/* The sections down the left of Look & feel and the conversion pages in Preferences
   (chrome.py marks them), as the groups down the side of Lectrix's Settings: on the window's color without a frame, each a row with round corners, a faint
   tint under the pointer and the selection's tint when chosen, icon and text alike. chrome.py
   sets their icons' size and the gap between them. */
QListView[lectrix_themes_sections="true"] {{
    background-color: transparent;
    border: none;
    padding: 0;
    outline: none;
    show-decoration-selected: 1;
}}
QListView[lectrix_themes_sections="true"]::item {{
    color: {T['fg']};
    border: none;
    border-radius: 6px;
    padding: {SECTION_PADDING[0]}px {SECTION_PADDING[1]}px;
}}
QListView[lectrix_themes_sections="true"]::item:hover {{
    background-color: {B['hover_chrome']};
}}
QListView[lectrix_themes_sections="true"]::item:selected {{
    background-color: {B['selected']};
    color: {T['fg_strong']};
}}

/* calibre's Preferences: no frame round the cards, round the page that opens from one or round
   the conversion pages' sections, as Lectrix's Settings has none. */
Preferences > QStackedWidget > QScrollArea,
CommonOptions > QStackedWidget > QScrollArea, InputOptions > QStackedWidget > QScrollArea,
OutputOptions > QStackedWidget > QScrollArea {{
    border: none;
}}
/* A conversion page without tabs of its own, edged as the tabs edge Look & feel's pages
   (chrome.py marks them). */
QScrollArea[lectrix_themes_page="true"] {{
    background-color: {T['chrome']};
    border: 1px solid {T['line']};
    border-radius: 8px;
}}
/* Its view and page let the edge's round corners show: Qt fills a scroll area's page. */
QScrollArea[lectrix_themes_page="true"] > QWidget, QScrollArea[lectrix_themes_page="true"] > QWidget > QWidget {{
    background-color: transparent;
}}

/* calibre's Preferences: each page a card, as the tools on Lectrix's start screen. chrome.py
   sizes them, paints their shadows and their edge, which fades to blue under the pointer,
   and moves them. */
Browser Category QToolButton {{
    background-color: {T['raised']};
    color: {T['fg_strong']};
    border: 1px solid transparent;
    border-radius: 12px;
    margin: {CARD_MARGIN}px;
    padding: 8px 12px;
}}
Browser Category QToolButton[autoRaise="true"] {{
    background-color: {T['raised']};
    border-color: transparent;
}}
Browser Category QToolButton:hover, Browser Category QToolButton:pressed,
Browser Category QToolButton:checked, Browser Category QToolButton:disabled,
Browser Category QToolButton[autoRaise="true"]:hover, Browser Category QToolButton[autoRaise="true"]:pressed,
Browser Category QToolButton[autoRaise="true"]:checked, Browser Category QToolButton[autoRaise="true"]:disabled {{
    background-color: {T['raised']};
    border-color: transparent;
}}

/* Dividers, horizontal and vertical (QFrame's HLine and VLine shapes): one thin line in the
   line color, as Lectrix's, rather than Qt's sunken pair of a dark and a light line. */
QFrame[frameShape="4"] {{
    border: none;
    background-color: {T['line']};
    min-height: 1px;
    max-height: 1px;
}}
QFrame[frameShape="5"] {{
    border: none;
    background-color: {T['line']};
    min-width: 1px;
    max-width: 1px;
}}

/* The toolbar's edge. */
QToolBar {{
    background-color: {T['chrome']};
    border: none;
    border-bottom: 1px solid {T['line']};
}}
/* Its buttons, as Lectrix's toolbar buttons: plain until hovered, then a faint tint with round
   corners, no raised box; the selection's tint while pressed. A button with a menu keeps one
   shape, its arrow part included. */
QToolBar QToolButton {{
    background-color: transparent;
    border: 1px solid transparent;
    border-radius: 6px;
    padding: 2px;
}}
QToolBar QToolButton:hover {{
    background-color: {B['hover_chrome']};
    border-color: transparent;
}}
QToolBar QToolButton:pressed, QToolBar QToolButton:checked {{
    background-color: {B['selected']};
    border-color: transparent;
}}
QToolBar QToolButton:disabled {{
    background-color: transparent;
    border-color: transparent;
}}
QToolBar QToolButton::menu-button {{
    background-color: transparent;
    border: none;
    width: {TOOLBAR_ARROW_ROOM}px;
}}
QToolBar QToolButton::menu-arrow, QToolBar QToolButton::menu-indicator {{
    image: url({arrow('down')});
    width: 10px;
    height: 10px;
}}
/* The arrow of a button with a menu sits just right of its label, on the label's line. Qt
   centers the label across the whole button, arrow part included, so it ran under the arrow:
   the button gets the arrow's room on both sides, which keeps icon and label centered, and
   the arrow is pulled in to the label. popupMode 1 is a button with a menu part, 2 a button
   that only opens its menu. */
QToolBar QToolButton[popupMode="1"], QToolBar QToolButton[popupMode="2"] {{
    padding-left: {TOOLBAR_ARROW_ROOM}px;
    padding-right: {TOOLBAR_ARROW_ROOM}px;
}}
QToolBar QToolButton::menu-arrow {{
    subcontrol-position: bottom left;
    left: -{TOOLBAR_ARROW_PULL}px;
    bottom: {TOOLBAR_ARROW_DROP + 2}px;
}}
QToolBar QToolButton::menu-indicator {{
    subcontrol-origin: padding;
    subcontrol-position: bottom right;
    right: {TOOLBAR_ARROW_ROOM - 8}px;
    bottom: {TOOLBAR_ARROW_DROP + 2}px;
}}
/* The dividers between its buttons: one thin line, as the other dividers. */
QToolBar::separator:horizontal {{
    background-color: {T['line']};
    width: 1px;
    margin: 8px 6px;
}}
QToolBar::separator:vertical {{
    background-color: {T['line']};
    height: 1px;
    margin: 6px 8px;
}}

/* Menus and tooltips: flat, in the menus' color with a thin edge, hover a faint tint rather
   than the selection color. */
QMenu {{
    background-color: {T['menu']};
    color: {T['fg']};
    border: 1px solid {T['line_strong']};
    padding: 4px;
}}
QMenu::item {{
    background-color: transparent;
    padding: 5px 24px 5px 8px;
    border-radius: 4px;
}}
QMenu::item:selected {{
    background-color: {B['hover_menu']};
    color: {T['fg_strong']};
}}
QMenu::item:disabled {{
    color: {B['disabled']};
    background-color: transparent;
}}
/* Qt places an item's icon and check mark at the item's edge, ignoring its padding: move them
   in so they sit as far from the edge as from the item's top and bottom. */
QMenu::icon, QMenu::indicator {{
    left: 6px;
}}
/* A checked item, or the chosen one of several, has a thin tick in the text color, as Lectrix's
   menus have, rather than Qt's heavy one; an unchecked item has none. */
QMenu::indicator {{
    width: 16px;
    height: 16px;
}}
QMenu::indicator:checked {{
    image: url({arrow('menu-check')});
}}
QMenu::indicator:checked:disabled {{
    image: url({arrow('menu-check-disabled')});
}}
QMenu::separator {{
    height: 1px;
    background-color: {T['line']};
    margin: 4px 6px;
}}
/* Tooltips as Lectrix's, without the tail: flat, in the menus' color with their thin edge,
   round corners, 12 px text and no shadow. On Windows 11 the system rounds their windows, as
   it does menus (chrome.py); elsewhere chrome.py makes the window round them see-through, so
   the box's own round corners show what is under them. */
QToolTip {{
    background-color: {T['menu']};
    color: {T['fg']};
    border: 1px solid {T['line_strong']};
    border-radius: {0 if system_corners else 6}px;
    padding: 4px 8px;
    font-size: 12px;
}}
'''


def card_edge(mode, raised):
    "A Preferences card's edge: the line color at rest, Lectrix's card hover line raised, between."
    T = TOKENS[mode]
    a, b = T['line'], T['card_hover_line']
    rgb = [round(int(a[i:i + 2], 16) + (int(b[i:i + 2], 16) - int(a[i:i + 2], 16)) * raised) for i in (1, 3, 5)]
    return '#{:02x}{:02x}{:02x}'.format(*rgb)


def card_shadow(mode, raised):
    """A Preferences card's shadow: at rest for raised 0, under the pointer for 1, and part
    way between, as CSS moves from one box-shadow to another, for what lies between."""
    rest, hover = CARD_SHADOWS[mode]['rest'], CARD_SHADOWS[mode]['hover']
    if raised <= 0:
        return rest
    if raised >= 1:
        return hover
    nums = tuple(a + (b - a) * raised for a, b in zip(rest[:4], hover[:4]))
    r, g, b = (round(a + (b - a) * raised) for a, b in zip(rest[4][:3], hover[4][:3]))
    alpha = rest[4][3] + (hover[4][3] - rest[4][3]) * raised
    return nums + ((r, g, b, alpha),)


def shadow_extent(shadow):
    "How far a box-shadow can reach past its box, on any side."
    x, y, blur, spread, _ = shadow
    return int(blur * 1.5 + max(spread, 0) + max(abs(x), abs(y))) + 1


def shadow_profile(length, start, end, sigma, samples):
    """A box-shadow across one axis: how much of it there is at evenly spaced points along
    length, for a box from start to end blurred as CSS blurs it (a Gaussian with sigma half
    the blur). Gives (position from 0 to 1, amount from 0 to 1) pairs."""
    import math

    ans = []
    for i in range(samples + 1):
        t = i / samples
        pos = t * length
        if end <= start:
            v = 0.0
        elif sigma <= 0:
            v = 1.0 if start <= pos <= end else 0.0
        else:
            k = sigma * math.sqrt(2)
            v = 0.5 * (math.erf((pos - start) / k) - math.erf((pos - end) / k))
        ans.append((t, max(0.0, min(1.0, v))))
    return ans


# The startup splash: a card on its own in the middle of the screen, with corners as round as
# the Preferences cards' and a softer, wider shadow than theirs, as it floats over the desktop.
SPLASH_RADIUS = 12
SPLASH_SHADOWS = {
    'light': (0, 12, 40, 0, (15, 37, 88, 0.18)),
    'dark': (0, 12, 40, 0, (0, 0, 0, 0.6)),
}


def splash(mode):
    "The startup splash's colors, and its shadow as a CSS box-shadow."
    T = TOKENS[mode]
    return {
        'card': T['raised'],
        'edge': T['line'],
        'title': T['fg_strong'],
        'text': T['fg_muted'],
        'shadow': SPLASH_SHADOWS[mode],
    }


def hover_text(mode):
    "The Tag browser's hovered text."
    return TOKENS[mode]['fg_strong']


TREE_HOVER_RADIUS = 6
# The widest a tooltip grows before its text wraps, as in Lectrix.
TOOLTIP_MAX_WIDTH = 320
# The Tag browser's indentation, the width of a chevron's place: the chevron, 5 px on its
# left and 1 px on its right. calibre's style makes it 12 px, which shrinks the chevron and
# puts it at the edge.
TREE_INDENTATION = 16
CHEVRON_PADDING_LEFT = 5


def tree_hover(mode):
    "The Tag browser's hover: a faint tint of the chrome it sits on."
    return BLENDS[mode]['hover_chrome']


def tree_hover_stylesheet(mode, arrow):
    """The Tag browser's chevrons, in place of calibre's arrows, and no hover of calibre's:
    chrome.py paints it, as a stylesheet's leaves out the chevron. The chevron is stretched to
    its place, so padding keeps it at its size. arrow gives the path of an image from
    arrow_images()."""
    return f'''
    QTreeView::item:hover {{
        border: 1px solid transparent;
    }}
    QTreeView::branch {{
        padding: 0 {TREE_INDENTATION - CHEVRON_WIDTH - CHEVRON_PADDING_LEFT}px 0 {CHEVRON_PADDING_LEFT}px;
    }}
    QTreeView::branch:has-children:closed {{
        image: url({arrow('chevron-right')});
    }}
    QTreeView::branch:has-children:open {{
        image: url({arrow('chevron-down')});
    }}
'''


# The Edit book syntax themes. Tags take the accent; attributes, strings, entities and
# numbers take Neo's purple, green, pink and orange.
EDITOR_THEME_NAMES = {'light': '*Lectrix light', 'dark': '*Lectrix dark'}


def editor_theme(mode):
    'The theme in the form calibre saves custom editor themes.'
    T, B = TOKENS[mode], BLENDS[mode]
    theme = {
        'Normal': dict(fg=T['fg'], bg=T['surface']),
        'Cursor': dict(bg=T['accent']),
        'CursorLine': dict(bg=T['chrome']),
        'CursorColumn': dict(bg=T['chrome']),
        'ColorColumn': dict(bg=T['chrome']),
        'HighlightRegion': dict(bg=B['selected']),
        'MatchParen': dict(fg=T['fg_strong'], bg=B['emphasis']),
        'Visual': dict(fg=T['fg_strong'], bg=B['text_selection']),
        'LineNr': dict(fg=B['line_number'], bg=T['chrome']),
        'LineNrC': dict(fg=T['fg_strong']),
        'Pmenu': dict(fg=T['fg'], bg=T['menu']),
        'PmenuSel': dict(fg=T['fg_strong'], bg=B['hover_menu']),
        'Tooltip': dict(fg=T['fg'], bg=T['menu']),
        'Comment': dict(fg=B['comment'], italic=True),
        'Todo': dict(fg=T['fg_muted'], bold=True),
        'String': dict(fg=T['green']),
        'Constant': dict(fg=T['orange']),
        'Number': dict(fg=T['orange']),
        'PreProc': dict(fg=T['purple']),
        'Identifier': dict(fg=T['teal']),
        'Function': dict(fg=T['accent']),
        'Type': dict(fg=T['purple']),
        'Statement': dict(fg=T['purple']),
        'Keyword': dict(fg=T['purple']),
        'Special': dict(fg=T['pink']),
        'SpecialCharacter': dict(bg=B['emphasis']),
        'Error': dict(underline='wave', underline_color=T['danger']),
        'SpellError': dict(underline='wave', underline_color=T['orange']),
        'Link': dict(fg=T['blue']),
        'BadLink': dict(fg=T['blue'], underline='wave', underline_color=T['danger']),
        'DiffDelete': dict(fg=T['diff_deleted'], bg=B['diff_deleted_bg']),
        'DiffInsert': dict(fg=T['diff_inserted'], bg=B['diff_inserted_bg']),
        'DiffReplace': dict(fg=T['accent'], bg=B['diff_replaced_bg']),
        'DiffReplaceReplace': dict(bg=B['text_selection']),
    }
    blank = dict(fg=None, bg=None, bold=False, italic=False, underline=None, underline_color=None)
    return {name: {**blank, **attrs} for name, attrs in theme.items()}
