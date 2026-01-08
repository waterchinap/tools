#!/usr/bin/env -S uv run --directory /home/eric/00works/tools
"""
Zathura PDF Presentation Player
For cachyos + wayland + niri environment
Uses wtype for keyboard simulation, supports presentation mode
"""

import typer
from typing import Annotated
from types import FrameType
import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

from pypdf import PdfReader  # type: ignore

# ZATHURA_PID: int = 0


def check_dependencies() -> None:
    """Check if required dependencies are installed."""
    missing_deps: list[str] = []

    if shutil.which("zathura") is None:
        missing_deps.append("zathura")

    if shutil.which("wtype") is None:
        missing_deps.append("wtype")

    if missing_deps:
        print(f"缺少以下依赖: {' '.join(missing_deps)}")
        print("安装命令 (pacman):")
        print("  sudo pacman -S zathura wtype")
        sys.exit(1)


def check_pdf_file(pdf_file: str) -> None:
    """Check if the PDF file exists and is valid."""
    path = Path(pdf_file)

    if not path.is_file():
        print(f"错误: PDF文件不存在: {pdf_file}")
        sys.exit(1)

    if path.suffix.lower() != ".pdf":
        print(f"错误: 文件不是PDF格式: {pdf_file}")
        sys.exit(1)


def get_pdf_pages(pdf_file: str) -> int:
    """Get the total number of pages in a PDF file."""
    try:
        reader = PdfReader(pdf_file)
        pages = len(reader.pages)
        if pages > 0:
            return pages
    except Exception:
        pass

    print("错误: 无法获取PDF页数")
    sys.exit(1)


def cleanup(_signum: int | None = None, _frame: FrameType | None = None) -> None:
    """Cleanup function for graceful exit."""
    print("\n正在退出播放器...")

    if ZATHURA_PID != 0:
        try:
            os.kill(ZATHURA_PID, signal.SIGTERM)
        except ProcessLookupError:
            pass

    sys.exit(0)


def wtype(keys: str) -> None:
    """Send keyboard input using wtype."""
    subprocess.run(["wtype"] + keys.split())


def auto_play_pdf(pdf_file: str, duration: int = 5, loop: bool = False) -> None:
    """Auto-play a PDF file in presentation mode."""
    global ZATHURA_PID

    print(f"启动Zathura演示模式: {pdf_file}")
    print(f"每页显示时间: {duration}秒")
    print(f"循环播放: {loop}")

    total_pages = get_pdf_pages(pdf_file)
    print(f"PDF总页数: {total_pages}")

    print("启动Zathura演示模式...")
    zathura_process = subprocess.Popen(
        ["zathura", "--mode", "fullscreen", "-P", "1", pdf_file],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    ZATHURA_PID = zathura_process.pid

    time.sleep(2)

    try:
        os.kill(ZATHURA_PID, 0)
    except ProcessLookupError:
        print("错误: Zathura未能成功启动")
        sys.exit(1)

    print("开始自动播放 (按ESC或Ctrl+C退出)...")

    try:
        while True:
            page = 1

            while page <= total_pages:
                status = f"显示第 {page} 页" + (" (当前是第一页)" if page == 1 else "")
                print(f"{status} - ", end="", flush=True)

                for i in range(duration, 0, -1):
                    print(
                        f"\r{status} - 剩余 {i} 秒 (按ESC或Ctrl+C退出)",
                        end="",
                        flush=True,
                    )
                    time.sleep(1)

                    try:
                        os.kill(ZATHURA_PID, 0)
                    except ProcessLookupError:
                        print("\nZathura已关闭，播放器退出")
                        return

                print("\r" + " " * 50 + "\r", end="")

                if page < total_pages:
                    wtype("J")
                    time.sleep(0.1)

                page += 1

            if not loop:
                print("播放完成")
                wtype("q")
                break

            print("循环播放，返回第一页...")
            time.sleep(duration)
            wtype("gg")
            time.sleep(0.5)

        zathura_process.wait()
        print("播放器已关闭")
    except KeyboardInterrupt:
        cleanup()


def show_help() -> None:
    """Display help information."""
    print("""用法: autoppt.py [选项] <PDF文件>

选项:
  -d, --duration SECONDS    每页显示时间（秒），默认为5秒
  -l, --loop               循环播放
  -h, --help               显示此帮助信息

示例:
  autoppt.py presentation.pdf
  autoppt.py -d 10 presentation.pdf
  autoppt.py -d 8 -l document.pdf

注意: 适用于 Wayland 环境，使用 zathura 演示模式 (--mode=presentation)
      按 ESC 或 Ctrl+C 可随时退出播放""")


app = typer.Typer(add_completion=False)


@app.command()
def main(
    pdf_file: Annotated[str, typer.Argument(help="Path to the PDF file")],
    duration: Annotated[
        int, typer.Option("--duration", "-d", help="Seconds per page")
    ] = 5,
    loop: Annotated[bool, typer.Option("--loop", "-l", help="Loop playback")] = False,
) -> None:
    """Zathura PDF Presentation Player for cachyos + wayland + niri environment."""
    check_dependencies()
    check_pdf_file(pdf_file)

    signal.signal(signal.SIGINT, cleanup)
    signal.signal(signal.SIGTERM, cleanup)

    auto_play_pdf(pdf_file, duration, loop)


if __name__ == "__main__":
    app()
