#!/usr/bin/env python3
"""Package build/bin/STAR into a self-contained macOS .app bundle."""

from __future__ import annotations

import argparse
import os
import plistlib
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BIN = ROOT / "build" / "bin"
ICON = ROOT / "src" / "star" / "AppIcon.icns"
SETTINGS_TEMPLATE = ROOT / "STAR settings.ini"
ISO_PATH_FILE = ROOT / "game" / "iso_path.txt"

DYLIBS = (
    "libpcsx2gs.dylib",
    "libMoltenVK.dylib",
    "libSDL3.0.dylib",
    "libshaderc_shared.1.dylib",
)

SYMLINKS = {
    "libSDL3.dylib": "libSDL3.0.dylib",
    "libshaderc_shared.dylib": "libshaderc_shared.1.dylib",
}


def build_app_bundle(dest_app: Path) -> None:
    exe_src = BIN / "STAR"
    res_src = BIN / "resources"
    if not exe_src.is_file():
        raise FileNotFoundError(f"Missing built binary: {exe_src} (run tools/build.py build first)")
    if not res_src.is_dir():
        raise FileNotFoundError(f"Missing runtime resources directory: {res_src}")
    if not ICON.is_file():
        raise FileNotFoundError(f"Missing macOS icon: {ICON}")

    staging = dest_app.with_name(f".{dest_app.name}.staging")
    if staging.exists():
        shutil.rmtree(staging)

    contents = staging / "Contents"
    macos = contents / "MacOS"
    resources = contents / "Resources"
    macos.mkdir(parents=True, exist_ok=True)
    resources.mkdir(parents=True, exist_ok=True)

    plist = {
        "CFBundleDevelopmentRegion": "en",
        "CFBundleDisplayName": "STAR: Shadow Tower Abyss",
        "CFBundleExecutable": "STAR",
        "CFBundleIconFile": "AppIcon",
        "CFBundleIdentifier": "com.star.shadowtowerabyss",
        "CFBundleInfoDictionaryVersion": "6.0",
        "CFBundleName": "STAR",
        "CFBundlePackageType": "APPL",
        "CFBundleShortVersionString": "0.9.2",
        "CFBundleVersion": "0.9.2",
        "LSApplicationCategoryType": "public.app-category.role-playing-games",
        "LSMinimumSystemVersion": "14.0",
        "NSHighResolutionCapable": True,
        "NSSupportsAutomaticGraphicsSwitching": True,
    }
    with open(contents / "Info.plist", "wb") as f:
        plistlib.dump(plist, f)

    shutil.copy2(exe_src, macos / "STAR")
    os.chmod(macos / "STAR", 0o755)

    for lib in DYLIBS:
        src = BIN / lib
        if not src.is_file():
            raise FileNotFoundError(f"Missing shared library: {src}")
        dst = macos / lib
        shutil.copy2(src, dst)
        os.chmod(dst, 0o755)

    for link_name, target_name in SYMLINKS.items():
        (macos / link_name).symlink_to(target_name)

    shutil.copytree(res_src, resources / "resources")
    shutil.copy2(ICON, resources / "AppIcon.icns")
    if SETTINGS_TEMPLATE.is_file():
        shutil.copy2(SETTINGS_TEMPLATE, resources / "STAR settings.ini")

    # Let gs_pcsx2_backend.cpp find executable_dir/resources cleanly too.
    (macos / "resources").symlink_to("../Resources/resources")

    subprocess.run(
        ["codesign", "--force", "--deep", "--sign", "-", str(staging)],
        check=True,
    )

    if dest_app.exists():
        shutil.rmtree(dest_app)
    staging.rename(dest_app)


def seed_user_support_settings() -> None:
    support_dir = Path.home() / "Library" / "Application Support" / "STAR"
    support_dir.mkdir(parents=True, exist_ok=True)
    user_settings = support_dir / "STAR settings.ini"
    if not user_settings.exists() and SETTINGS_TEMPLATE.is_file():
        shutil.copy2(SETTINGS_TEMPLATE, user_settings)
    if ISO_PATH_FILE.is_file() and user_settings.is_file():
        iso = ISO_PATH_FILE.read_text(encoding="utf-8", errors="ignore").strip()
        if iso and Path(iso).is_file():
            lines = user_settings.read_text(encoding="utf-8").splitlines()
            updated = []
            replaced = False
            for line in lines:
                if line.strip().startswith("disc_image") and "=" in line:
                    key, _, val = line.partition("=")
                    if not val.strip():
                        updated.append(f"disc_image = {iso}")
                        replaced = True
                        continue
                updated.append(line)
            if replaced:
                user_settings.write_text("\n".join(updated) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build STAR.app bundle for macOS.")
    parser.add_argument(
        "--output",
        type=Path,
        default=BIN / "STAR.app",
        help="Destination .app path (default: build/bin/STAR.app)",
    )
    parser.add_argument(
        "--install",
        action="store_true",
        help="Also install to /Applications/STAR.app and seed user settings",
    )
    args = parser.parse_args()

    out = args.output.expanduser().resolve()
    build_app_bundle(out)
    print(f"Built {out}")

    if args.install:
        app_dest = Path("/Applications/STAR.app")
        build_app_bundle(app_dest)
        seed_user_support_settings()
        lsregister = Path(
            "/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister"
        )
        if lsregister.exists():
            subprocess.run([str(lsregister), "-f", str(app_dest)], check=False)
        print(f"Installed {app_dest}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
