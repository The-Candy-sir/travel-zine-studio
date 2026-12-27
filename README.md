# Travel Zine Studio

**用自己的旅行照片，做一本可以翻阅的中文旅行志。**
[English guide](README.en.md) · [排版参数](skills/travel-zine/references/production.md) · [示例书稿](examples/book.json) · [发布说明](docs/publish.md)

![插画样刊《沿海慢车》中的国家开篇与五图拼贴](docs/spread.jpg)

从照片、可选的行程表和一句旅行背景开始。让 Codex 按时间梳理故事，把相似照片、日期冲突和封面候选交给你确认，再导出 A5 画册。适合家庭旅行、朋友出游、情侣日常、校园交流、独自旅行和跨国行程。

**先看效果。** 上图和演示项目使用虚构行程与 17 张原创插画，方便你在使用私人照片前检查排版。实际制作时只选用你指定的照片。

## 给第一次使用的人

1. 在 GitHub 页面点 **Code → Download ZIP**，下载并解压。保留整个文件夹，单独复制 SKILL.md 会缺少脚本和配色。
2. 用 Codex 打开解压后的项目，发送下面这段话。需要允许 Codex 在本地运行 Python。首次安装依赖需要联网。
3. 样书通过后，在另一个私人文件夹准备照片。不要把照片放到准备公开的项目里。

> 请阅读 skills/travel-zine/SKILL.md，在项目的独立 Python 虚拟环境安装 skills/travel-zine/scripts/requirements.txt 中的依赖，运行 examples/demo.py，把样书和联系表给我看。请勿访问我的其他照片。

### 长期安装

把解压目录中的整个 `skills/travel-zine` 文件夹复制到下面任意一个位置。已有同名目录时先备份自己的改动。

| 范围 | 安装后应看到的文件 |
|---|---|
| 当前项目 | `.agents/skills/travel-zine/SKILL.md` |
| macOS、Linux 用户 | `~/.agents/skills/travel-zine/SKILL.md` |
| Windows 用户 | `%USERPROFILE%\.agents\skills\travel-zine\SKILL.md` |

在能读取照片目录的新 Codex 会话试试这句话，路径改成自己的文件夹。

> 使用 $travel-zine 整理「照片」文件夹。这是我们一家的旅行，吃饭、赶车、在房间里聊天的照片都想留下。只处理静态图片，先给我看联系表、时间线、建议保留的照片和不确定的地点，等我确认再排版。

## 手动运行和开发

使用 Python 3.11 或更高版本。建议使用独立环境。下面的命令在项目根目录运行。Windows 建立环境后也可以直接用 `.venv/Scripts/python.exe` 代替 python。

```bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell 使用 ./.venv/Scripts/Activate.ps1
python -m pip install -r skills/travel-zine/scripts/requirements.txt
python examples/demo.py
python -m unittest discover -s tests
```

中文演示需要允许嵌入的静态中文字体。推荐 Noto Serif CJK SC。Linux 自动查找，其他系统可用环境变量 `ZINE_FONT` 指定 TTF、OTF 或 TTC 文件，`ZINE_FACE` 指定字体集合中的序号，默认 0。若遇到缺字提示，换用覆盖所需文字的字体。HEIC/HEIF 需在相同环境另装可选的 `pillow-heif`。不依赖浏览器或自建服务。

演示输出在 `demo-output/final/`。重复测试时使用新目录，例如 `python examples/demo.py demo-output-2`。

### 自己排一本书

```bash
python skills/travel-zine/scripts/zine.py scan "../photos" "../my-trip"
# 查看 sheets/ 和 inventory.json，编辑 ../my-trip/book.json
python skills/travel-zine/scripts/zine.py build "../photos" "../my-trip" --proof --edition first
python skills/travel-zine/scripts/zine.py build "../photos" "../my-trip" --edition final
```

- **盘点** 递归读取支持的静态图片，按 24 张一组生成联系表。可加 `--start YYYY-MM-DD --end YYYY-MM-DD` 指定含首尾的日期范围。文件名日期会单独标识。照片 ID 依据路径排序，画册顺序由书稿决定。
- **编辑** 脚本判断文件级重复并提示附近的相似照片。Codex 或人工负责看图、核对行程、写旁白和选择版式。脚本本身不会自动推断人物、地点或生成旅行故事。可直接参照 [book.json](examples/book.json) 手工编辑。
- **排版** 封面、序言、目录、国家开篇、单图、拼贴、尾页共七类。采用米白、暖灰、咖啡和深蓝四套配色。按原图比例排列，支持每行 1–3 张、每页最多 6 张，过小的图片和文字溢出会提示或中止。
- **交付** 屏幕版 screen.pdf、A5 单页 print.pdf、双页 spreads.pdf、预览图、可编辑书稿、配色、HTML 和图片副本，另附清单、页码、收录统计和待确认记录。打印版为 RGB，不含出血、裁切线或印厂拼版。HTML 的字体显示可能与 PDF 有差异，校样请以 PDF 为准。

## 照片与隐私

脚本不主动连接网络，不移动或修改原图。编辑助手查看图片时的数据处理方式取决于所用产品和设置。工作目录中的联系表、相对路径、日期以及照片内容可能暴露个人信息，请保存在私密位置。成品图片副本不沿用原图 EXIF。画面中的门牌、票号和人脸不会自动遮挡。

视频扩展名、动态图片和多帧文件不纳入排版。提前移出另存为普通照片的视频截图，程序无法判断每张静态图片的来源。不要公开原始行程、私密照片或未脱敏的错误日志。提交问题时可用演示文件复现。

## 范围和限制

首版在 Linux、Python 3.12 上完成演示与回归测试。没有对所有手机格式、操作系统和大型图库做压力测试。盘点逐张处理，导出大型 PDF 时仍需要足够的内存和磁盘空间。多语言书稿需选择合适字体，复杂文字排版请人工复核。

## 许可

项目代码、模板与演示插画采用 [MIT 许可](LICENSE)。用户自己的照片和旅行记录不随本项目授权。
