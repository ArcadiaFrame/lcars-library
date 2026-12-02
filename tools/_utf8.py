"""Imported by every tool for its side effect: keep print() working on Windows.

Files are already read and written as UTF-8 explicitly. This covers the console:
when output is piped or redirected on Windows, Python falls back to the ANSI code
page (cp1252) and crashes on names like "T'Pol" with curly quotes or "Kirk → Spock".
With this, PYTHONUTF8=1 is no longer needed.
"""
import sys

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure") and (_stream.encoding or "").lower().replace("-", "") != "utf8":
        _stream.reconfigure(encoding="utf-8", errors="replace")
