import subprocess
import sys


def test_module_cli_accepts_geopotential_altitude():
    result = subprocess.run(
        [sys.executable, "-m", "aerospace_toolkit", "11000", "--geopotential"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "11019.068 m" in result.stdout
    assert "216.650 K" in result.stdout
    assert "22632.1 Pa" in result.stdout


def test_module_cli_reports_invalid_altitude():
    result = subprocess.run(
        [sys.executable, "-m", "aerospace_toolkit", "-1"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 2
    assert "geometric altitude must be finite and between" in result.stderr
