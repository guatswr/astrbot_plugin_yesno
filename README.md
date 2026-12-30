# YES/NO 举牌表情 · AstrBot

用 `/举牌 5` 生成「左右脑互搏」，或用 `/举牌 y(no)` 让举绿牌的表情举起另一个举红叉的表情。支持 16 个原版模板、自定义脚本和透明 GIF、PNG、APNG。

移植自 [0x03A6/yesno](https://github.com/0x03A6/yesno/tree/a8cfef14be88c9cb6159dda2c4ad2224b1766a81)。聊天命令和 WebUI 编辑器共用[绿勾动画](pages/yesno/yes.json)和[红叉动画](pages/yesno/no.json)。插件在 Python 进程内从矢量数据生成每一帧，无需安装浏览器、启动外部服务或调用大模型。

## 安装

1. 在 AstrBot 的插件管理中通过仓库地址安装 `https://github.com/guatswr/astrbot_plugin_yesno`。本地验证环境为 AstrBot 4.27.2 和 Python 3.12。
2. 插件依赖 NumPy、Pillow 和 skia-python。若需手动安装，请在 AstrBot 的 Python 环境中进入插件目录并运行下方命令。
3. 重载插件，发送 `/举牌 对`。支持插件页面的 AstrBot 版本还可以在 WebUI 打开 `yesno`，使用原版编辑器调试并导出动画。

```bash
python -m pip install -r requirements.txt
```

从 v1.0 升级后，旧版浏览器路径配置不再使用。WebUI 保留原版编辑器，预览和下载在访问者的设备上完成。聊天命令独立运行。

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
| `/举牌 对的对的对的不对不对不对` | 外三层举绿勾，内三层举红叉，等同于 `yyynnn` |
| `/举牌 套娃 不对不对` | 强制按两层解析，等同于 `nn` |
| `/举牌 png 5` | 导出第 0 秒的静态 PNG |
| `/举牌 apng 5` | 导出全彩透明动图，部分客户端会显示静态图片 |
| `/举牌 脚本` | 查看脚本示例 |

### 中文套娃

从外向内读，每个“对”或“对的”算一层绿牌，每个“不对”“不对的”“错”或“错的”算一层红牌。可以连写，也可以用空格、逗号或顿号隔开，最多 16 层。关闭自定义脚本后仍可使用。

“对的对的”和“不对不对”单独出现时保留原模板 8、9 的含义。要生成两层，请加“套娃”或直接写 yy、nn。

### 自定义脚本

可以直接粘贴原版编辑器中的脚本。每行写一条语句，或用英文分号分隔。最后一条表达式要返回表情。

```text
/举牌 f(x) = y(delay(n(x), 0.18))
repeat(f, 4)(yes)
```

```text
/yesno overlay(yface, yhand(ysign), mirror(nhand(nsign)))
```

完整语法和中英文模板可在插件页面查看。聊天脚本由专用的 [Python 解释器](yesno/language.py) 解析，上限为 8000 个字符。聊天简写最多 16 层。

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

这些设置控制聊天导出。WebUI 有单独的导出选项。插件最多同时渲染两个不同请求，相同请求共享结果。后台线程在渲染过程中检查 90 秒时限。成品内存缓存上限为 64 项和 16 MiB。高帧率 APNG 可能超过平台发送上限，聊天推荐使用 GIF。

## 验证与上游同步

在插件根目录运行以下命令。第二条会重新渲染 19 个脚本，与仓库内的原版首帧比较。省略 `--max-visible-mae` 会要求像素完全相同。原生渲染和网页渲染在渐变、边缘取样和缓存缩放上存在细微差异，详见[对比结果](tests/README.md)和[逐帧记录](tests/frames.csv)。

```bash
python -m unittest discover -s tests
python tools/compare.py tests/reference --formats png --max-visible-mae 0.05
```

维护者可用 `python tools/extract.py work/upstream/YES-NO.html` 重新拆分已检查的上游文件。该操作会覆盖 `pages/yesno/` 中的页面、引擎、两份动画数据以及 `yesno/templates.json`。

## 致谢

原版脚本语言、模板、编辑器、渲染与导出代码来自 [0x03A6/yesno](https://github.com/0x03A6/yesno)，保留上游 [MIT 许可](LICENSE)。上游源码将两份内嵌素材标注为 QQ 系统表情 478、479。仓库未附单独的第三方素材授权说明。
