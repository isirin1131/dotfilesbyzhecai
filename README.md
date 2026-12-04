# dotfilesbyzhecai

个人 dotfiles 仓库，管理 Neovim、Git 和 Vim 的配置，通过符号链接脚本安装。

## 安装

```bash
./autoconfig.py ./dotfiles
```

使用纯标准库 Python 3 将 `dotfiles/` 中的文件递归地符号链接到 `$HOME`，自动处理 `.config/` 与 `.local/` 子目录结构。
注意：新增配置文件后需要重新运行一次该脚本，新文件才会被链接。

## 目录结构

```
dotfiles/
├── .config/
│   ├── git/repo-template/AGENTS.md  # 新建仓库时复制的 AGENTS.md 模板
│   └── nvim/                        # Neovim 配置（lazy.nvim）
├── .local/bin/git-init-multi        # 初始化多端 remote + AGENTS.md 的 Git 子命令
├── .gitconfig                       # Git 用户、别名、编辑器、全局 ignore、提交模板
├── .gitignore_global
├── .gitmessage                      # 约定式提交模板
└── .vimrc                           # Vim 配置
```

## Neovim 配置

- **插件管理器：** lazy.nvim（在 `init.lua` 中引导启动）
- **Leader 键：** 空格
- **插件定义：** `lua/plugins/` 下每个文件返回一个 lazy.nvim spec，自动导入
- **外部依赖（brew）：** `tree-sitter-cli`（编译 parser）、`tinymist`（Typst LSP 与预览），以及 `pyright`、`typescript-language-server`、`jdtls`；C / C++ 用 `clangd`，Xcode Command Line Tools 已自带 `/usr/bin/clangd`，无需额外安装
- **已关闭：** Python 3 provider（未使用 Python 插件，省去打开 `.py` 时的探测耗时）

| 文件 | 内容 |
| --- | --- |
| `ui.lua` | nvim-tree、lualine、gruvbox（透明模式） |
| `fzf.lua` | fzf-lua 模糊搜索 |
| `git.lua` | gitsigns（行内 blame、diff） |
| `lsp.lua` | nvim-lspconfig（pyright / ts_ls / jdtls / clangd / tinymist），Typst 浏览器预览 |
| `trouble.lua` | Trouble（诊断列表） |
| `completion.lua` | blink.cmp 自动补全 |
| `treesitter.lua` | nvim-treesitter（main 分支）：安装 parser，FileType 时启用高亮 |
| `render-markdown.lua` | render-markdown.nvim（Markdown 在 buffer 内渲染） |

### C / C++（clangd）

`clangd` 在 `.c` / `.cpp` 上自动 attach，通用 LSP 键位（`gd`、`gr`、`K`、`<leader>rn`）与 Trouble 诊断直接可用，补全走 blink.cmp。

- **解析精度：** 项目根放 `compile_commands.json`（CMake 加 `-DCMAKE_EXPORT_COMPILE_COMMANDS=ON`，或用 `bear -- make` 生成），clangd 就按真实编译标志解析；没有该文件时退化为推测模式，仍可跳转和补全。
- **clangd 自带命令：** `:LspClangdSwitchSourceHeader`（源文件 / 头文件互跳）、`:LspClangdShowSymbolInfo`。
- **坑：** `compile_flags.txt` 对该目录下所有文件生效。C 与 C++ 混放的目录不要在里写 `-std=c11`，否则 C++ 会按 C 解析并报一堆错；混放场景请用 `compile_commands.json`。
- **换上游 clangd：** Apple 自带的 `/usr/bin/clangd` 能自动找到 Xcode SDK 与 libc++ 头文件，够用；想用 LLVM 官方版本可 `brew install llvm`，再把 `clangd` 的 `cmd` 指向 `$(brew --prefix llvm)/bin/clangd`。

### 常用快捷键

Leader 键为空格，以下为全部自定义键位：

**通用**

- `<leader>z` — 跳回上一个位置（等同 `<C-o>`）
- `<leader>e` — 切换文件树（nvim-tree）

**fzf-lua 模糊搜索**

- `<leader>ff` — 找文件
- `<leader>fg` — 全局搜索（live grep）
- `<leader>fb` — buffer 列表（`alt-x` 关闭选中 buffer）
- `<leader>ls` — 当前文件 LSP 符号
- `<leader>gf` — git status 文件列表

**Git（gitsigns）**

- `<leader>gd` — 查看当前文件 diff
- `<leader>gr` — 还原当前文件的改动

**LSP**（attach 后生效）

- `gd` — 跳转定义
- `gr` — 查找引用
- `K` — 悬浮文档
- `<leader>rn` — 重命名符号
- `<leader>xx` — 当前 buffer 的诊断列表（Trouble）
- `<leader>XX` — 全部诊断列表（Trouble）

**预览**

- `<leader>mp` — 切换 Markdown 渲染（Markdown buffer）
- `<leader>tp` — 开启 / 关闭 Typst 浏览器预览（tinymist attach 后）

**补全（blink.cmp 默认键位）**

- `<C-n>` / `<C-p>` — 选择下 / 上一项
- `<C-y>` — 确认
- `<C-e>` — 关闭菜单
- `<C-space>` — 手动唤起 / 切换文档浮窗

## 其他脚本

- `autofetch.sh` — 扫描 `$HOME` 一级子目录下的 git 仓库，批量 `git fetch --all --prune`
- `git init-multi [目录]`（位于 `dotfiles/.local/bin/git-init-multi`）— 初始化 Git 仓库、复制 `~/.config/git/repo-template/AGENTS.md`（已有则跳过），绑定 GitHub + VPS + Gitee 多端 `pushurl`，并在已登录 `gh` / `gitee` CLI 时自动创建私有远端库及 VPS 裸仓库；敏感库可加 `--no-gitee`（或 `--sensitive`）跳过 Gitee。本机账号与 VPS 别名首次运行引导写入 `~/.gitconfig.local`（不入库）

## Git 提交规范

提交信息遵循约定式提交（见 `dotfiles/.gitmessage`）：
`feat:`、`fix:`、`hotfix:`、`refactor:`、`docs:`、`chore:`
