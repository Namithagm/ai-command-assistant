"""
Downloader Module — Download a file and auto-extract if it's an archive
Supports: .zip, .tar.gz, .tgz, .tar.bz2, .tar.xz, .rar, .7z
"""

import os
import zipfile
import tarfile
import shutil
import urllib.request
from pathlib import Path


DOWNLOAD_DIR = r"C:\Users\Namitha\Downloads\VoiceAssistant"


def download_and_extract(url: str, dest_dir: str = DOWNLOAD_DIR) -> str:
    """
    Downloads a file from URL, then auto-extracts if it's an archive.
    Returns a status string (spoken as feedback).
    """
    os.makedirs(dest_dir, exist_ok=True)

    filename = _get_filename(url)
    filepath = os.path.join(dest_dir, filename)

    # --- Download ---
    print(f"  Downloading: {url}")
    print(f"  Saving to:   {filepath}")
    try:
        urllib.request.urlretrieve(url, filepath, reporthook=_progress)
        print()
    except Exception as e:
        return f"Download failed: {e}"

    print(f"  Downloaded: {filename}")

    # --- Extract if archive ---
    extract_dir = os.path.join(dest_dir, _stem(filename))
    result = _extract(filepath, extract_dir)

    return result


def _extract(filepath: str, extract_dir: str) -> str:
    """Detects archive type and extracts. Returns feedback string."""
    fname = filepath.lower()

    # ZIP
    if fname.endswith(".zip"):
        return _extract_zip(filepath, extract_dir)

    # TAR variants
    if any(fname.endswith(ext) for ext in [".tar.gz", ".tgz", ".tar.bz2", ".tar.xz", ".tar"]):
        return _extract_tar(filepath, extract_dir)

    # RAR
    if fname.endswith(".rar"):
        return _extract_rar(filepath, extract_dir)

    # 7z
    if fname.endswith(".7z"):
        return _extract_7z(filepath, extract_dir)

    # Not an archive — just open the folder
    _open_folder(os.path.dirname(filepath))
    return f"Downloaded {os.path.basename(filepath)} — not an archive, saved to {os.path.dirname(filepath)}"


def _extract_zip(filepath: str, extract_dir: str) -> str:
    try:
        os.makedirs(extract_dir, exist_ok=True)
        with zipfile.ZipFile(filepath, "r") as z:
            z.extractall(extract_dir)
        _open_folder(extract_dir)
        return f"Extracted ZIP to {extract_dir}"
    except Exception as e:
        return f"ZIP extraction failed: {e}"


def _extract_tar(filepath: str, extract_dir: str) -> str:
    try:
        os.makedirs(extract_dir, exist_ok=True)
        with tarfile.open(filepath, "r:*") as t:
            t.extractall(extract_dir)
        _open_folder(extract_dir)
        return f"Extracted archive to {extract_dir}"
    except Exception as e:
        return f"TAR extraction failed: {e}"


def _extract_rar(filepath: str, extract_dir: str) -> str:
    try:
        import rarfile
        os.makedirs(extract_dir, exist_ok=True)
        with rarfile.RarFile(filepath) as r:
            r.extractall(extract_dir)
        _open_folder(extract_dir)
        return f"Extracted RAR to {extract_dir}"
    except ImportError:
        return "RAR support needs rarfile. Run: pip install rarfile"
    except Exception as e:
        return f"RAR extraction failed: {e}"


def _extract_7z(filepath: str, extract_dir: str) -> str:
    try:
        import py7zr
        os.makedirs(extract_dir, exist_ok=True)
        with py7zr.SevenZipFile(filepath, mode="r") as z:
            z.extractall(path=extract_dir)
        _open_folder(extract_dir)
        return f"Extracted 7z to {extract_dir}"
    except ImportError:
        return "7z support needs py7zr. Run: pip install py7zr"
    except Exception as e:
        return f"7z extraction failed: {e}"


def _open_folder(path: str):
    """Opens the folder in the system file explorer."""
    import platform
    import subprocess
    try:
        system = platform.system()
        if system == "Darwin":
            subprocess.Popen(["open", path])
        elif system == "Windows":
            os.startfile(path)
        else:
            subprocess.Popen(["xdg-open", path])
    except Exception:
        pass


def _get_filename(url: str) -> str:
    """Extract filename from URL."""
    name = url.split("?")[0].split("/")[-1]
    return name if name else "downloaded_file"


def _stem(filename: str) -> str:
    """Return filename without extension(s), used as extract folder name."""
    p = Path(filename)
    # Handle double extensions like .tar.gz
    if p.suffix in (".gz", ".bz2", ".xz") and p.stem.endswith(".tar"):
        return Path(p.stem).stem
    return p.stem


def _progress(block_num, block_size, total_size):
    """Simple download progress indicator."""
    if total_size > 0:
        downloaded = block_num * block_size
        pct = min(100, int(downloaded * 100 / total_size))
        bar = ("█" * (pct // 5)).ljust(20)
        print(f"\r  [{bar}] {pct}%", end="", flush=True)
