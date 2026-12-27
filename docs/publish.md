# 维护者发布指南

安装本工具只需阅读主页。以下步骤供准备公开发布新版本的维护者使用。

1. 以干净目录为起点，核对 README、测试、skills、examples、docs、许可和隐藏文件。不要把任何私人旅行资料、工作目录、缓存或凭据放进版本库。
2. 在项目根目录按 README 安装依赖，运行测试和演示。打开屏幕、单页和跨页 PDF，查看目录、字体和页边距。
3. 用自己的 GitHub 账号创建空的 public 仓库 travel-zine-studio。已经有仓库时先核对归属和现有文件，不覆盖已有项目。
4. 通过 GitHub 上传解压后的文件和目录，确保首页能看到 README.md 和 skills 文件夹。也可以在本地经过授权的 GitHub CLI 中运行下列命令创建新项目。发布前先审阅暂存区。不要把 ZIP 当作唯一源码文件上传。

```bash
git init -b main
git add LICENSE README.md README.en.md .gitignore skills examples docs tests
git diff --cached --stat
git commit -m "Publish Travel Zine Studio"
gh repo create travel-zine-studio --public --source=. --remote=origin --push
```

5. 在 GitHub Releases 创建版本，建议首个测试版使用 v0.1.0。GitHub 会提供版本源码压缩包。可选用 `python docs/package.py` 生成仅包含可安装 Skill 的压缩包，作为 Release 附件。它不包含示例照片和测试。
6. 从新发布的页面下载一次，检查解压后有 travel-zine/SKILL.md、脚本、排版说明和主题。首次运行仍需 Python 和依赖。

提交问题时请使用演示素材，不要附带他人的私人照片。
