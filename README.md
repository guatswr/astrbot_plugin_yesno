# YES/NO 举牌表情 · AstrBot

用 `/举牌 5` 生成「左右脑互搏」，或用 `/举牌 y(no)` 让举绿牌的表情举起另一个举红叉的表情。支持 16 个原版模板、自定义脚本和透明 GIF、PNG、APNG。

移植自 [0x03A6/yesno](https://github.com/0x03A6/yesno/tree/a8cfef14be88c9cb6159dda2c4ad2224b1766a81)。聊天命令和 WebUI 编辑器共用从上游拆出的[绿勾动画](pages/yesno/yes.json)、[红叉动画](pages/yesno/no.json)及[渲染引擎](pages/yesno/engine.js)。运行时无需访问上游网站或调用大模型。

## 安装

1. 在 AstrBot 的插件管理中通过仓库地址安装 `https://github.com/guatswr/astrbot_plugin_yesno`。本地验证环境为 AstrBot 4.27.2 和 Python 3.12。
2. 聊天生成图片需要 Chromium。插件会尝试 Playwright 的 Chromium、系统浏览器及 Chrome、Edge，也可在插件配置里填写 `browser_path`。如果服务器没有浏览器，在运行 AstrBot 的同一环境和账号下执行下面的安装命令。Docker 部署请在容器镜像内安装。
3. 重载插件，发送 `/举牌 对`。支持插件页面的 AstrBot 版本还可以在 WebUI 打开 `yesno`，使用原版编辑器调试并导出动画。

```bash
python -m pip install -r requirements.txt
python -m playwright install chromium
```

Linux 缺少浏览器系统库时，可将第二条改为 `python -m playwright install --with-deps chromium`。WebUI 的预览和下载由访问者的浏览器完成。

## 命令

`/yesno` 与 `/举牌` 等价。前缀按机器人的唤醒配置调整，命令与参数之间留一个空格。

| 发送 | 效果 |
| --- | --- |
| `/举牌` | 查看帮助 |
| `/举牌 对`、`/举牌 不对` | 两个基础动图，也可写 yes、no |
| `/举牌 模板`、`/举牌 随机` | 列出模板或随机生成一张 |
| `/举牌 5`、`/举牌 左右脑互搏` | 按编号或名字选择模板 |
| `/举牌 源码 5` | 查看可修改的脚本 |
| `/举牌 yny`、`/举牌 对错对` | 从外向内简写，等同于 `y(n(yes))` |
| `/举牌 png 5` | 导出第 0 秒的静态 PNG |
| `/举牌 apng 5` | 导出全彩透明动图，部分客户端会显示静态图片 |
| `/举牌 脚本` | 查看脚本示例 |

### 自定义脚本

可以直接粘贴原版编辑器中的脚本。每行写一条语句，或用英文分号分隔。最后一条表达式要返回表情。

```text
/举牌 f(x) = y(delay(n(x), 0.18))
repeat(f, 4)(yes)
```

```text
/yesno overlay(yface, yhand(ysign), mirror(nhand(nsign)))
```

完整语法和中英文模板可在插件页面查看。聊天中的脚本作为数据传入原版解释器，上限为 8000 个字符。聊天简写最多 16 层。

## 配置与运行

| 配置 | 默认值 | 可选值 |
| --- | --- | --- |
| `size` | 384 px | 256、384、512 |
| `period` | 2 秒 | 1、2、3、4、6 |
| `fps` | GIF 20 fps | 10、20、25、50 |
| `rate` | APNG 60 fps | 60、120 |
| `quality` | 2 | 2 高清缓存，0 逐层矢量重绘 |
| `allow_script` | 开 | 关闭后聊天仍可使用模板、随机、简写 |
| `cooldown` | 3 秒 | 0 至 300，0 关闭用户冷却 |
| `browser_path` | 空 | 浏览器可执行文件的绝对路径 |

这些设置控制聊天导出。WebUI 有单独的导出选项。为避免过多并发，插件最多同时渲染两个不同请求，相同请求共享结果。每次渲染使用独立的离线浏览器上下文，限时 90 秒。缓存上限为 64 项和 16 MiB。高帧率 APNG 可能超过平台发送上限，聊天推荐使用 GIF。

## 验证与上游同步

在插件根目录执行以下命令。对比工具会在同一浏览器里分别调用原网页和插件，逐字节比较 16 个模板的默认 GIF，以及初始脚本的 PNG 和 APNG。比较的是发送给平台前的文件，聊天平台可能再次转码。

```bash
python -m unittest discover -s tests
git clone https://github.com/0x03A6/yesno.git work/upstream
git -C work/upstream checkout a8cfef14be88c9cb6159dda2c4ad2224b1766a81
python tools/compare.py work/upstream/YES-NO.html
```

维护者可用 `python tools/extract.py work/upstream/YES-NO.html` 重新拆分已检查的上游文件。该操作会覆盖 `pages/yesno/` 中的页面、引擎、两份动画数据以及 `yesno/templates.json`。

## 致谢

原版脚本语言、模板、编辑器、渲染与导出代码来自 [0x03A6/yesno](https://github.com/0x03A6/yesno)，保留上游 [MIT 许可](LICENSE)。上游源码将两份内嵌素材标注为 QQ 系统表情 478、479。仓库未附单独的第三方素材授权说明。
