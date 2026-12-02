"""macOS static archive helper for CMake Ninja response files (@target.rsp)."""
import os
import shlex
import subprocess
import sys
import tempfile

def main():
    if len(sys.argv) < 2:
        sys.exit(1)
    out = sys.argv[1]
    objs = []
    for arg in sys.argv[2:]:
        if arg.startswith("@"):
            text = open(arg[1:], "r", encoding="utf-8").read()
            objs.extend(shlex.split(text))
        else:
            objs.append(arg)
    if os.path.exists(out):
        os.unlink(out)
    fd, list_path = tempfile.mkstemp(prefix="mac_ar_", suffix=".txt")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            for obj in objs:
                f.write(obj + "\n")
        rc = subprocess.run(["/usr/bin/libtool", "-static", "-no_warning_for_no_symbols", "-o", out, "-filelist", list_path]).returncode
        sys.exit(rc)
    finally:
        if os.path.exists(list_path):
            os.unlink(list_path)

if __name__ == "__main__":
    main()
