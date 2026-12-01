# The icons calibre loads from its own files even when an icon theme has them: the content
# server's, the default cover in the bookshelf view and catalogs, and a few more.
#
# calibre looks these up by path, and an icon theme isn't files but one resource file, so the
# look up misses it. While the theme is on, the main window saves these icons from the icon
# theme in use to calibre's settings folder, with an index of them, and calibre's look up is
# pointed at them. The index is all that other calibre programs need to do the same, such as
# the content server and the jobs that make catalogs: no Qt is loaded for it.
#
# Icons in the user's own resources/images folder come first, as they do in calibre, and look
# ups that ask for calibre's own files get them.

import json
import os

ICONS = (
    'apple-touch-icon.png',  # the content server
    'default_cover.png',  # the bookshelf view, catalogs
    'edit-copy.png',  # the buttons of AI chats
    'favicon-192.png',  # the content server
    'favicon-512.png',  # the content server
    'library.png',  # generated covers, some devices
    'lt.png',  # notifications
    'mail.png',  # the dialog to send books by email
    'plus.png',  # the same dialog
    'reports.png',  # the buttons of AI chats
    'save.png',  # the buttons of AI chats
    'scene-divider.png',  # Create your own adventure
)
# The content server's SVG icon, which browsers prefer to the PNG ones. Icon themes have no SVG
# files, so it is made from the largest PNG one.
SVG_ICON, SVG_SOURCE = 'calibre.svg', 'favicon-512.png'
INDEX = 'index.json'  # {icon: its file, relative to the folder}


def icons_dir():
    from calibre.constants import config_dir

    return os.path.join(config_dir, 'plugins', 'lectrix_themes', 'icons')


def read_index():
    try:
        with open(os.path.join(icons_dir(), INDEX), encoding='utf-8') as f:
            index = json.load(f)
    except (OSError, ValueError):
        return {}
    return index if isinstance(index, dict) else {}


def write_file(path, data):
    "Write a file if it changed, in one step, as other calibre programs may be reading it."
    try:
        with open(path, 'rb') as f:
            if f.read() == data:
                return
    except OSError:
        pass
    os.makedirs(os.path.dirname(path), exist_ok=True)
    temp = f'{path}.{os.getpid()}.tmp'
    try:
        with open(temp, 'wb') as f:
            f.write(data)
        os.replace(temp, path)
    except OSError:
        try:
            os.remove(temp)
        except OSError:
            pass
        raise


def point_lookups():
    "Point calibre's look up of the icons at the saved ones, and of the rest back at calibre's."
    from calibre.utils.resources import _resolver

    base = os.path.normpath(icons_dir())
    index = read_index()
    for icon in (*ICONS, SVG_ICON):
        key = (f'images/{icon}', True)  # with the user's own icons allowed
        saved = index.get(icon)
        path = os.path.normpath(os.path.join(base, saved)) if saved else ''
        own = _resolver.user_path and os.path.exists(os.path.join(_resolver.user_path, 'images', icon))
        if path and not own and os.path.isfile(path):
            _resolver.cache[key] = path
        elif os.path.normpath(_resolver.cache.get(key) or '').startswith(base + os.sep):
            del _resolver.cache[key]


def theme_names(mode):
    "The installed icon themes, in the order calibre looks in them. None for calibre's own icons."
    from qt.core import QIcon

    manager = QIcon.ic
    names = []
    if getattr(manager, f'user_{mode}_theme_name'):
        names.append(f'calibre-user-{mode}')
    if manager.user_any_theme_name:
        # A theme for both modes keeps its icons for one mode apart.
        names += [f'calibre-user-any-{mode}', 'calibre-user-any']
    return names


def theme_icon_data(icon, names):
    "An icon's file, as the icon theme has it, or None."
    from qt.core import QFile, QIODevice

    for name in names:
        f = QFile(f':/icons/{name}/images/{icon}')
        if f.open(QIODevice.OpenModeFlag.ReadOnly):
            try:
                return bytes(f.readAll())
            finally:
                f.close()


def svg_of(png):
    "An SVG image that shows a PNG one."
    import struct
    from base64 import b64encode

    if png[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('not a PNG image')
    width, height = struct.unpack('>II', png[16:24])
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">'
        f'<image width="{width}" height="{height}" href="data:image/png;base64,{b64encode(png).decode("ascii")}"/></svg>'
    ).encode('ascii')


def save_icons(mode):
    "Save the icons of the icon theme in use, and their index."
    index = {}
    names = theme_names(mode)
    for icon in ICONS:
        data = theme_icon_data(icon, names)
        if not data:
            continue
        files = [(icon, data)]
        if icon == SVG_SOURCE:
            try:
                files.append((SVG_ICON, svg_of(data)))
            except Exception:
                pass  # calibre's own is used
        for name, contents in files:
            try:
                write_file(os.path.join(icons_dir(), mode, name), contents)
            except OSError:
                continue  # calibre's own is used
            index[name] = f'{mode}/{name}'
    if index:
        write_file(os.path.join(icons_dir(), INDEX), json.dumps(index, indent=2).encode('utf-8'))
    else:
        remove_index()


def remove_index():
    try:
        os.remove(os.path.join(icons_dir(), INDEX))
    except FileNotFoundError:
        pass


def refresh(app, enabled):
    "Follow the setting, the icon theme and the mode."
    if enabled:
        from .chrome import current_mode

        save_icons(current_mode(app))
    else:
        # The icons stay until the next start, as calibre may have kept their paths.
        remove_index()
    point_lookups()


def remove_icons():
    "Remove what an earlier run saved, now that the theme is off."
    import shutil

    shutil.rmtree(icons_dir(), ignore_errors=True)
