# GitHub主页维护

[中文主页](../README.md)和[英文主页](../README.en.md)使用相同的项目顺序和图片组合。右上角的链接切换语言。浅色模式显示晴空笔触，深色模式显示影像墙。主项目和四个小入口分别直达对应仓库。文档、下载、开发示例和技术栈放在两个折叠区内。

## 修改项目和插图

同步调整两份README中的图片、替代文字、项目链接和文档说明。MCP State Twin是开发预览，HashMM-RAG-Agent展示历史版本。简历填写助手保留人工核对步骤，不自动提交申请。

- [build_profile_assets.py](../scripts/build_profile_assets.py)中的`PROJECTS`和`SHORT`分别维护常规与窄屏文案。
- [project_marks.py](../scripts/project_marks.py)绘制入口中的倾斜缩略图和箭头。每行两个项目各占一半宽度，同一行两个链接之间不要插入空格或换行。
- [设计说明](DESIGN-NOTES.md)记录底图、字号、颜色和字体来源。
- [reading.py](../scripts/reading.py)生成两个折叠标题、五本项目手册、操作按钮和Issue对比图。目录中的项目名和辅助链接保留为可复制的文字。修改入口时请同步检查两份README中的实际地址和替代文字。

日常构建只使用Python标准库。在仓库根目录运行以下命令。

```bash
python scripts/build_profile_assets.py
python scripts/frame_contribution_snake.py
python -m unittest discover -s tests -v
```

第一条命令生成92份设计资源，其中包括8份按语言、屏幕尺寸和动效偏好区分的首屏图。第二条命令将最新统计和贡献日历放入同一文件，保留原始动画、日期和次数。更新统计后也要执行第二条命令。测试会比较生成结果和仓库文件。提交时一并包含脚本及对应图片。

当新增的文字超出现有字形集时，使用安装了`fonttools`的开发环境和Manrope、Noto Sans SC的可变字重TTF文件及DM Serif Text常规体，先重建字形，再执行上述命令。常规统计刷新无需字体文件。

```bash
python scripts/outline_profile_type.py /path/to/Manrope-VF.ttf /path/to/NotoSansSC-VF.ttf /path/to/DMSerifText-Regular.ttf
```

## 检查实际页面

1. 在GitHub上打开两个语言版本，核对两套背景、署名、五个项目的链接和全部仓库入口。
2. 宽度不超过600px时，使用短版描述与窄屏字号。确保图形、标题、说明和箭头互不覆盖。
3. 选中减少动态效果后，手机静态条件优先，其次是桌面静态、手机动态和桌面默认图。静态贡献图保留真实日期和值。
4. 展开两个折叠区，核对下载入口、项目说明、示例和技术栈。

## 数据与更新

[Update Profile Statistics](../.github/workflows/update-profile-stats.yml)计划于北京时间每天08:15运行，排队和图片缓存可能延后显示。也支持手动运行。修改相关脚本会在推送分支上触发一次更新。

工作流用GitHub自动提供的令牌读取公开数据。只读任务先生成中英文统计、贡献日历和[Platane/snk](https://github.com/Platane/snk)动画。验证成功后，发布任务只提交指定的14份数据图片。API或生成步骤失败时保留上次成功的结果。无需为主页生成个人访问令牌。

| 统计项 | 口径 |
| --- | --- |
| 公开原创仓库 | 个人拥有的公开非fork仓库 |
| 获得星标 | 上述仓库的星标总和，按页读取 |
| 近一年贡献 | GitHub贡献日历返回的总数 |

关注者数量由GitHub个人资料栏显示。统计图使用采集时间，首次更新前显示破折号。仅在初始化空仓库时使用`--placeholder`，已有数据的仓库无需执行此操作。
