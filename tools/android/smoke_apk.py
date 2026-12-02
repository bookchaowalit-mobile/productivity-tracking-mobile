"""Exercise the TrackIt debug APK on a fresh Android emulator."""

import argparse
import os
import re
import subprocess
import tempfile
import time
from pathlib import Path
from xml.etree import ElementTree

APP = "com.bookchaowalit.trackingmobile"
ACTIVITY = f"{APP}/com.tns.NativeScriptActivity"
SERIAL = "emulator-5554"
IMAGE = "system-images;android-34;google_apis;x86_64"
HIERARCHY = "/data/local/tmp/trackit-smoke.xml"
ITEM = "TrackItSmokeBook"


def output(command, *, timeout=30, **kwargs):
    return subprocess.run(command, check=True, capture_output=True, text=True, timeout=timeout, **kwargs).stdout.strip()


def wait_for_boot(adb, emulator):
    deadline = time.monotonic() + 360
    while time.monotonic() < deadline:
        if emulator.poll() is not None:
            raise RuntimeError(f"Android emulator exited with status {emulator.returncode}")
        try:
            if output([*adb, "shell", "getprop", "sys.boot_completed"], timeout=5) == "1":
                return
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            pass
        time.sleep(2)
    raise RuntimeError("Android emulator did not boot within six minutes")


def find_node(tree, label):
    expected = label.casefold()
    for node in tree.iter("node"):
        if node.get("package") != APP:
            continue
        text = node.get("text", "").casefold()
        description = node.get("content-desc", "").casefold()
        # NativeScript appends the visible text after its accessibility label.
        if text == expected or description == expected or description.startswith(f"{expected}. "):
            return node
    return None


def wait_for_node(adb, label):
    deadline = time.monotonic() + 45
    last_tree = None
    while time.monotonic() < deadline:
        try:
            output([*adb, "shell", "rm", "-f", HIERARCHY], timeout=5)
            output([*adb, "shell", "uiautomator", "dump", "--compressed", HIERARCHY], timeout=12)
            xml = output([*adb, "exec-out", "cat", HIERARCHY], timeout=5)
            last_tree = ElementTree.fromstring(xml)
            node = find_node(last_tree, label)
        except (ElementTree.ParseError, subprocess.CalledProcessError, subprocess.TimeoutExpired):
            node = None
        if node is not None:
            return node
        time.sleep(1)
    if last_tree is not None:
        packages = sorted({node.get("package", "") for node in last_tree.iter("node")})
        labels = sorted(
            {
                value[:100]
                for node in last_tree.iter("node")
                if node.get("package") == APP
                for value in (node.get("text", ""), node.get("content-desc", ""))
                if value
            }
        )
        print(f"Packages on screen: {packages}", flush=True)
        print(f"TrackIt labels on screen: {labels[:20]}", flush=True)
    raise RuntimeError(f"TrackIt did not show {label!r}")


def tap(adb, label):
    node = wait_for_node(adb, label)
    bounds = re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", node.get("bounds", ""))
    if bounds is None:
        raise RuntimeError(f"TrackIt control {label!r} has unusable bounds")
    left, top, right, bottom = (int(value) for value in bounds.groups())
    if left >= right or top >= bottom:
        raise RuntimeError(f"TrackIt control {label!r} is off screen")
    output([*adb, "shell", "input", "tap", str((left + right) // 2), str((top + bottom) // 2)])


def launch(adb):
    launched = output([*adb, "shell", "am", "start", "-W", "-n", ACTIVITY])
    if "Status: ok" not in launched.splitlines():
        raise RuntimeError(f"Android did not start {ACTIVITY}: {launched}")
    wait_for_node(adb, "Add item to track")


def exercise(adb, apk):
    output([*adb, "shell", "wm", "dismiss-keyguard"])
    api = output([*adb, "shell", "getprop", "ro.build.version.sdk"])
    if api != "34":
        raise RuntimeError(f"Expected Android API 34, found {api!r}")
    output([*adb, "install", str(apk)], timeout=90)
    launch(adb)
    print("TrackIt APK installed and Library rendered on Android API 34", flush=True)

    tap(adb, "Add item to track")
    wait_for_node(adb, "Add to TrackIt")
    output([*adb, "shell", "input", "text", ITEM])
    tap(adb, "Next")
    tap(adb, "Books")
    wait_for_node(adb, "Length in pages (leave blank if unknown)")
    output([*adb, "shell", "input", "text", "10"])
    tap(adb, "Add")
    wait_for_node(adb, ITEM)

    output([*adb, "shell", "am", "force-stop", APP])
    launch(adb)
    wait_for_node(adb, ITEM)
    print("Synthetic library item persisted after force-stop and relaunch", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", type=Path)
    apk = parser.parse_args().apk.resolve(strict=True)
    sdk = Path(os.environ["ANDROID_HOME"])
    adb_path = str(sdk / "platform-tools" / "adb")
    adb = [adb_path, "-s", SERIAL]
    if any(line.split()[:1] == [SERIAL] for line in output([adb_path, "devices"]).splitlines()):
        raise RuntimeError(f"{SERIAL} already exists; the smoke test requires a new emulator")

    with tempfile.TemporaryDirectory(prefix="trackit-avd-") as directory:
        env = {**os.environ, "ANDROID_AVD_HOME": directory}
        output(["avdmanager", "create", "avd", "-n", "trackit-smoke", "-k", IMAGE], input="no\n", env=env)
        log = Path(directory) / "emulator.log"
        accel = "auto" if os.access("/dev/kvm", os.R_OK | os.W_OK) else "off"
        print(f"Starting Android emulator with VM acceleration {accel}", flush=True)
        command = [
            str(sdk / "emulator" / "emulator"),
            "-avd",
            "trackit-smoke",
            "-port",
            "5554",
            "-accel",
            accel,
            "-gpu",
            "swiftshader",
            "-no-window",
            "-no-audio",
            "-no-boot-anim",
            "-no-snapshot",
        ]
        with (
            log.open("w") as log_file,
            subprocess.Popen(command, env=env, stdout=log_file, stderr=subprocess.STDOUT) as emulator,
        ):
            try:
                wait_for_boot(adb, emulator)
                exercise(adb, apk)
            except (RuntimeError, subprocess.SubprocessError):
                print("Android emulator log tail:", flush=True)
                print("\n".join(log.read_text(errors="replace").splitlines()[-30:]), flush=True)
                try:
                    crash = output([*adb, "logcat", "-b", "crash", "-d", "-t", "35"], timeout=5)
                    if crash:
                        print(f"Android crash log:\n{crash}", flush=True)
                except subprocess.SubprocessError:
                    pass
                raise
            finally:
                emulator.terminate()
                try:
                    emulator.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    emulator.kill()


if __name__ == "__main__":
    main()
