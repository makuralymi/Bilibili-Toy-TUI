# Bilibili-Toy-TUI

`btoy` 是 B 站 Toy 创作者的中文终端工作台。可以用键盘查作品和访问统计、预览并提交更新、管理视频绑定，也可以按方法名查阅页面 SDK。主菜单读取本机 `toy --help-json`，可用命令和参数随 Toy CLI 版本变化。

## 安装

以下步骤适用于 Linux 和 macOS 的 Bash 或 Zsh 终端。需要 Git、Python 3.8 或更高版本，以及 Python 标准库中的 `curses`。可运行 `python3 -c 'import curses'` 检查终端界面依赖。

**1. 安装 Toy CLI。** 已能运行 `toy --help-json` 的用户可以跳过安装脚本。

```bash
export PATH="$HOME/.local/bin:$PATH"
curl -fsSL https://boss.hdslb.com/toy-cli/toy/install.sh | bash
toy version
```

**2. 安装工作台。** 克隆仓库并把启动脚本链接到用户命令目录。请保留克隆目录，启动脚本会从同一目录加载 `console_ui.py`。

```bash
git clone https://github.com/makuralymi/Bilibili-Toy-TUI.git
cd Bilibili-Toy-TUI
mkdir -p "$HOME/.local/bin"
ln -s "$PWD/btoy" "$HOME/.local/bin/btoy"
export PATH="$HOME/.local/bin:$PATH"
btoy --help
```

如果新终端找不到 `btoy`，把上面的 `export PATH` 那一行加入 `~/.bashrc` 或 `~/.zshrc`。也可以在克隆目录中直接运行 `./btoy`。以后更新工作台时，在该目录运行 `git pull --ff-only` 即可。

**3. 按需准备 Toy 技能文件。** SDK 手册和发布预检使用本机的 Toy 技能包，这两份资源需要单独提供。把技能包中的 `toy` 目录放在 `~/.agents/skills/` 或 `~/.codex/skills/` 下，保留以下结构。只查询作品或统计时可以跳过这一步。

```text
toy/
├── references/toy-js-sdk.md    # btoy --sdk 读取的接口文档
└── scripts/toy_doctor.py       # create / update 上传作品文件前的预检
```

## 启动

在交互终端运行以下任一命令。首次查询账号数据或发布作品前，先运行 `toy login`，按提示在浏览器完成授权。

```bash
btoy                 # 播放小电视粒子动画后打开工作台，动画可按任意键跳过
btoy --no-animation  # 直接进入主菜单
btoy --sdk           # 直接打开本地 SDK 手册，无需登录
```

## 菜单操作

| 按键 | 作用 |
| --- | --- |
| 输入关键词 / 退格 | 筛选当前分区的命令或接口 / 删除搜索字符 |
| Tab、Shift+Tab 或左右方向键 | 在主菜单切换分区 |
| ↑、↓ / Page Up、Page Down | 移动选项 / 翻页 |
| Enter | 打开选中项；在结果页按提示返回 |
| Esc | 离开当前选择菜单；在主菜单退出 |

**查作品与统计。** 在「全部」输入 `mylist`，按 Enter，在参数菜单选「继续执行」。从结果复制 Toy ID，返回主菜单，退格清除原关键词，搜索 `stats`，按提示输入 ID。需要调整统计区间时，在参数菜单选择日期或天数后再执行。

**发布或更新作品。** 首发选 `create`，更新选 `update` 并输入现有 Toy ID。填写静态目录、HTML 或 ZIP 的路径，按需设置标题、封面等参数，选择「继续执行」。带包操作会先显示预检结果；检查后输入 `y` 上传生成预览，在浏览器打开预览链接。回到终端核对提交摘要，再输入 `y` 才会提交审核。只更新元信息时将作品路径留空，核对摘要后直接确认提交。

**查 SDK。** 运行 `btoy --sdk`，输入方法名（例如 `getUserProfile`），按 Enter 查看接口说明、返回值和示例。阅读后按 Enter 返回目录。
