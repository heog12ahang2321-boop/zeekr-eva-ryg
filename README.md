# zeekr-eva-ryg

极氪 EVA 表情包替换 · **皮卡丘 131 项完整版**

![黑底开机动画，精灵球打开后衔接皮卡丘迎宾](assets/opening.gif)

**[下载 131 项完整版 ZIP](https://github.com/heog12ahang2321-boop/zeekr-eva-ryg/archive/d88a5a650d3afdf6ffd5c89b6f2f898cf584cba7.zip)** · [安装与还原](#安装与还原) · [表情总览](eva-pika-131-max21/contact.jpg) · [完整清单](表情清单.csv)

适用于 **EVA 资源版本 0.0.14**。包内有 129 个表情和 2 张温度告警图。请先确认设备已有高温、低温两张原图及对应登记。

## 开机与迎宾

黑底上，精灵球从 30 周年标志里滚到画面中央。暖红色的球盖打开，皮卡丘眨眨眼，跟你打招呼。

动图前 4.24 秒是 026 开机动画的 106 帧，随后接上 012 主驾迎宾的前 1.36 秒。设备实际播放顺序由车机决定。

## 包里有什么

| 资源 | 数量 | 说明 |
| --- | ---: | --- |
| 主编号 | 116 | 001 为单帧绑定提示，其余为动态表情 |
| 兼容文件 | 13 | 117 至 129，均为动态表情 |
| 温度告警图 | 2 | 高温和低温各一张，独立于表情编号 |

128 个动态表情和 1 张单帧绑定提示共 10,109 帧。58 个 JSON 文件每个**最多 21 层**，包含黑底。其余 71 个为 DAT 文件。已完成离线校验，实机切换效果待验证。

![皮卡丘高温与低温告警图](eva-pika-131-max21/temperature.png)

## 安装与还原

**仅适用于 EVA 资源版本 0.0.14，设备须已有 `AlmOverTemp.jpg`、`AlmUnderTemp.jpg` 及两项有效登记。** 缺少原图或登记时请停止安装。

1. 先完整备份资源盘。装过其他表情包时，请先用原安装目录和配套备份还原。
2. 准备 Windows 和 Python 3.9 或以上版本。点击本页的「下载 131 项完整版 ZIP」，完整解压到电脑上的新目录，打开含 `install.py` 的文件夹。
3. 车辆停稳并保持供电稳定。确认资源盘的实际盘符，在该文件夹打开 PowerShell，将下方的 `H:` 换成实际盘符后运行安装命令。

```powershell
python .\install.py install H:\
```

看到 `Verified 131 resources` 后再安全弹出并重连。请保留整个解压目录及自动生成的 `backup`。需要还原时，在同一个目录连接同一台设备，核对盘符后执行以下命令。

```powershell
python .\install.py restore H:\
```

## 文件校验

[设备包快照](https://github.com/heog12ahang2321-boop/zeekr-eva-ryg/tree/d88a5a650d3afdf6ffd5c89b6f2f898cf584cba7)包含 139 个原始文件。GitHub 会自动生成压缩包和外层目录，解压后可用 [pack.json](eva-pika-131-max21/pack.json) 核对 131 项资源的 SHA-256。更多信息见[离线检查记录](eva-pika-131-max21/validation.json)和[包内说明](eva-pika-131-max21/README.md)。
