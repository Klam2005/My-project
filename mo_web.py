"""One-click local launcher. Only this file uses the Python standard library."""
from pathlib import Path
import hashlib
import os
import socket
import subprocess
import sys
import time
import urllib.request
import webbrowser

ROOT = Path(__file__).resolve().parent


def environment():
    if sys.version_info < (3, 11):
        raise RuntimeError("Cần Python 3.11 trở lên. Hãy cài Python rồi mở lại MO_WEB.cmd.")
    venv = ROOT / ".venv"
    exe = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not exe.is_file():
        print("Đang chuẩn bị môi trường Python…", flush=True)
        subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True)
    req = ROOT / "requirements.txt"
    marker = venv / "beautyrec-requirements.sha256"
    digest = hashlib.sha256(req.read_bytes()).hexdigest()
    valid = marker.exists() and marker.read_text(encoding="ascii").strip() == digest
    if valid:
        check = subprocess.run([str(exe), "-c", "import streamlit, scipy, pandas, numpy, PIL"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        valid = check.returncode == 0
    if not valid:
        print("Đang cài thư viện. Lần đầu cần kết nối mạng, bạn giữ cửa sổ này mở nhé.", flush=True)
        subprocess.run([str(exe), "-m", "pip", "install", "--disable-pip-version-check", "-r", str(req)], check=True)
        marker.write_text(digest, encoding="ascii")
    return exe


def free_port():
    for port in range(8501, 8531):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            try:
                sock.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    raise RuntimeError("Các cổng 8501–8530 đều đang được dùng. Hãy đóng một phiên Streamlit cũ rồi mở lại.")


def open_app(exe):
    port = free_port()
    url = f"http://127.0.0.1:{port}"
    print(f"Đang mở BeautyRec Lab tại {url}", flush=True)
    proc = subprocess.Popen([str(exe), "-m", "streamlit", "run", "app.py", "--server.headless=true",
                             "--server.address=127.0.0.1", f"--server.port={port}"], cwd=ROOT)
    try:
        client = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        deadline = time.monotonic() + 75
        while time.monotonic() < deadline:
            if proc.poll() is not None:
                raise RuntimeError("Streamlit dừng khi khởi động. Xem thông báo ngay phía trên.")
            try:
                with client.open(url + "/_stcore/health", timeout=1.0) as reply:
                    if reply.status == 200:
                        break
            except OSError:
                pass
            time.sleep(0.25)
        else:
            raise RuntimeError("Chờ quá lâu khi mở web. Hãy xem thông báo Streamlit trong cửa sổ này.")
        print(f"Nếu trình duyệt chưa tự mở, hãy mở {url}. Giữ cửa sổ này khi dùng web.", flush=True)
        webbrowser.open(url)
        return proc.wait()
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    try:
        sys.exit(open_app(environment()))
    except KeyboardInterrupt:
        pass
    except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f"Không mở được BeautyRec Lab. {exc}", flush=True)
        sys.exit(1)
