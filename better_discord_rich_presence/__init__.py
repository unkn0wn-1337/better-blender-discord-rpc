bl_info = {
    "name": "Better Discord Rich Presence",
    "author": "unkn0wn1337",
    "version": (1, 1, 0),
    "blender": (4, 5, 0),
    "location": "3D Viewport > Sidebar (N) > unkn0wn",
    "description": "Shows your Blender activity in Discord",
    "category": "System",
    "tracker_url": "https://github.com/unkn0wn-1337/better-blender-discord-rpc/issues",
}

import bpy
import os
import sys
import json
import struct
import socket
import threading
import time
import uuid
from bpy.app.handlers import persistent

TEXTS = {
    "starting": ("Starting", "Startet"),
    "connecting": ("Connecting", "Verbinde"),
    "connected": ("Connected", "Verbunden"),
    "disabled": ("Disabled", "Deaktiviert"),
    "no_id": ("No Application ID", "Keine Application ID"),
    "not_found": ("Discord not found", "Discord nicht gefunden"),
    "lost": ("Connection lost", "Verbindung verloren"),
    "blacklisted": ("Paused (blocked folder)", "Pausiert (gesperrter Ordner)"),
    "stopped": ("Stopped", "Gestoppt"),
    "file": ("File", "Datei"),
    "details": ("Details", "Details"),
    "privacy": ("Privacy", "Privatsphäre"),
    "custom_text": ("Custom text", "Eigene Texte"),
    "hide_name": ("Hide real name", "Echten Namen verbergen"),
    "private_file": ("Private file", "Private Datei"),
    "private_info": ("No file or object names are sent", "Keine Datei- oder Objektnamen werden gesendet"),
    "mode": ("Mode", "Modus"),
    "object": ("Object", "Objekt"),
    "stats": ("Stats", "Statistik"),
    "render": ("Render", "Render"),
    "version": ("Version", "Version"),
    "buttons": ("Buttons", "Buttons"),
    "line1": ("Line 1", "Zeile 1"),
    "line2": ("Line 2", "Zeile 2"),
    "placeholders": ("Placeholders", "Platzhalter"),
    "unsaved": ("Unsaved file", "Ungespeicherte Datei"),
    "placeholder_default": ("Working on a project", "Arbeitet an einem Projekt"),
    "objects": ("objects", "Objekte"),
    "faces": ("faces", "Faces"),
    "rendering_image": ("Rendering image", "Rendert Bild"),
    "rendering_frame": ("Rendering frame", "Rendert Frame"),
    "left": ("left", "übrig"),
    "samples": ("samples", "Samples"),
    "connection": ("Connection", "Verbindung"),
    "general": ("General", "Allgemein"),
    "language": ("Language", "Sprache"),
    "app_id": ("Application ID", "Application ID"),
    "image_key": ("Image asset key", "Bild-Asset-Key"),
    "label": ("Label", "Text"),
    "url": ("URL", "URL"),
    "button": ("Button", "Button"),
    "blacklist": ("Blocked folders", "Gesperrte Ordner"),
    "blacklist_info": ("Presence pauses for files inside these folders", "Für Dateien in diesen Ordnern wird die Presence pausiert"),
    "sidebar_info": ("Display options are in the 3D Viewport sidebar (N) under the unkn0wn tab.", "Anzeige-Optionen findest du in der 3D-Viewport-Sidebar (N) im Tab unkn0wn."),
    "credits": ("All rights reserved · by unkn0wn1337", "Alle Rechte vorbehalten · by unkn0wn1337"),
    "preset": ("Preset", "Preset"),
    "activity": ("Activity", "Aktivität"),
    "add_folder": ("Add folder", "Ordner hinzufügen"),
    "remove_folder": ("Remove folder", "Ordner entfernen"),
    "preview": ("Preview", "Vorschau"),
    "no_preview": ("Nothing is shown in Discord", "In Discord wird nichts angezeigt"),
    "reconnect": ("Reconnect", "Neu verbinden"),
    "insert_into": ("Click to add it to the selected line", "Klicken fügt es in die gewählte Zeile ein"),
    "insert_target": ("Add to line", "Einfügen in Zeile"),
    "enable": ("Enable", "Aktivieren"),
    "line_1": ("Line 1", "Zeile 1"),
    "line_2": ("Line 2", "Zeile 2"),
    "guide": ("How to use", "Anleitung"),
    "guide_step1": ("Create an application in the Discord Developer Portal", "Erstelle eine Application im Discord Developer Portal"),
    "guide_step2": ("Copy its Application ID into the Connection field below", "Kopiere die Application ID unten ins Feld bei Verbindung"),
    "guide_step3": ("Under Rich Presence > Art Assets, upload a logo named blender", "Lade unter Rich Presence > Art Assets ein Logo namens blender hoch"),
    "guide_step4": ("Start the Discord desktop app and enable activity sharing", "Starte die Discord-Desktop-App und aktiviere das Teilen der Aktivität"),
    "guide_step5": ("Choose what is shown in the sidebar (N) under the unkn0wn tab", "Wähle in der Sidebar (N) im Tab unkn0wn aus, was angezeigt wird"),
    "blocked_here": ("This file is in a blocked folder", "Diese Datei liegt in einem gesperrten Ordner"),
}

MODE_NAMES = {
    "OBJECT": ("Object Mode", "Objektmodus"),
    "EDIT_MESH": ("Edit Mode", "Bearbeitungsmodus"),
    "EDIT_CURVE": ("Edit Curve", "Kurve bearbeiten"),
    "EDIT_CURVES": ("Edit Curves", "Kurven bearbeiten"),
    "EDIT_SURFACE": ("Edit Surface", "Fläche bearbeiten"),
    "EDIT_TEXT": ("Edit Text", "Text bearbeiten"),
    "EDIT_ARMATURE": ("Edit Armature", "Armature bearbeiten"),
    "EDIT_METABALL": ("Edit Metaball", "Metaball bearbeiten"),
    "EDIT_LATTICE": ("Edit Lattice", "Lattice bearbeiten"),
    "EDIT_GREASE_PENCIL": ("Edit Grease Pencil", "Grease Pencil bearbeiten"),
    "EDIT_POINT_CLOUD": ("Edit Point Cloud", "Punktwolke bearbeiten"),
    "POSE": ("Pose Mode", "Posenmodus"),
    "SCULPT": ("Sculpt Mode", "Sculpt-Modus"),
    "SCULPT_CURVES": ("Sculpt Curves", "Kurven sculpten"),
    "SCULPT_GREASE_PENCIL": ("Sculpt Grease Pencil", "Grease Pencil sculpten"),
    "PAINT_WEIGHT": ("Weight Paint", "Gewichte malen"),
    "PAINT_VERTEX": ("Vertex Paint", "Vertex-Farben malen"),
    "PAINT_TEXTURE": ("Texture Paint", "Textur malen"),
    "PAINT_GREASE_PENCIL": ("Draw Mode", "Zeichenmodus"),
    "PARTICLE": ("Particle Edit", "Partikel bearbeiten"),
}

ENGINE_NAMES = {
    "CYCLES": "Cycles",
    "BLENDER_EEVEE_NEXT": "EEVEE",
    "BLENDER_EEVEE": "EEVEE",
    "BLENDER_WORKBENCH": "Workbench",
}

PRESETS = {
    "FULL": dict(show_filename=True, hide_filename=False, show_mode=True, show_object=True, show_counts=True, show_render=True, show_version=True, show_buttons=True),
    "MINIMAL": dict(show_filename=True, hide_filename=False, show_mode=True, show_object=False, show_counts=False, show_render=False, show_version=False, show_buttons=False),
    "PRIVATE": dict(show_filename=True, hide_filename=True, show_mode=True, show_object=False, show_counts=False, show_render=True, show_version=True, show_buttons=False),
    "STREAMING": dict(show_filename=True, hide_filename=False, show_mode=True, show_object=True, show_counts=False, show_render=True, show_version=True, show_buttons=True),
}

PRESET_LABELS = {
    "CUSTOM": ("Custom", "Benutzerdefiniert"),
    "FULL": ("Full", "Voll"),
    "MINIMAL": ("Minimal", "Minimal"),
    "PRIVATE": ("Private", "Privat"),
    "STREAMING": ("Streaming", "Streaming"),
}

ACTIVITY_TYPES = {
    "PLAYING": (0, "Playing", "Spielt"),
    "WATCHING": (3, "Watching", "Schaut"),
    "LISTENING": (2, "Listening to", "Hört"),
}

STATUS_ICONS = {
    "connected": "CHECKMARK",
    "disabled": "PAUSE",
    "blacklisted": "LOCKED",
    "no_id": "ERROR",
    "not_found": "ERROR",
    "lost": "ERROR",
}

state = {"start": int(time.time()), "rendering": False, "frame": 0, "frames_done": 0, "render_start": 0.0}
applying = {"value": False}
enum_cache = {}
worker = None


def lang_index():
    prefs = get_prefs()
    return 1 if prefs and prefs.language == "DE" else 0


def tr(key):
    return TEXTS[key][lang_index()]


class IPCClient:
    def __init__(self):
        self.pipe = None
        self.sock = None
        self.client_id = None

    def connected(self):
        return self.pipe is not None or self.sock is not None

    def connect(self, client_id):
        self.close()
        for i in range(10):
            try:
                if sys.platform == "win32":
                    self.pipe = open(rf"\\.\pipe\discord-ipc-{i}", "r+b", buffering=0)
                else:
                    base = os.environ.get("XDG_RUNTIME_DIR") or os.environ.get("TMPDIR") or "/tmp"
                    sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                    sock.settimeout(5)
                    sock.connect(os.path.join(base, f"discord-ipc-{i}"))
                    self.sock = sock
                self.send(0, {"v": 1, "client_id": client_id})
                _, data = self.recv()
                if data.get("evt") == "READY":
                    self.client_id = client_id
                    return True
                self.close()
            except Exception:
                self.close()
        return False

    def write(self, data):
        if self.pipe:
            self.pipe.write(data)
            self.pipe.flush()
        else:
            self.sock.sendall(data)

    def read(self, size):
        buffer = b""
        while len(buffer) < size:
            chunk = self.pipe.read(size - len(buffer)) if self.pipe else self.sock.recv(size - len(buffer))
            if not chunk:
                raise ConnectionError("Discord closed the connection")
            buffer += chunk
        return buffer

    def send(self, op, payload):
        data = json.dumps(payload).encode("utf-8")
        self.write(struct.pack("<II", op, len(data)) + data)

    def recv(self):
        op, length = struct.unpack("<II", self.read(8))
        return op, json.loads(self.read(length).decode("utf-8"))

    def set_activity(self, activity):
        self.send(1, {
            "cmd": "SET_ACTIVITY",
            "args": {"pid": os.getpid(), "activity": activity},
            "nonce": str(uuid.uuid4()),
        })
        op, _ = self.recv()
        if op == 2:
            raise ConnectionError("Discord closed the connection")

    def close(self):
        for handle in (self.pipe, self.sock):
            try:
                if handle:
                    handle.close()
            except Exception:
                pass
        self.pipe = None
        self.sock = None
        self.client_id = None


class PresenceWorker(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.ipc = IPCClient()
        self.lock = threading.Lock()
        self.wake = threading.Event()
        self.stopping = False
        self.desired = (None, None, "disabled")
        self.status = "starting"

    def update(self, client_id, activity, idle_status):
        with self.lock:
            self.desired = (client_id, activity, idle_status)
        self.wake.set()

    def stop(self):
        self.stopping = True
        self.wake.set()
        self.join(timeout=2)

    def run(self):
        last_sent = None
        last_time = 0.0
        while not self.stopping:
            self.wake.wait(15)
            self.wake.clear()
            if self.stopping:
                break
            remaining = 4.0 - (time.time() - last_time)
            if remaining > 0:
                time.sleep(remaining)
            with self.lock:
                client_id, activity, idle_status = self.desired
            try:
                if not client_id or activity is None:
                    if self.ipc.connected():
                        self.ipc.set_activity(None)
                        self.ipc.close()
                    self.status = idle_status
                    last_sent = None
                    continue
                if not self.ipc.connected() or self.ipc.client_id != client_id:
                    last_sent = None
                    self.status = "connecting"
                    if not self.ipc.connect(client_id):
                        self.status = "not_found"
                        continue
                if activity == last_sent:
                    continue
                self.ipc.set_activity(activity)
                self.status = "connected"
                last_sent = activity
                last_time = time.time()
            except Exception:
                self.ipc.close()
                self.status = "lost"
                last_sent = None
        try:
            if self.ipc.connected():
                self.ipc.set_activity(None)
        except Exception:
            pass
        self.ipc.close()


def get_prefs():
    addon = bpy.context.preferences.addons.get(__name__)
    return addon.preferences if addon else None


def clip(text, limit=128):
    text = text.strip()
    return text[:limit] if len(text) >= 2 else text.ljust(2)


def tidy(text):
    return " · ".join(part.strip() for part in text.split("·") if part.strip())


class SafeDict(dict):
    def __missing__(self, key):
        return ""


def is_private():
    return any(getattr(scene, "discord_private", False) for scene in bpy.data.scenes)


def is_blacklisted(prefs):
    filepath = bpy.data.filepath
    if not filepath:
        return False
    target = os.path.normcase(os.path.abspath(filepath))
    for entry in prefs.blacklist:
        if not entry.path.strip():
            continue
        folder = os.path.normcase(os.path.abspath(bpy.path.abspath(entry.path)))
        if target.startswith(folder.rstrip("\\/") + os.sep):
            return True
    return False


def format_duration(seconds):
    seconds = max(0, int(seconds))
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    return f"{hours}:{minutes:02}:{secs:02}" if hours else f"{minutes}:{secs:02}"


def render_text(scene):
    lang = lang_index()
    engine = ENGINE_NAMES.get(scene.render.engine, scene.render.engine.replace("_", " ").title())
    samples = None
    if scene.render.engine == "CYCLES" and hasattr(scene, "cycles"):
        samples = scene.cycles.samples
    elif scene.render.engine.startswith("BLENDER_EEVEE"):
        samples = scene.eevee.taa_render_samples
    parts = []
    if state["frames_done"] >= 1:
        total = max(1, scene.frame_end - scene.frame_start + 1)
        done = min(state["frames_done"], total)
        elapsed = time.time() - state["render_start"]
        eta = elapsed / done * (total - done)
        parts.append(f"{TEXTS['rendering_frame'][lang]} {state['frame']}/{scene.frame_end}")
        parts.append(f"{int(done / total * 100)}%")
        parts.append(f"{format_duration(eta)} {TEXTS['left'][lang]}")
    else:
        parts.append(TEXTS["rendering_image"][lang])
    parts.append(engine)
    if samples:
        parts.append(f"{samples} {TEXTS['samples'][lang]}")
    return " · ".join(parts)


def collect_values(prefs, scene, private):
    lang = lang_index()
    context = bpy.context
    if prefs.hide_filename or private:
        file_name = prefs.placeholder or TEXTS["placeholder_default"][lang]
    else:
        file_name = bpy.path.basename(bpy.data.filepath) or TEXTS["unsaved"][lang]
    mode = MODE_NAMES.get(context.mode, (context.mode.replace("_", " ").title(),) * 2)[lang]
    view_layer = context.view_layer
    active = view_layer.objects.active if view_layer else None
    object_name = active.name if active and not private else ""
    objects = len(scene.objects) if scene else 0
    faces = sum(len(o.data.polygons) for o in scene.objects if o.type == "MESH") if scene else 0
    engine = ENGINE_NAMES.get(scene.render.engine, scene.render.engine) if scene else ""
    return SafeDict(
        file=file_name,
        mode=mode,
        object=object_name,
        objects=objects,
        faces=f"{faces:,}",
        engine=engine,
        version=bpy.app.version_string,
    )


def build_activity():
    prefs = get_prefs()
    if not prefs or not prefs.enabled:
        return None, None, "disabled"
    if not prefs.client_id.strip():
        return None, None, "no_id"
    if is_blacklisted(prefs):
        return None, None, "blacklisted"
    lang = lang_index()
    scene = bpy.context.scene
    private = is_private()
    values = collect_values(prefs, scene, private)
    activity = {
        "type": ACTIVITY_TYPES.get(prefs.activity_type, ACTIVITY_TYPES["PLAYING"])[0],
        "assets": {
            "large_image": prefs.large_image.strip() or "blender",
            "large_text": f"Blender {bpy.app.version_string}" if prefs.show_version else "Blender",
        },
        "timestamps": {"start": state["start"]},
    }
    if prefs.show_version:
        activity["name"] = f"Blender {bpy.app.version_string}"
    rendering = state["rendering"] and prefs.show_render and scene
    if prefs.use_templates:
        line1 = tidy(prefs.template_line1.format_map(values))
        line2 = render_text(scene) if rendering else tidy(prefs.template_line2.format_map(values))
    else:
        line1 = values["file"] if prefs.show_filename else ""
        if rendering:
            line2 = render_text(scene)
        else:
            parts = []
            if prefs.show_mode:
                parts.append(values["mode"])
            if prefs.show_object and values["object"]:
                parts.append(values["object"])
            if prefs.show_counts:
                parts.append(f"{values['objects']} {TEXTS['objects'][lang]} · {values['faces']} {TEXTS['faces'][lang]}")
            line2 = " · ".join(parts)
    if line1:
        activity["details"] = clip(line1)
    if line2:
        activity["state"] = clip(line2)
    if prefs.show_buttons:
        buttons = []
        for label, url in ((prefs.button1_label, prefs.button1_url), (prefs.button2_label, prefs.button2_url)):
            if label.strip() and url.strip().startswith(("http://", "https://")):
                buttons.append({"label": clip(label, 32), "url": url.strip()})
        if buttons:
            activity["buttons"] = buttons
    return prefs.client_id.strip(), activity, "connected"


def push(*_):
    if not worker:
        return
    try:
        client_id, activity, idle_status = build_activity()
    except Exception:
        return
    preview["activity"] = activity
    worker.update(client_id, activity, idle_status)


preview = {"activity": None}
last_status = {"value": None}


def redraw_panels():
    for window in bpy.context.window_manager.windows:
        for area in window.screen.areas:
            if area.type == "VIEW_3D":
                for region in area.regions:
                    if region.type == "UI":
                        region.tag_redraw()


def tick():
    push()
    if worker and worker.status != last_status["value"]:
        last_status["value"] = worker.status
        try:
            redraw_panels()
        except Exception:
            pass
    return 2.0


@persistent
def on_load(*_):
    state["start"] = int(time.time())
    state["rendering"] = False
    push()


@persistent
def on_render_init(scene, *_):
    state["rendering"] = True
    state["frame"] = scene.frame_current
    state["frames_done"] = 0
    state["render_start"] = time.time()


@persistent
def on_render_pre(scene, *_):
    state["frame"] = scene.frame_current


@persistent
def on_render_post(scene, *_):
    state["frames_done"] += 1


@persistent
def on_render_end(*_):
    state["rendering"] = False


def on_pref_update(self, context):
    push()


def on_toggle_update(self, context):
    if not applying["value"] and self.preset != "CUSTOM":
        applying["value"] = True
        self.preset = "CUSTOM"
        applying["value"] = False
    push()


def on_preset_update(self, context):
    if applying["value"]:
        return
    values = PRESETS.get(self.preset)
    if values:
        applying["value"] = True
        for key, value in values.items():
            setattr(self, key, value)
        applying["value"] = False
    push()


def on_private_update(self, context):
    for scene in bpy.data.scenes:
        if scene.discord_private != self.discord_private:
            scene.discord_private = self.discord_private
    push()


def cached_items(key, items):
    enum_cache[key] = items
    return items


def preset_items(self, context):
    lang = 1 if self.language == "DE" else 0
    return cached_items(("preset", lang), [(key, labels[lang], "") for key, labels in PRESET_LABELS.items()])


def target_items(self, context):
    lang = 1 if self.language == "DE" else 0
    return cached_items(("target", lang), [("1", TEXTS["line_1"][lang], ""), ("2", TEXTS["line_2"][lang], "")])


def activity_items(self, context):
    lang = 1 if self.language == "DE" else 0
    return cached_items(("activity", lang), [(key, values[1 + lang], "") for key, values in ACTIVITY_TYPES.items()])


class DiscordPresenceFolder(bpy.types.PropertyGroup):
    path: bpy.props.StringProperty(name="Folder", subtype="DIR_PATH", update=on_pref_update)


class DiscordPresencePreferences(bpy.types.AddonPreferences):
    bl_idname = __name__

    enabled: bpy.props.BoolProperty(name="Presence enabled", default=True, update=on_pref_update)
    client_id: bpy.props.StringProperty(name="Application ID", default="", update=on_pref_update)
    large_image: bpy.props.StringProperty(name="Image asset key", default="blender", update=on_pref_update)
    language: bpy.props.EnumProperty(name="Language", items=[("EN", "English", ""), ("DE", "Deutsch", "")], default="EN", update=on_pref_update)
    preset: bpy.props.EnumProperty(name="Preset", items=preset_items, default=0, update=on_preset_update)
    activity_type: bpy.props.EnumProperty(name="Activity", items=activity_items, default=0, update=on_pref_update)
    show_filename: bpy.props.BoolProperty(name="Show file name", default=True, update=on_toggle_update)
    hide_filename: bpy.props.BoolProperty(name="Hide real file name", default=False, update=on_toggle_update)
    placeholder: bpy.props.StringProperty(name="Placeholder", default="", update=on_pref_update)
    show_mode: bpy.props.BoolProperty(name="Show mode", default=True, update=on_toggle_update)
    show_object: bpy.props.BoolProperty(name="Show active object", default=True, update=on_toggle_update)
    show_counts: bpy.props.BoolProperty(name="Show object and face count", default=False, update=on_toggle_update)
    show_render: bpy.props.BoolProperty(name="Show render status", default=True, update=on_toggle_update)
    show_version: bpy.props.BoolProperty(name="Show Blender version", default=True, update=on_toggle_update)
    show_buttons: bpy.props.BoolProperty(name="Show buttons", default=False, update=on_toggle_update)
    use_templates: bpy.props.BoolProperty(name="Use custom text", default=False, update=on_pref_update)
    template_line1: bpy.props.StringProperty(name="Line 1", default="{file}", update=on_pref_update)
    template_line2: bpy.props.StringProperty(name="Line 2", default="{mode} · {object}", update=on_pref_update)
    token_target: bpy.props.EnumProperty(name="Target line", items=target_items, default=1)
    button1_label: bpy.props.StringProperty(name="Button 1 label", default="Blender", update=on_pref_update)
    button1_url: bpy.props.StringProperty(name="Button 1 URL", default="https://www.blender.org/", update=on_pref_update)
    button2_label: bpy.props.StringProperty(name="Button 2 label", default="unkn0wn1337.de", update=on_pref_update)
    button2_url: bpy.props.StringProperty(name="Button 2 URL", default="https://unkn0wn1337.de/", update=on_pref_update)
    blacklist: bpy.props.CollectionProperty(type=DiscordPresenceFolder)
    blacklist_index: bpy.props.IntProperty(default=0)

    def draw(self, context):
        layout = self.layout
        header, body = layout.panel("discord_presence_general", default_closed=False)
        header.label(text=tr("general"), icon="WORLD")
        if body:
            body.prop(self, "language", text=tr("language"))
        header, body = layout.panel("discord_presence_guide", default_closed=True)
        header.label(text=tr("guide"), icon="QUESTION")
        if body:
            col = body.column(align=True)
            for index in range(1, 6):
                col.label(text=f"{index}. {tr(f'guide_step{index}')}")
            row = body.row(align=True)
            row.operator("wm.url_open", text="Discord Developer Portal", icon="URL").url = "https://discord.com/developers/applications"
        header, body = layout.panel("discord_presence_connection", default_closed=False)
        header.label(text=tr("connection"), icon="LINKED")
        if body:
            body.prop(self, "client_id", text=tr("app_id"))
            body.prop(self, "large_image", text=tr("image_key"))
        header, body = layout.panel("discord_presence_buttons", default_closed=True)
        header.label(text=tr("buttons"), icon="LINK_BLEND")
        if body:
            for index in (1, 2):
                row = body.row(align=True)
                row.prop(self, f"button{index}_label", text=f"{tr('button')} {index}")
                row.prop(self, f"button{index}_url", text="")
        header, body = layout.panel("discord_presence_blacklist", default_closed=True)
        header.label(text=tr("blacklist"), icon="LOCKED")
        if body:
            body.label(text=tr("blacklist_info"))
            row = body.row()
            row.template_list("DISCORD_UL_presence_folders", "", self, "blacklist", self, "blacklist_index", rows=3)
            col = row.column(align=True)
            col.operator("discord_presence.folder_add", text="", icon="ADD")
            col.operator("discord_presence.folder_remove", text="", icon="REMOVE")
        layout.label(text=tr("sidebar_info"), icon="INFO")
        row = layout.row()
        row.label(text=tr("credits"))
        row.operator("wm.url_open", text="unkn0wn1337.de", icon="URL").url = "https://unkn0wn1337.de/"
        row.operator("wm.url_open", text="GitHub", icon="URL").url = "https://github.com/unkn0wn-1337/better-blender-discord-rpc/issues"


class DISCORD_UL_presence_folders(bpy.types.UIList):
    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index):
        layout.prop(item, "path", text="", icon="FILE_FOLDER")


class DISCORD_OT_presence_folder_add(bpy.types.Operator):
    bl_idname = "discord_presence.folder_add"
    bl_label = "Add folder"
    bl_options = {"INTERNAL"}

    def execute(self, context):
        prefs = get_prefs()
        prefs.blacklist.add()
        prefs.blacklist_index = len(prefs.blacklist) - 1
        context.preferences.is_dirty = True
        return {"FINISHED"}


class DISCORD_OT_presence_folder_remove(bpy.types.Operator):
    bl_idname = "discord_presence.folder_remove"
    bl_label = "Remove folder"
    bl_options = {"INTERNAL"}

    def execute(self, context):
        prefs = get_prefs()
        if 0 <= prefs.blacklist_index < len(prefs.blacklist):
            prefs.blacklist.remove(prefs.blacklist_index)
            prefs.blacklist_index = max(0, prefs.blacklist_index - 1)
            context.preferences.is_dirty = True
            push()
        return {"FINISHED"}


def get_status():
    return worker.status if worker else "stopped"


class DISCORD_OT_presence_reconnect(bpy.types.Operator):
    bl_idname = "discord_presence.reconnect"
    bl_label = "Reconnect"
    bl_options = {"INTERNAL"}

    def execute(self, context):
        if worker:
            worker.ipc.close()
            worker.status = "connecting"
        push()
        redraw_panels()
        return {"FINISHED"}


class DISCORD_OT_presence_insert_token(bpy.types.Operator):
    bl_idname = "discord_presence.insert_token"
    bl_label = "Insert placeholder"
    bl_options = {"INTERNAL"}

    token: bpy.props.StringProperty()
    line: bpy.props.IntProperty(default=2)

    @classmethod
    def description(cls, context, properties):
        return tr("insert_into")

    def execute(self, context):
        prefs = get_prefs()
        attr = f"template_line{self.line}"
        current = getattr(prefs, attr).strip()
        token = "{" + self.token + "}"
        setattr(prefs, attr, f"{current} · {token}" if current else token)
        return {"FINISHED"}


class SidebarPanel:
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "unkn0wn"

    @classmethod
    def poll(cls, context):
        return get_prefs() is not None


def draw_preview(layout, prefs):
    status = get_status()
    box = layout.box()
    row = box.row(align=True)
    label = row.row(align=True)
    label.alert = STATUS_ICONS.get(status) == "ERROR"
    label.label(text=tr(status), icon=STATUS_ICONS.get(status, "TIME"))
    row.operator("discord_presence.reconnect", text="", icon="FILE_REFRESH", emboss=False)
    activity = preview["activity"]
    if not prefs.enabled or not activity:
        return
    box.separator(factor=0.3)
    lang = lang_index()
    verb = ACTIVITY_TYPES.get(prefs.activity_type, ACTIVITY_TYPES["PLAYING"])[1 + lang]
    col = box.column(align=True)
    col.label(text=f"{verb} {activity.get('name', 'Blender')}", icon="BLENDER")
    for key in ("details", "state"):
        if activity.get(key):
            line = col.row()
            line.enabled = False
            line.label(text=activity[key], icon="BLANK1")
    buttons = activity.get("buttons") or []
    if buttons:
        row = box.row(align=True)
        row.enabled = False
        for button in buttons:
            row.operator("wm.url_open", text=button["label"]).url = button["url"]


class VIEW3D_PT_discord_presence(SidebarPanel, bpy.types.Panel):
    bl_label = "Discord Presence"

    def draw_header(self, context):
        self.layout.prop(get_prefs(), "enabled", text="")

    def draw(self, context):
        prefs = get_prefs()
        layout = self.layout
        draw_preview(layout, prefs)
        row = layout.row(align=True)
        row.enabled = prefs.enabled
        row.prop(prefs, "preset", text="", icon="PRESET")
        row.prop(prefs, "activity_type", text="", icon="PLAY")


class VIEW3D_PT_discord_presence_file(SidebarPanel, bpy.types.Panel):
    bl_parent_id = "VIEW3D_PT_discord_presence"
    bl_label = ""

    def draw_header(self, context):
        self.layout.label(text=tr("file"))

    def draw(self, context):
        prefs = get_prefs()
        layout = self.layout
        layout.enabled = prefs.enabled
        col = layout.column(align=True)
        row = col.row(align=True)
        row.prop(prefs, "show_filename", text=tr("file"), icon="FILE_BLEND", toggle=True)
        sub = row.row(align=True)
        sub.enabled = prefs.show_filename
        sub.prop(prefs, "hide_filename", text=tr("hide_name"), icon="HIDE_ON" if prefs.hide_filename else "HIDE_OFF", toggle=True)
        sub = col.row(align=True)
        sub.enabled = prefs.show_filename and prefs.hide_filename
        sub.prop(prefs, "placeholder", text="", icon="GREASEPENCIL", placeholder=tr("placeholder_default"))


class VIEW3D_PT_discord_presence_details(SidebarPanel, bpy.types.Panel):
    bl_parent_id = "VIEW3D_PT_discord_presence"
    bl_label = ""

    def draw_header(self, context):
        self.layout.label(text=tr("details"))

    def draw(self, context):
        prefs = get_prefs()
        layout = self.layout
        layout.enabled = prefs.enabled
        grid = layout.grid_flow(row_major=True, columns=2, even_columns=True, even_rows=True, align=True)
        grid.prop(prefs, "show_mode", text=tr("mode"), icon="EDITMODE_HLT", toggle=True)
        grid.prop(prefs, "show_object", text=tr("object"), icon="OBJECT_DATA", toggle=True)
        grid.prop(prefs, "show_counts", text=tr("stats"), icon="MESH_DATA", toggle=True)
        grid.prop(prefs, "show_render", text=tr("render"), icon="RENDER_STILL", toggle=True)
        grid.prop(prefs, "show_version", text=tr("version"), icon="BLENDER", toggle=True)
        grid.prop(prefs, "show_buttons", text=tr("buttons"), icon="LINK_BLEND", toggle=True)


class VIEW3D_PT_discord_presence_privacy(SidebarPanel, bpy.types.Panel):
    bl_parent_id = "VIEW3D_PT_discord_presence"
    bl_label = ""

    def draw_header(self, context):
        self.layout.label(text=tr("privacy"))

    def draw(self, context):
        prefs = get_prefs()
        layout = self.layout
        layout.enabled = prefs.enabled
        scene = context.scene
        layout.prop(scene, "discord_private", text=tr("private_file"), icon="LOCKED" if scene.discord_private else "UNLOCKED", toggle=True)
        if scene.discord_private:
            row = layout.row()
            row.enabled = False
            row.label(text=tr("private_info"), icon="INFO")
        if is_blacklisted(prefs):
            row = layout.row()
            row.alert = True
            row.label(text=tr("blocked_here"), icon="ERROR")


class VIEW3D_PT_discord_presence_text(SidebarPanel, bpy.types.Panel):
    bl_parent_id = "VIEW3D_PT_discord_presence"
    bl_label = ""
    bl_options = {"DEFAULT_CLOSED"}

    def draw_header(self, context):
        self.layout.label(text=tr("custom_text"))

    def draw(self, context):
        prefs = get_prefs()
        layout = self.layout
        layout.enabled = prefs.enabled
        layout.prop(prefs, "use_templates", text=tr("enable"), icon="FONT_DATA", toggle=True)
        body = layout.column()
        body.enabled = prefs.use_templates
        col = body.column(align=True)
        col.prop(prefs, "template_line1", text="", icon="TRIA_RIGHT")
        col.prop(prefs, "template_line2", text="", icon="TRIA_RIGHT")
        row = body.row(align=True)
        row.prop(prefs, "token_target", expand=True)
        chips = body.column(align=True)
        for group in (("file", "mode", "object", "objects"), ("faces", "engine", "version")):
            row = chips.row(align=True)
            for token in group:
                op = row.operator("discord_presence.insert_token", text=token)
                op.token = token
                op.line = int(prefs.token_target)


CLASSES = (
    DiscordPresenceFolder,
    DiscordPresencePreferences,
    DISCORD_UL_presence_folders,
    DISCORD_OT_presence_folder_add,
    DISCORD_OT_presence_folder_remove,
    DISCORD_OT_presence_reconnect,
    DISCORD_OT_presence_insert_token,
    VIEW3D_PT_discord_presence,
    VIEW3D_PT_discord_presence_file,
    VIEW3D_PT_discord_presence_details,
    VIEW3D_PT_discord_presence_privacy,
    VIEW3D_PT_discord_presence_text,
)


HANDLERS = (
    (bpy.app.handlers.load_post, on_load),
    (bpy.app.handlers.render_init, on_render_init),
    (bpy.app.handlers.render_pre, on_render_pre),
    (bpy.app.handlers.render_post, on_render_post),
    (bpy.app.handlers.render_complete, on_render_end),
    (bpy.app.handlers.render_cancel, on_render_end),
)


def register():
    global worker
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    bpy.types.Scene.discord_private = bpy.props.BoolProperty(name="Private file", default=False, update=on_private_update)
    worker = PresenceWorker()
    worker.start()
    for handler_list, func in HANDLERS:
        if func not in handler_list:
            handler_list.append(func)
    bpy.app.timers.register(tick, first_interval=1.0, persistent=True)


def unregister():
    global worker
    if bpy.app.timers.is_registered(tick):
        bpy.app.timers.unregister(tick)
    for handler_list, func in HANDLERS:
        if func in handler_list:
            handler_list.remove(func)
    if worker:
        worker.stop()
        worker = None
    del bpy.types.Scene.discord_private
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
