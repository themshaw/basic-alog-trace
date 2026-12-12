<h1 align="center"><img src="web/public/favicon.svg" width="28" height="28" alt=""> 算法有迹 AlgoTrace</h1>

<p align="center"><strong>把算法停在最难懂的那一步。</strong></p>
<p align="center">1,000 道中文图解 · 17 个专题 · Go 本地判题</p>
<p align="center"><a href="#快速开始">快速开始</a> · <a href="#预测下一步">预测挑战</a> · <a href="#动手实现">动手实现</a> · <a href="#第一堂课">学习路线</a></p>

**两堵墙靠得更近，为什么反而能装更多水？** 盯住第 11 题左边的橙色短板，看它右移一格后水位怎么变。

![第 11 题「盛最多水的容器」实录。两根橙色柱子从两端往中间移动，蓝色水位和面积公式同步变化，最终最大容量为 49。](docs/images/max-water.gif)

宽度从 8 缩到 7，水深却从 1 升到 7，容量就从 **1 × 8 = 8** 变成了 **7 × 7 = 49**。如果先移右边的高墙，水深仍受左边的短板限制，最多只有 1。宽度又变小了，容量只会更小。

在网站里，你可以拖动时间轴、逐步回退，或者点「改变输入」，让 Go 教学解法按新数据重新推演。

## 预测下一步

第 206 题「反转链表」里，紫色节点 `3` 正指向 `5`。**把箭头转向 `1` 之后，怎么才能找到 `5`？** 注意橙色的 `next` 在哪一步出现。

![反转链表实录。先保存后继，预测 n1.Next 的新指向，查看判断理由，再看箭头改向和 current 前进。](docs/images/reverse-linked-list.gif)

节点留在原位，改变的是它们之间的箭头。先用 `next` 记住后继，改完 `current.Next`，就能沿着保存的地址继续走。想看对应的代码，切到「Go 代码」就能跟着当前步骤读。

## 动手实现

切到「动手实现」，试着把暂存、改向、推进这三个动作写出来。可以先运行样例或自定义输入，再提交给本机 Docker 判题。下面这次提交通过了逐节点反转、空链表、单节点和重复值四组测试。

![第 206 题实战页。左侧是题意和输入输出，右侧为 Go 编辑器及提交结果，4 个用例全部通过。](docs/images/go-submit.jpg)

动画来自带教学标记的 Go 参考解法。你写的代码在本地编译、运行和判题。全站共 4,891 个测试用例，判题结果只代表通过了本项目为该题准备的用例。

## 快速开始

适用于个人本机。请准备好 **Go 1.25、Node.js 22.12+ 或 24 LTS（含 npm）、Docker 和 Docker Compose v2 或更高版本**。在 macOS 上可使用 OrbStack 或 Docker Desktop。首次安装需联网下载依赖，先启动 Docker。

> [!IMPORTANT]
> 网站服务需要访问本机 Docker socket 才能创建判题容器。服务具有 Docker 管理权限，默认仅绑定 `127.0.0.1`。请勿对公网或局域网开放。运行前请阅读[安全说明](SECURITY.md)。

```sh
git clone https://github.com/themshaw/basic-alog-trace.git
cd basic-alog-trace
go mod download
npm ci --prefix web
docker pull golang:1.25-alpine
docker pull docker:29.10.1-cli
./scripts/prepare-judge.sh
./scripts/docker.sh build
./scripts/docker.sh start
```

启动完成后，打开 [http://127.0.0.1:4317/](http://127.0.0.1:4317/)。本地链接只在运行服务的电脑上生效。

- **日常使用**　运行 `./scripts/docker.sh start` 或 `./scripts/docker.sh stop`。macOS 也可以双击 `启动.command` 和 `停止.command`。
- **排查启动问题**　运行 `./scripts/docker.sh status` 和 `./scripts/docker.sh logs`。端口被占用时可用 `ALGO_PORT=4318 ./scripts/docker.sh start`。同一 Compose 项目切换端口会重新创建服务。
- **Linux**　若使用标准 rootful Docker 且 socket 属于非零组，在启动前执行 `export ALGO_DOCKER_GID=$(stat -c %g /var/run/docker.sock)`。不要放宽 socket 的文件权限。
- **更新**　先在「设置与数据」导出备份。更新代码后重新安装变动的依赖，执行 `./scripts/docker.sh build` 和 `./scripts/docker.sh start`。构建脚本先编译前端和 Go 二进制，再组装镜像，需要预先准备依赖和基础镜像。

## 第一堂课

算法有迹是一个在自己电脑上运行的学习网站。无需注册，首次安装后可以离线使用。刚入门可以从首页的 **10 节基础课** 开始，也可以直接按题号找一道卡住你的题。

<p align="center">
  <a href="docs/images/homepage.jpg"><img src="docs/images/homepage.jpg" width="46%" alt="首页的狐狸插画、学习路线和二分查找、反转链表、二叉树精选图解"></a>
  <a href="docs/images/library.jpg"><img src="docs/images/library.jpg" width="51%" alt="图解题库按题单、专题、难度与学习状态筛选，配有可视化题卡"></a>
</p>

下方链接在启动本机服务后可用。

| 想练什么 | 从这里进入 | 试着回答 |
| --- | --- | --- |
| 补基础 | [从零开始](http://127.0.0.1:4317/#/basics) | 输入变大一倍，工作量会怎样变？ |
| 按顺序打基础 | [零基础起步 30 题](http://127.0.0.1:4317/#/library?collection=starter) | 二分查找凭什么一次排除一半？ |
| 准备面试 | [面试核心 120 题](http://127.0.0.1:4317/#/library?collection=interview) | 题目换一个条件，原来的做法还成立吗？ |
| 针对性训练 | [全部图解](http://127.0.0.1:4317/#/library) | 搜索 `#834`，换根时哪些节点会离你更近？ |

题库支持中文名、英文名、题号和专题筛选。面试题单按常见解题模式编排，不代表某家公司的实时考频。难度分布为入门 364 题、进阶 566 题、挑战 70 题。

## 复习与数据

已阅读、已通过和掌握程度分开记录。笔记、代码草稿、复习计划和提交都保存在本机。可在「设置与数据」导出 JSON 备份，恢复时会覆盖目标库。

站内题目采用独立编写的讲解、Go 接口和测试。部分参数或返回类型为本地练习做了调整。项目与 LeetCode / 力扣无隶属关系。

## 工程结构

| 目录 | 用途 |
| --- | --- |
| [web/src](web/src) | React、TypeScript、Phaser、SVG 与 Monaco 编辑器 |
| [cmd](cmd) · [internal/app](internal/app) | Go API、SQLite、教学追踪与 Docker 判题 |
| [content/problems](content/problems) | 每题一个 JSON，含教学文字、代码、输入和测试 |
| [scripts](scripts) · [specs/contracts.md](specs/contracts.md) | 构建、验证、课程格式与接口约定 |
| `data/` | 运行后在本机创建的个人学习数据，默认不提交 |

欢迎提交错题反馈、边界用例或更清晰的可视化。请先阅读[贡献指南](CONTRIBUTING.md)。

## 开源许可

原创软件和 Go 题解采用 [AGPL-3.0-only](LICENSE)，原创教程、文档和插画采用 [CC BY 4.0](LICENSES/CC-BY-4.0.txt)。[授权范围](LICENSING.md) 说明混合文件如何区分，依赖及第三方材料另见[第三方声明](THIRD_PARTY_NOTICES.md)。
