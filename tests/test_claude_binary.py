import os
from mailsweep import classify


def test_env_override_wins(tmp_path, monkeypatch):
    fake = tmp_path / "claude"
    fake.write_text("#!/bin/sh\n")
    fake.chmod(0o755)
    monkeypatch.setenv("MAIL_SWEEP_CLAUDE_BIN", str(fake))
    assert classify.claude_binary() == str(fake)


def test_newest_bundled_copy_is_picked(tmp_path, monkeypatch):
    monkeypatch.delenv("MAIL_SWEEP_CLAUDE_BIN", raising=False)
    root = tmp_path / "Library/Application Support/Claude/claude-code"
    paths = []
    for ver in ["2.1.99", "2.1.335", "2.1.334"]:
        d = root / ver / "abc" / "claude.app" / "Contents" / "MacOS"
        d.mkdir(parents=True)
        f = d / "claude"
        f.write_text("#!/bin/sh\n")
        f.chmod(0o755)
        paths.append(str(f))
    monkeypatch.setattr(os.path, "expanduser", lambda p: p.replace("~", str(tmp_path)))
    assert "/2.1.335/" in classify.claude_binary()


def test_falls_back_to_path(tmp_path, monkeypatch):
    monkeypatch.delenv("MAIL_SWEEP_CLAUDE_BIN", raising=False)
    monkeypatch.setattr(os.path, "expanduser", lambda p: p.replace("~", str(tmp_path)))
    monkeypatch.setattr(classify.shutil, "which", lambda name: "/usr/local/bin/claude")
    assert classify.claude_binary() == "/usr/local/bin/claude"
