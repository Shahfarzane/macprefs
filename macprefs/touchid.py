import os
import platform
import tempfile
import logging as log

from macprefs.utils import execute_shell

PAM_SUDO_FILE = "/etc/pam.d/sudo"
PAM_SUDO_LOCAL_FILE = "/etc/pam.d/sudo_local"
PAM_TID_LINE = "auth       sufficient     pam_tid.so"


def supports_touchid():
    """Check if this Mac supports Touch ID."""
    from shutil import which

    if which("bioutil"):
        try:
            output = execute_shell(["bioutil", "-r"], suppress_errors=True)
            if "Touch ID" in output:
                return True
        except Exception:
            pass
    if platform.machine() == "arm64":
        return True
    return False


def _is_sonoma_or_later():
    """Check if sudo file references sudo_local (Sonoma+ behavior)."""
    if not os.path.exists(PAM_SUDO_FILE):
        return False
    try:
        with open(PAM_SUDO_FILE, "r") as f:
            return "sudo_local" in f.read()
    except (IOError, PermissionError):
        return False


def is_touchid_configured():
    """Check if Touch ID is configured for sudo."""
    if os.path.exists(PAM_SUDO_LOCAL_FILE):
        try:
            with open(PAM_SUDO_LOCAL_FILE, "r") as f:
                if "pam_tid.so" in f.read():
                    return True
        except (IOError, PermissionError):
            pass
    if os.path.exists(PAM_SUDO_FILE):
        try:
            with open(PAM_SUDO_FILE, "r") as f:
                if "pam_tid.so" in f.read():
                    return True
        except (IOError, PermissionError):
            pass
    return False


def get_status():
    """Return human-readable Touch ID status."""
    if is_touchid_configured():
        return "Touch ID is enabled for sudo"
    return "Touch ID is not configured for sudo"


def _write_via_sudo(content, dest):
    """Write content to a temp file, then sudo mv it into place."""
    fd, tmp_path = tempfile.mkstemp(prefix="macprefs_pam_")
    try:
        os.write(fd, content.encode("utf-8"))
        os.close(fd)
        execute_shell(["sudo", "mv", tmp_path, dest])
        execute_shell(["sudo", "chmod", "444", dest])
        execute_shell(["sudo", "chown", "root:wheel", dest])
        return True
    except Exception as e:
        log.error("Failed to write %s: %s", dest, e)
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        return False


def enable():
    """Enable Touch ID for sudo. Returns True on success."""
    if is_touchid_configured():
        log.info("Touch ID is already enabled")
        return True

    if _is_sonoma_or_later():
        # Use sudo_local file (Sonoma+)
        if os.path.exists(PAM_SUDO_LOCAL_FILE):
            with open(PAM_SUDO_LOCAL_FILE, "r") as f:
                content = f.read()
            content = content.rstrip("\n") + "\n" + PAM_TID_LINE + "\n"
        else:
            content = "# sudo_local: local customizations for sudo\n" + PAM_TID_LINE + "\n"
        return _write_via_sudo(content, PAM_SUDO_LOCAL_FILE)

    # Legacy: modify sudo file directly
    if not os.path.exists(PAM_SUDO_FILE):
        log.error("PAM sudo file not found: %s", PAM_SUDO_FILE)
        return False

    with open(PAM_SUDO_FILE, "r") as f:
        lines = f.readlines()

    # Insert after the comment block
    new_lines = []
    inserted = False
    for line in lines:
        if not inserted and not line.startswith("#") and line.strip():
            new_lines.append(PAM_TID_LINE + "\n")
            inserted = True
        new_lines.append(line)

    if not inserted:
        new_lines.append(PAM_TID_LINE + "\n")

    return _write_via_sudo("".join(new_lines), PAM_SUDO_FILE)


def disable():
    """Disable Touch ID for sudo. Returns True on success."""
    if not is_touchid_configured():
        log.info("Touch ID is not currently enabled")
        return True

    success = True

    # Remove from sudo_local if present
    if os.path.exists(PAM_SUDO_LOCAL_FILE):
        try:
            with open(PAM_SUDO_LOCAL_FILE, "r") as f:
                lines = f.readlines()
            filtered = [l for l in lines if "pam_tid.so" not in l]
            if len(filtered) != len(lines):
                if not _write_via_sudo("".join(filtered), PAM_SUDO_LOCAL_FILE):
                    success = False
        except (IOError, PermissionError) as e:
            log.error("Failed to read %s: %s", PAM_SUDO_LOCAL_FILE, e)
            success = False

    # Remove from sudo if present (legacy cleanup)
    if os.path.exists(PAM_SUDO_FILE):
        try:
            with open(PAM_SUDO_FILE, "r") as f:
                content = f.read()
            if "pam_tid.so" in content:
                lines = content.splitlines(keepends=True)
                filtered = [l for l in lines if "pam_tid.so" not in l]
                if not _write_via_sudo("".join(filtered), PAM_SUDO_FILE):
                    success = False
        except (IOError, PermissionError) as e:
            log.error("Failed to read %s: %s", PAM_SUDO_FILE, e)
            success = False

    return success


def interactive_toggle():
    """Show status and prompt to enable/disable."""
    status = get_status()
    print(status)
    if is_touchid_configured():
        response = input("Disable Touch ID for sudo? [y/N] ").strip().lower()
        if response in ("y", "yes"):
            if disable():
                print("Touch ID disabled for sudo")
            else:
                print("Failed to disable Touch ID")
    else:
        response = input("Enable Touch ID for sudo? [y/N] ").strip().lower()
        if response in ("y", "yes"):
            if enable():
                print("Touch ID enabled for sudo")
            else:
                print("Failed to enable Touch ID")
