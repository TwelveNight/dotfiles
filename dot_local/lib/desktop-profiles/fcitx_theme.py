#!/usr/bin/env python3
"""Personal NyxMellow rendering and upstream palette contract checks."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import tomllib

HERE = Path(__file__).resolve().parent
FILES = ("theme.conf", "panel.svg", "highlight.svg")
ROLES = {"on_surface", "on_primary", "primary", "surface_container_lowest", "outline", "outline_variant"}
DEFAULT = dict(on_surface="#e4e2e2", on_primary="#273238", primary="#b0c8ec",
               surface_container_lowest="#101418", outline="#8d9196", outline_variant="#43474a")
RELOAD = ["busctl", "--user", "--auto-start=no", "call", "org.fcitx.Fcitx5", "/controller",
          "org.fcitx.Fcitx.Controller1", "ReloadAddonConfig", "s", "classicui"]


def render(directory, colors):
    """Validate every value and render all assets before replacing any file."""
    if directory.absolute() != directory.resolve():
        raise ValueError(f"Fcitx storage must not be redirected: {directory}")
    if any(not isinstance(colors.get(key), str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", colors[key]) for key in ROLES):
        raise ValueError("Incomplete Fcitx palette; keeping the previous theme")
    contents = {}
    for name in FILES:
        template = (HERE / "fcitx5" / name).read_text()
        contents[name] = re.sub(r"{{\s*colors\.(\w+)\.default\.hex\s*}}",
                                lambda m: colors[m[1]], template)
        if "{{" in contents[name]:
            raise ValueError(f"Unrecognized Fcitx template expression: {name}")
    directory.mkdir(parents=True, exist_ok=True)
    for name, text in contents.items():
        path = directory / name
        if path.exists() and path.read_text() == text:
            continue
        fd, temporary = tempfile.mkstemp(prefix=".palette-", dir=directory)
        try:
            with os.fdopen(fd, "w") as stream:
                stream.write(text)
            os.replace(temporary, path)
        finally:
            Path(temporary).unlink(missing_ok=True)


def select_theme(text):
    """Keep classicui preferences; select the session's generated palette."""
    for key, value in (("Theme", "nyxmellow"), ("DarkTheme", "nyxmellow"), ("UseDarkTheme", "False")):
        pattern = rf"^{key}=.*$"
        if re.search(pattern, text, re.M):
            text = re.sub(pattern, f"{key}={value}", text, flags=re.M)
        else:
            text = text.rstrip() + f"\n{key}={value}\n"
    return text


def reload_classicui():
    # No daemon activation or restart: an input sequence must survive recoloring.
    try:
        subprocess.run(RELOAD, check=False, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, timeout=5)
    except (OSError, subprocess.TimeoutExpired):
        pass


def verify_contract(profile, source):
    """Reject upstream layout/output changes before installing into a profile."""
    source = Path(source)
    if profile == "umbriel":
        # An optional independent overlay must never bypass the Fcitx policy.
        gtk_policy = source / "noctalia/zz-gtk3.toml"
        if gtk_policy.exists() or gtk_policy.is_symlink():
            gtk = tomllib.loads(gtk_policy.read_text())
            theme = gtk.get("theme")
            templates = theme.get("templates") if isinstance(theme, dict) else None
            users = templates.get("user") if isinstance(templates, dict) else None
            if (gtk.keys() != {"theme"}
                    or not isinstance(theme, dict) or theme.keys() != {"templates"}
                    or not isinstance(templates, dict) or templates.keys() != {"user"}
                    or not isinstance(users, dict)
                    or users.keys() != {"umbriel_gtk3_light", "umbriel_gtk3_dark"}):
                raise ValueError("Umbriel GTK3 overlay requires exactly the reviewed two-template schema")
            root = Path("~/.config/desktop-profiles/umbriel").expanduser()
            for index, mode in enumerate(("light", "dark"), 50):
                entry = users[f"umbriel_gtk3_{mode}"]
                fields = {"enabled", "index", "input_path", "output_path"}
                if mode == "dark":
                    fields |= {"hook_async", "post_hook"}
                if (not isinstance(entry, dict) or entry.keys() != fields
                        or entry.get("enabled") is not True
                        or type(entry.get("index")) is not int or entry["index"] != index
                        or not isinstance(entry.get("input_path"), str)
                        or Path(entry["input_path"]).expanduser() != root / f"noctalia/templates/gtk3/{mode}.css"
                        or not isinstance(entry.get("output_path"), str)
                        or Path(entry["output_path"]).expanduser() != root / f"theme/data/themes/Umbriel-M3-{mode.title()}/gtk-3.0/gtk.css"
                        or mode == "dark" and (entry.get("hook_async") is not False
                            or entry.get("post_hook") != "python3 ~/.local/libexec/desktop-umbriel/gtk3.py {{ mode }}")):
                    raise ValueError(f"Umbriel private GTK3 template contract changed: {mode}")
        # Only the complete, audited profile-private Fcitx set may write themes.
        policy = source / "noctalia/zz-isolation.toml"
        values = tomllib.loads(policy.read_text())
        hooks = values.get("hooks", {})
        if not isinstance(hooks, dict) or any(hooks.values()):
            raise ValueError("Umbriel global theme/wallpaper hooks must remain disabled")
        theme = values.get("theme")
        templates = theme.get("templates") if isinstance(theme, dict) else None
        users = templates.get("user", {}) if isinstance(templates, dict) else None
        if (not isinstance(templates, dict)
                or templates.get("builtin_ids") != [] or templates.get("community_ids") != []
                or not isinstance(users, dict)
                or any(not isinstance(entry, dict)
                       or entry.get("enabled") is not False and entry.get("enabled") is not True
                       for entry in users.values())):
            raise ValueError("Umbriel requires explicit disabled or private Fcitx template policy")
        enabled = {key: entry for key, entry in users.items() if entry["enabled"] is True}
        if not enabled:
            return
        expected = dict(zip(("umbriel_nyxmellow_theme", "umbriel_nyxmellow_panel",
                             "umbriel_nyxmellow_highlight"), FILES))
        if enabled.keys() != expected.keys():
            raise ValueError("Umbriel requires the complete private Fcitx template set only")
        root = Path("~/.config/desktop-profiles/umbriel").expanduser()
        for index, (key, name) in enumerate(expected.items(), 8):
            entry = enabled[key]
            if (entry.keys() - {"enabled", "index", "input_path", "output_path", "post_hook"}
                    or type(entry.get("index")) is not int or entry["index"] != index
                    or not isinstance(entry.get("input_path"), str)
                    or Path(entry["input_path"]).expanduser() != root / "noctalia/templates/fcitx5" / name
                    or not isinstance(entry.get("output_path"), str)
                    or Path(entry["output_path"]).expanduser() != root / "theme/data/fcitx5/nyxmellow" / name
                    or (entry.get("post_hook") != " ".join(RELOAD) if name == "highlight.svg"
                        else "post_hook" in entry)):
                raise ValueError(f"Umbriel private Fcitx template contract changed: {key}")
        return
    if profile == "dms-niri":
        # Initial DMS adoption keeps all global palette writers explicitly off.
        policy = source / "dms/config.d/00-isolation.json"
        values = json.loads(policy.read_text())
        keys = ("generateThemeAtStartup", "runDmsMatugenTemplates", "runUserMatugenTemplates")
        if not isinstance(values, dict) or any(values.get(key) is not False for key in keys):
            raise ValueError("DMS theme writers require a reviewed profile output contract")
        return
    if profile == "inir":
        base = source / "defaults/matugen"
        entries = json.loads((base / "templates.json").read_text())["templates"]
        outputs = {Path(e["input"]).name: e["output"] for e in entries if e["input"].startswith("fcitx5/")}
        hook = source / "scripts/colors/modules/25-fcitx5.sh"
        templates = base / "templates/fcitx5"
        if 'theme-path' not in (source / 'sdata/lib/functions.sh').read_text():
            raise ValueError("iNiR installer lost managed theme directory routing; review before deployment")
    elif profile == "hyprland-ii":
        base = source / "dots/.config/matugen"
        entries = tomllib.loads((base / "config.toml").read_text())["templates"].values()
        outputs = {Path(e["input_path"]).name: e["output_path"] for e in entries if "/fcitx5/" in e["input_path"]}
        hook = source / "dots/.config/quickshell/ii/scripts/colors/applycolor.sh"
        templates = base / "templates/fcitx5"
    elif profile == "nyxuri":
        templates = source / "plugins/fcitx5-rime/hooks/skin/templates"
        hook = source / "personal/install.py"
        policy = hook.read_text()
        required = ('noctalia/templates/fcitx5', '.local/share/fcitx5/themes/nyxmellow/',
                    'nyxmellow_{suffix}', 'FCITX_CLASSICUI_RELOAD_HOOK')
        if any(item not in policy for item in required):
            raise ValueError("Nyxuri personal Fcitx template policy changed; review before deployment")
        outputs = {name: f"~/.local/share/fcitx5/themes/nyxmellow/{name}" for name in FILES}
    elif profile in ("vitreus", "vitreus-wm", "vitreus-niri"):
        # Iris is consumed as JSON by this shell; it has no global Fcitx writer.
        shell = (source / "vitreus.luau").read_text()
        if '"--json-only"' not in shell or 'run("iris"' not in shell:
            raise ValueError("Vitreus Iris contract changed; review theme outputs before updating")
        return
    elif profile == "sekaipop":
        shell = (source / "sekaipop/shell.qml").read_text()
        if shell.count("    id: shellRoot") != 1 or not (source / "personal/FcitxTheme.qml").is_file():
            raise ValueError("SekaiPop shell entry changed; review the personal Fcitx adapter")
        return
    else:
        raise ValueError(f"Unknown Fcitx profile: {profile}")
    expected = {name: f"~/.local/share/fcitx5/themes/nyxmellow/{name}" for name in FILES}
    if {name: value.replace("/home/user", "~") for name, value in outputs.items()} != expected:
        raise ValueError(f"{profile}: Fcitx outputs changed; review desktop isolation before deployment")
    used = set()
    for name in FILES:
        used.update(re.findall(r"colors\.(\w+)\.default\.hex", (templates / name).read_text()))
    if not ROLES <= used or any(item not in hook.read_text() for item in ("--auto-start=no", "ReloadAddonConfig")):
        raise ValueError(f"{profile}: Fcitx palette/reload contract changed; review before deployment")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--colors", required=True)
    args = parser.parse_args()
    home = Path.home()
    root = home / ".config/desktop-profiles/sekaipop/theme"
    journal = home / ".local/state/desktop-profiles/theme-session/journal.json"
    # Existing shell units only received SekaiPop's own config variable.
    # Accept that exact route until the next login, keeping all identity and
    # journal checks; an explicitly wrong common route must still be refused.
    theme_root = os.environ.get("DESKTOP_THEME_ROOT", os.environ.get("SEKAIPOP_THEME_CONFIG"))
    if (os.environ.get("DESKTOP_PROFILE") != "sekaipop"
            or theme_root != str(root)
            or root.resolve() != root or json.loads(journal.read_text()).get("profile") != "sekaipop"):
        raise ValueError("Fcitx rendering requires the active SekaiPop theme session")
    render(root / "data/fcitx5/nyxmellow", json.loads(args.colors))
    reload_classicui()


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        raise SystemExit(f"desktop-profile Fcitx: {error}")
