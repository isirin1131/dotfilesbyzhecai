#!/bin/bash

src_root="${1%/}"
if [ -z "$src_root" ] || [ ! -d "$src_root" ]; then
    echo "Usage: $0 <dotfiles-dir>" >&2
    exit 1
fi

# 处理 dotfiles 目录中的隐藏文件（除了 . 和 ..）
for file in "$src_root"/.[!.]*; do
    if [ -f "$file" ]; then
        name=$(basename "$file")
        echo "Creating symlink for $name"
        ln -sf "$(realpath "$file")" ~/"$name"
    fi
done

# 递归处理 .config 与 .local 目录
link_subdir() {
    local subdir="$1"
    if [ -d "$src_root/$subdir" ]; then
        echo "Processing $subdir directory..."
        mkdir -p "$HOME/$subdir"

        find "$src_root/$subdir" -type f | while IFS= read -r src_file; do
            rel_path="${src_file#$src_root/$subdir/}"
            dest_file="$HOME/$subdir/$rel_path"

            mkdir -p "$(dirname "$dest_file")"

            echo "Creating symlink for $subdir/$rel_path"
            ln -sf "$(realpath "$src_file")" "$dest_file"
        done
    fi
}

link_subdir ".config"
link_subdir ".local"

echo "Configuration complete!"
