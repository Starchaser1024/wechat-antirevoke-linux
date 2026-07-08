# Linux 微信 4.1.1 防撤回补丁

这是一个针对官方 Linux 微信 4.1.1 AppImage 的实验性防撤回字节补丁，目标平台是 x86-64 Linux。

本仓库不包含微信二进制、AppImage、解包目录或已补丁的可执行文件，只提供本地补丁脚本和逆向记录。补丁会作用于你本机已经解包出来的微信 ELF。

## 已测试环境

- 系统：Arch Linux
- 软件包：`wechat-appimage 4.1.1-3`
- 启动器：`/usr/bin/wechat`
- AppImage：`/opt/wechat-appimage/wechat-appimage.AppImage`
- 解包目录：`/tmp/wechat-antirevoke-work/squashfs-root`
- 目标 ELF：`/tmp/wechat-antirevoke-work/squashfs-root/opt/wechat/wechat`

原始 ELF 的 SHA256 应为：

```text
e476a594325da076ea83432aa131695f7314b2d663f2035b8fab63261440da9b
```

## 补丁效果

当前补丁会修改 `revokemsg` 类型分发处的条件跳转，让微信跳过专用撤回处理器。

实际效果：

- 被撤回的消息会保留
- 不显示撤回提示
- 初步测试中，普通消息收发保持正常

补丁字节：

```text
VA        0x4a6f4e3
file off  0x4a6e4e3
original  0f 84 dd 00 00 00
patched   e9 de 00 00 00 90
```

等价逻辑：

```text
原逻辑：识别到 revokemsg 后进入撤回处理器
补丁后：识别到 revokemsg 后直接跳过撤回处理器
```

## 准备解包目录

使用补丁前，需要先把 AppImage 解包出来。脚本默认使用这个目录：

```text
/tmp/wechat-antirevoke-work/squashfs-root
```

目标文件必须存在：

```text
/tmp/wechat-antirevoke-work/squashfs-root/opt/wechat/wechat
```

本补丁默认不修改系统里的 AppImage，也不修改 `/usr/bin/wechat`。

## 使用方法

进入仓库目录：

```bash
cd /path/to/wechat-antirevoke-linux
```

查看当前状态：

```bash
./wechat_antirevoke.sh status
```

创建原版备份：

```bash
./wechat_antirevoke.sh backup
```

应用补丁：

```bash
./wechat_antirevoke.sh patch
```

验证补丁状态：

```bash
./wechat_antirevoke.sh verify
```

启动解包目录中的微信：

```bash
./wechat_antirevoke.sh run
```

一条命令完成“打补丁、验证、启动”：

```bash
./wechat_antirevoke.sh start
```

恢复完整原版 ELF：

```bash
./wechat_antirevoke.sh restore
```

`restore` 会把完整备份文件复制回去。底层 Python 脚本还保留了 `revert` 动作，可只回滚这一个补丁点。

## 默认路径

默认目标：

```text
/tmp/wechat-antirevoke-work/squashfs-root/opt/wechat/wechat
```

默认备份：

```text
/tmp/wechat-antirevoke-work/squashfs-root/opt/wechat/wechat.orig
```

## 不要提交这些文件

请不要把下列内容提交或上传到 GitHub：

- 微信 AppImage
- 解包后的 `squashfs-root`
- 已补丁的 `wechat` ELF
- `.orig` / `.bak` 备份文件
- 日志文件

仓库中的 `.gitignore` 已经排除了这些常见文件。

## 说明

更多逆向过程、已废弃候选补丁和测试结果见：

```text
WECHAT_ANTIREVOKE_NOTES.md
```

当前方案属于“legacy 风格”防撤回：直接跳过撤回处理器，因此不会显示撤回提示。后续如果要实现“保留原消息，同时显示撤回提示”，需要继续定位撤回处理器内部的删除消息逻辑和撤回提示插入逻辑。

## 免责声明

这是实验性本地二进制补丁，可能导致微信异常、版本更新后失效，或违反应用使用条款。请自行承担风险。
