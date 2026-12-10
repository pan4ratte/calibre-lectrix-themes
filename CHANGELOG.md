# Changelog

## 1.4.0

### New features

* The icons of the icon theme you use reach places where calibre shows its own even with an icon theme: the content server's icon in browser tabs and on home screens, the default cover in the bookshelf view and in catalogs, the logo on generated covers, the scene divider in Create your own adventure, notifications, the email dialog and the buttons of AI chats. Turning the theme off puts calibre's icons back.

### UI/UX improvements

* The plugin's toolbar button has Lectrix's upright icon, a page taller than it is wide, in place of the square one.
* The sections down the left of Preferences → Look & feel and of the conversion pages (Common options, Input options, Output options) look like the groups in Lectrix's Settings: no white box round them, each a row with round corners and a small icon, tinted under the pointer, and the chosen one filled with the selection's tint, icon and all.
* Preferences has no frame round its cards or round the page that opens when you click one. The conversion settings' pages have a thin edge with round corners, as Look & feel's, in place of the square frame.
* In Preferences, the names of the categories and the cards' edges line up with calibre's icon at the top of the window. A card's name that takes two lines no longer loses letters in the middle at some widths.
* Dividers between groups of settings are one thin line, as Lectrix's, rather than a dark and a light line.
* Lists with a checkbox on each row, such as the fields to show in Look & feel → Book details, have room round the checkboxes, so they no longer touch.
* Tooltips no longer show black corners. On Windows 11 the system rounds them, as it does menus, and they fade in, as Lectrix's do, where Windows would roll them in.
* Toolbar buttons look like Lectrix's: plain until you point at them, then a faint tint with round corners in place of the raised box, the arrow of a button with a menu included, and the selection's tint while pressed. A button with a menu has its icon centered, and its arrow just right of its label, the two looking centered under the icon. Clicking the arrow, or next to it, opens the menu.
* Buttons with an icon outside the toolbar, such as the cover's buttons in Edit metadata and the small buttons beside its fields, look like the other buttons: flat, with round corners and a thin edge, rather than raised and shaded. Those with a label have more room between icon and label, and an arrow at the right if they have a menu; clicking the arrow opens the menu. Buttons that are flat until you point at them, such as those over the comments editor, stay flat, as the toolbar's do.
* Tabbed pages, such as those of Edit metadata, keep the round corners of the edge round them, rather than covering them.
* The green or red edge calibre gives a field it has checked, such as the title and authors in Edit metadata or the search box, has the fields' round corners and the theme's green and red, and the text in the field no longer moves when it appears.
* The book list has a thin edge with round corners all round, rather than a line at each side. The handles between it and the side panels show their accent line only while you point at them.
* The cover grid has a thin edge with round corners, as the book list has, with its background color or texture reaching the edge.
* A selected cover in the cover grid has an accent line round it, with smooth corners that follow the covers', in place of the filled highlight with jagged corners. The cover under the pointer has a fainter one. With round cover corners (Look & feel), the covers in the grid have smooth corners rather than jagged ones.
* Lists in dialogs, such as the formats in Edit metadata, have a thin edge with round corners in place of the square frame.
* The comments editor has one edge round its text, not a second one round its tabs as well. Its text box has round corners and the fields' edge, and there is more room round it and its buttons.
* Groups of settings, such as Comments in Edit metadata, have a thin edge with round corners, as tabbed pages do. Change cover in Edit metadata has none, as its buttons have their own, and its buttons line up with its title.
* Checked items in menus, and the chosen one of several, have a thin tick in the text color, as Lectrix's menus have, in place of the heavy one.
* Date fields that open a calendar, such as Date and Published in Edit metadata, have a plain arrow like the dropdowns', without a box round it.
* The dividers between buttons on the toolbar are one thin line in the theme's line color, one screen pixel wide at any display scaling, so they all look the same.

## 1.3.0

### New features

* Calibre starts with a Lectrix splash screen in place of its own: a card with round corners in the mode's colors and font, a soft shadow, and calibre's icon from the icon theme you use. **Show splash screen at startup** in Look & feel → Main interface turns it off, as before.
* calibre's icon is the calibre icon of the icon theme you use: on its windows and dialogs, in Alt+Tab and the tray, and on your calibre shortcuts on the taskbar, the desktop and your Start menu. Turning the theme off puts calibre's icon back everywhere.

### UI/UX improvements

* Tabs look like Lectrix's: pills, the selected one raised, ringed with a thin line in light mode, the others plain until hovered. The page under the tabs is the window's color in a thin, rounded edge instead of a light grey, and so is the page beside the list in Preferences → Look & feel.
* Checkboxes look like Lectrix's: a box with round corners, edged in the muted text color, filled with the accent and ticked when on. Lists with checkboxes and groups that can be switched off have the same box.
* Icons and check marks in menus no longer touch the left edge of the highlight.
* Tooltips look like Lectrix's: round corners, Lectrix's padding and 12 px text, and no shadow. Long tooltips wrap at Lectrix's width instead of in a narrow column.
* The Tag browser has Lucide's chevrons in place of calibre's arrows, with room on their left. Hovering a category highlights its chevron and name as one rounded shape, and no longer turns the chevron black or moves the text. Tags line up under their category's icon instead of leaving an empty space where a chevron would be, so more of their names fit.

## 1.2.0

### New features

* A **Lectrix themes** button on the main toolbar. Clicking it switches calibre between light and dark. Right-clicking it opens a menu to pick Light, Dark or System default, or turn the theme or its font on and off. If you're updating, the button is added at the end of the toolbar once; you can move or remove it in Preferences → Toolbars & menus.
* Lectrix's interface font, Google Sans Text, comes with both plugins and is calibre's interface font while the theme is on, in the main window and the book editor. A font you picked in Look & feel → Main interface stays. Untick **Use Lectrix's font** in the button's menu to keep calibre's font.

### UI/UX improvements

* Preferences shows its pages as a grid of cards with the name beside the icon, as Lectrix's start screen shows its tools: a thin edge, round corners and Lectrix's soft shadow. As in Lectrix, a card rises smoothly under the pointer, with a deeper shadow and its edge fading to blue, and sinks back a little when pressed, with a ripple running out from where it was clicked. The lines between categories are gone. Calibre's own are flat buttons stretched across the window.


## 1.1.0

### UI/UX improvements

* The Tag browser and Book details now end in a thin line where they meet the book list, as Lectrix's side panes do, instead of calibre's bars with dots. The line takes the accent color under the pointer, so it's clear where to drag to resize a panel.
* Scrollbars look like Lectrix's: thin, with no track, a rounded thumb in the text color that gets stronger under the pointer, and a small arrow at each end.
* The column headers of the book list, and of lists in dialogs, are themed: muted text over a thin line, faint lines between columns, and Lectrix arrows for the sort order.
* The book list no longer has a frame around it.
* Dropdowns look like Lectrix's. One you can't type in looks like a button, and it gets a thicker accent edge while open, as does one you're typing in. The list opens below the dropdown instead of over it, styled as a menu, with taller rows and a faint tint under the pointer.
* Menus and dropdown lists have round corners, as in Lectrix. This needs Windows 11.


## 1.0.0

First release.

* **Lectrix themes** sets calibre's light and dark colors to Lectrix's, and styles the title bar, fields, buttons, menus, tooltips, the toolbar's edge, the Tag browser's hover and the book list's current cell to match.
* **Lectrix themes for Edit book** brings the same styling to the book editor, with "Lectrix light" and "Lectrix dark" syntax themes that follow calibre's mode.
* `lectrix.calibre-palette` holds the same colors for calibre's palette import, for those who want only the colors.
