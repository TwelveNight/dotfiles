import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "dot_local/lib/desktop-profiles"))
from pathlib import Path
import tempfile
import unittest

import refresh_sessions


class SessionRefreshTests(unittest.TestCase):
    def test_package_upgrade_restores_display_names_without_changing_other_metadata(self):
        labels = {'niri.desktop': 'iNiR · Niri',
                  'hyprland.desktop': 'II · Hyprland',
                  'hyprland-uwsm.desktop': 'II · Hyprland (UWSM)'}
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for name, label in labels.items():
                with self.subTest(name=name):
                    session = root / name
                    original = ('[Desktop Entry]\nName=Package desktop\nName[zh_CN]=旧名称\n'
                                'Exec=package-session\nDesktopNames=unchanged\nTryExec=package-session\nX-Test=retained\n')
                    session.write_text(original)
                    refresh_sessions.refresh(root)
                    expected = (original.replace('Name=Package desktop', 'Name=' + label)
                                .replace('Name[zh_CN]=旧名称', 'Name[zh_CN]=' + label)
                                .replace('\nExec=package-session\n', '\nExec=' + refresh_sessions.COMMANDS[name] + '\n'))
                    self.assertEqual(session.read_text(), expected)
                    inode = session.stat().st_ino
                    refresh_sessions.refresh(root)
                    self.assertEqual(session.stat().st_ino, inode)
            unrelated = root / 'plasma.desktop'
            unrelated.write_text('[Desktop Entry]\nName=Plasma\nExec=startplasma-wayland\n')
            before = unrelated.read_bytes()
            refresh_sessions.refresh(root)
            self.assertEqual(unrelated.read_bytes(), before)

    def test_missing_package_entries_are_not_created(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            refresh_sessions.refresh(root)
            self.assertEqual(list(root.iterdir()), [])

    def test_login_templates_keep_stable_profile_routes(self):
        expected = {
            'niri.desktop': ('iNiR · Niri', '/home/night/.local/bin/desktop-profile run --wallpaper-backend skwd-wall inir'),
            'hyprland.desktop': ('II · Hyprland', '/home/night/.local/bin/desktop-profile run --wallpaper-backend skwd-wall hyprland-ii'),
            'hyprland-uwsm.desktop': ('II · Hyprland (UWSM)', '/home/night/.local/bin/desktop-profile run --wallpaper-backend skwd-wall hyprland-ii -- /usr/bin/uwsm start -e -D Hyprland /usr/bin/start-hyprland'),
            'nyxuri.desktop': ('Nyxuri · Niri', '/home/night/.local/bin/desktop-profile run --wallpaper-backend skwd-wall nyxuri'),
        }
        for name, (label, command) in expected.items():
            with self.subTest(name=name):
                fields = dict(line.split('=', 1) for line in
                              (Path(__file__).resolve().parents[2] / 'dot_local/lib/desktop-profiles/sessions' / name).read_text().splitlines()
                              if '=' in line)
                self.assertEqual(fields['Name'], label)
                self.assertEqual(fields['Exec'], command)

    def test_redirected_package_entry_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            other = root / 'other'
            other.write_text('keep')
            (root / 'niri.desktop').symlink_to(other)
            with self.assertRaises(ValueError):
                refresh_sessions.refresh(root)
            self.assertEqual(other.read_text(), 'keep')


if __name__ == '__main__':
    unittest.main()
