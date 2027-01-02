"""Render the real templates in isolation, without touching user settings."""
import os
import plistlib
import shutil
import subprocess
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLIST = "Library/LaunchAgents/com.skmtkytr.shutter.plist"
UPLOAD = "Library/LaunchAgents/com.skmtkytr.shutter.upload.plist"
MENU = "Library/LaunchAgents/com.skmtkytr.shutter.menu.plist"
CONFIG = ".config/shutter/config.toml"
TOOLS = ".config/mise/conf.d/shutter.toml"
fixture = """
[nas]
url = "smb://camera._smb._tcp.local/media"
mountpoint = "/Volumes/media"
[import]
photos = "pictures"
videos = "clips"
"""

with tempfile.TemporaryDirectory() as tmp:
    home = Path(tmp)
    src = home / "src"
    src.mkdir()
    for name in [".chezmoidata.toml", ".chezmoiignore", ".chezmoiignore.tmpl"]:
        shutil.copy(ROOT / name, src)
    for pattern in ["dot_config/**/*shutter*.tmpl", "dot_config/shutter/*.tmpl",
                    "Library/LaunchAgents/*shutter*.tmpl"]:
        for path in ROOT.glob(pattern):
            out = src / path.relative_to(ROOT)
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(path, out)

    def apply():
        subprocess.run(["chezmoi", "-S", src, "-D", home, "apply", "--force"],
                       check=True, env={"PATH": os.environ["PATH"], "HOME": tmp})

    apply()
    assert not any((home / name).exists() for name in [CONFIG, TOOLS, PLIST, MENU, UPLOAD])
    host = home / ".config/shutter/host.toml"
    host.parent.mkdir(parents=True, exist_ok=True)
    host.write_text(fixture)
    apply()
    config = tomllib.loads((home / CONFIG).read_text())
    assert config["nas"] == tomllib.loads(fixture)["nas"]
    assert config["camera"]["models"] == ["ILCE-7CM2", "Insta360 Luna Ultra"]
    assert config["import"] == dict(photos="pictures", videos="clips", date_format="20060102")
    assert config["behavior"] == dict(verify=True, auto_eject=True, notify=True, stage=True)
    assert (home / CONFIG).stat().st_mode & 0o077 == 0
    mise = tomllib.loads((home / TOOLS).read_text())
    assert mise == {
        "tools": {
            "github:skmtkytr/shutter": {"version": "latest", "minimum_release_age": "0s"},
            "exiftool": "latest",
        }
    }
    job = plistlib.loads((home / PLIST).read_bytes())
    assert job["StartOnMount"] and job["StartInterval"] == 300
    assert job["ProgramArguments"][0].startswith("/")
    assert job["ProgramArguments"][1:] == ["exec", "--", "shutter", "import"]
    assert job["EnvironmentVariables"]["MISE_EXEC_AUTO_INSTALL"] == "false"
    assert job["WorkingDirectory"] == tmp

    menu = plistlib.loads((home / MENU).read_bytes())
    assert menu["Label"] == "com.skmtkytr.shutter.menu"
    assert menu["ProgramArguments"] == [*job["ProgramArguments"][:-1], "menu"]
    assert menu["RunAtLoad"] and menu["LimitLoadToSessionType"] == "Aqua"
    assert menu["EnvironmentVariables"] == job["EnvironmentVariables"]
    assert "StartInterval" not in menu and "StartOnMount" not in menu

    upload = plistlib.loads((home / UPLOAD).read_bytes())
    assert upload["Label"] == "com.skmtkytr.shutter.upload"
    assert upload["ProgramArguments"] == [*job["ProgramArguments"][:-1], "upload"]
    assert upload["WorkingDirectory"] == tmp
    assert upload["EnvironmentVariables"] == job["EnvironmentVariables"]
    assert upload["RunAtLoad"] and upload["StartInterval"] == 60
    assert "KeepAlive" not in upload and "QueueDirectories" not in upload
    assert upload["StandardErrorPath"] == tmp + "/Library/Logs/shutter-upload.log"
