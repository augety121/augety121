# GitHub主页维护

[中文主页](../README.md)和[英文主页](../README.en.md)使用相同的项目顺序、锚点和图片组合。换语言会打开对应的README文件。所有图片都从本仓库加载。

## 修改项目和插图

两个主要项目在首图和简介之后。MCP State Twin展示开发预览，HashMM-RAG-Agent指向历史公开版本。秋招公告聚合、ApplyKit和简历填写助手按实际使用顺序排列。简历填写保留人工核对步骤，不自动提交申请。

修改项目时，同步调整两份README中的链接、图片替代文字与项目说明。主项目标题和简介在[生成脚本](../scripts/build_profile_assets.py)的`FEATURES`中，工具名称与图形分别见`PROJECT_CARDS`和`project_card`。标题轮廓和底图的来源见[设计说明](DESIGN-NOTES.md)。

在仓库根目录运行以下命令即可重建静态与动态资源，并检查布局和数据。

```bash
python scripts/build_profile_assets.py
python scripts/frame_contribution_snake.py
python -m unittest discover -s tests -v
```

- 第一条命令从`assets/profile/art/`读取本地JPEG和字形，生成中英文、桌面和窄屏共80份SVG。
- 第二条命令把现有贪吃蛇和静态贡献数据放进同尺寸的中英文外框，保留原始动画、贡献日期和次数。
- 测试会比较生成结果和仓库文件。提交时同时包含脚本与对应图片。早期的`generate_profile_visuals.py`用于旧版目录。

## 检查实际页面

1. 在GitHub上打开两个语言版本，检查封面、项目图、三个工具的文字与链接。五个项目都应直接可见。
2. 检查窄屏和桌面布局。宽度不超过600px时，项目描述分行，流程图改为纵向，统计区改为两列。
3. 开启减少动态效果后检查`picture`的资源选择。窄屏静态条件优先，其次是桌面静态、窄屏动态和桌面默认图。贡献日历的静态版应保留真实数据。
4. 展开开发笔记中的两个条目，核对示例、技术栈和返回顶部入口。

## 数据与更新

[Update Profile Statistics](../.github/workflows/update-profile-stats.yml)计划于北京时间每天08:15运行，排队和图片缓存可能延后显示。也支持手动运行。修改相关脚本会在推送分支上触发一次更新。

工作流用GitHub自动提供的令牌读取公开数据。只读任务先生成中英文统计、贡献日历和[Platane/snk](https://github.com/Platane/snk)动画。验证成功后，发布任务只提交指定的14份数据图片。API或生成步骤失败时保留上次成功的结果。无需为主页生成个人访问令牌。

| 统计项 | 口径 |
| --- | --- |
| 公开原创仓库 | 个人拥有的公开非fork仓库 |
| 获得星标 | 上述仓库的星标总和，按页读取 |
| 近一年贡献 | GitHub贡献日历返回的总数 |
| 关注者 | GitHub公开的关注者总数 |

卡片使用采集时间。首次更新前显示破折号。仅在初始化空仓库时使用`--placeholder`，已有数据的仓库无需执行此操作。
