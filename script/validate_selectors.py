# -*- coding: utf-8 -*-
"""Validate all *_SEL selector constants in browser package against DOM snapshots."""
import re
import sys
from pathlib import Path

sys.path.insert(0, r"D:\WebAutomation")

from browser.login import login_page
from browser.playback import playback_page, time_axis
from browser.picture import picture_list_panel, picture_page
from browser.preview import (
    channel_switch,
    extend_panel,
    preset_func_panel,
    ptz_panel,
    side_func_panel,
    speed_slider,
    thermal_panel,
    tool_box,
)
from browser.setup import (
    advanced_panel,
    alarm_panel,
    channel_panel,
    misc_panel,
    network_panel,
    others_panel,
    platform_panel,
    record_panel,
    setup_page,
    system_panel,
)

MODULES = [
    login_page, ptz_panel, speed_slider, extend_panel, tool_box,
    channel_switch, preset_func_panel, thermal_panel, side_func_panel,
    playback_page, time_axis, picture_page, picture_list_panel,
    setup_page, network_panel, advanced_panel, platform_panel,
    others_panel, channel_panel, alarm_panel, record_panel,
    system_panel, misc_panel,
]

html = Path(r"D:\WebAutomation\score_code\preview.html").read_text(encoding="utf-8")
ids = set(re.findall(r'id="([^"]+)"', html))
classes = set()
for m in re.findall(r'class="([^"]*)"', html):
    classes.update(m.split())

TAGS = ("td", "a", "input", "button", "i", "ul", "span", "textarea", "img")

missing = []
checked = 0
for mod in MODULES:
    for obj in vars(mod).values():
        if not isinstance(obj, type):
            continue
        for attr in dir(obj):
            if not attr.endswith("_SEL"):
                continue
            sel = getattr(obj, attr)
            if not isinstance(sel, str) or not sel:
                continue
            checked += 1
            # strip pseudo / text filters
            sel_clean = re.sub(r":text-is\([^)]*\)|:has-text\([^)]*\)", "", sel)
            parts = sel_clean.split()
            ok = True
            for part in parts:
                part = part.strip()
                if part.startswith("#"):
                    if part[1:] not in ids:
                        ok = False
                elif part.startswith("."):
                    if part[1:] not in classes:
                        ok = False
                elif part.startswith("[") or part in TAGS or ">" == part:
                    continue
                else:
                    # e.g. 'input[type=checkbox]' or 'td'
                    base = re.match(r"[a-zA-Z]+", part)
                    if base and base.group(0) not in TAGS:
                        ok = False
            if not ok:
                missing.append((obj.__name__, attr, sel))

print(f"checked {checked} selectors across {len(MODULES)} modules")
if missing:
    print(f"MISSING {len(missing)}:")
    for mod, attr, sel in missing:
        print(f"  {mod}.{attr} = {sel!r}")
    sys.exit(1)
print("all selectors exist in DOM snapshot")
