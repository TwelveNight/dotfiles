#!/usr/bin/env python3
"""Keep archived and duplicate login entries out of the greeter after upgrades."""
import os
from pathlib import Path
import tempfile


HIDDEN_SESSIONS = ("niri.desktop", "hyprland.desktop", "hyprland-uwsm.desktop", "umbriel.desktop")


def refresh(directory):
    for name in HIDDEN_SESSIONS:
        path = directory / name
        if path.is_symlink():
            raise ValueError(f'Refusing redirected session file: {path}')
        if not path.is_file():
            continue
        original = path.read_text()
        if any(sum(line.startswith(key + '=') for line in original.splitlines()) != 1
               for key in ('Exec', 'Name')):
            raise ValueError(f'Unexpected session entry layout: {name}')
        lines = [line for line in original.splitlines() if not line.startswith("NoDisplay=")]
        lines.insert(lines.index("[Desktop Entry]") + 1, "NoDisplay=true")
        updated = "\n".join(lines) + "\n"
        if updated == original:
            continue
        fd, filename = tempfile.mkstemp(prefix='.desktop-profile-', dir=directory)
        temporary = Path(filename)
        try:
            with os.fdopen(fd, 'w') as stream:
                stream.write(updated)
                stream.flush()
                os.fsync(stream.fileno())
            temporary.chmod(0o644)
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def main():
    if os.geteuid() != 0:
        raise SystemExit('Session refresh requires root')
    refresh(Path('/usr/share/wayland-sessions'))


if __name__ == '__main__':
    main()
