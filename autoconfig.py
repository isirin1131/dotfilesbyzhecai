#!/usr/bin/env python3
"""将 dotfiles 目录中的配置文件符号链接到 $HOME。"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="将 dotfiles 目录中的隐藏文件以及 .config / .local 子目录递归符号链接到 $HOME。"
    )
    parser.add_argument(
        "src_dir",
        help="dotfiles 源目录路径（例如 ./dotfiles）",
    )
    return parser.parse_args()


def safe_symlink(src: Path, dest: Path) -> None:
    if dest.exists() and not dest.is_symlink() and dest.is_dir():
        print(f"错误: 目标路径已存在且为真实目录，拒绝覆盖: {dest}", file=sys.stderr)
        sys.exit(1)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() or dest.is_symlink():
        dest.unlink()
    dest.symlink_to(src)


def link_subdir(src_root: Path, home: Path, subdir: str) -> None:
    sub_root = src_root / subdir
    if not sub_root.is_dir():
        return

    print(f"Processing {subdir} directory...")
    (home / subdir).mkdir(parents=True, exist_ok=True)

    for src_file in sorted(sub_root.rglob("*")):
        if not src_file.is_file():
            continue
        rel_path = src_file.relative_to(sub_root)
        dest_file = home / subdir / rel_path
        print(f"Creating symlink for {subdir}/{rel_path.as_posix()}")
        safe_symlink(src_file.resolve(), dest_file)


def main() -> int:
    args = parse_args()
    raw = args.src_dir.strip()
    if not raw:
        print("错误: 请传入有效的 dotfiles 目录路径", file=sys.stderr)
        return 1

    src_path = Path(raw).expanduser()
    if not src_path.is_dir():
        print(f"错误: 目录不存在: {args.src_dir}", file=sys.stderr)
        return 1

    src_root = src_path.resolve()
    home = Path.home().resolve()

    if src_root == Path(src_root.anchor):
        print("错误: 拒绝以根目录作为 dotfiles 源目录", file=sys.stderr)
        return 1
    if src_root == home:
        print("错误: 拒绝以家目录 ($HOME) 作为 dotfiles 源目录", file=sys.stderr)
        return 1

    # 处理顶层隐藏文件（排除 . 和 .. 以及目录）
    for entry in sorted(src_root.iterdir()):
        if not entry.name.startswith(".") or entry.name in {".", ".."}:
            continue
        if entry.is_file():
            print(f"Creating symlink for {entry.name}")
            safe_symlink(entry.resolve(), home / entry.name)

    link_subdir(src_root, home, ".config")
    link_subdir(src_root, home, ".local")

    print("Configuration complete!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
