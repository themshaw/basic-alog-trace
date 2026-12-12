# 参与算法有迹

先按 [README](README.md#快速开始) 准备依赖。建议从一个可复现的小例子入手。比如「第 834 题，默认输入，第 9 步，从 0 移到 2 后，哪些点的距离改变了？」带上题号、输入、浏览器、预期和实际结果，方便他人复现。

## 本机开发

前端使用 React、TypeScript 和 Vite，后端使用 Go 1.25。判题和生成教学轨迹需要本机 Docker 与判题镜像。开发时可以保留本机 Docker 后端，前端会将 API 请求代理到 4317。

```sh
npm run dev --prefix web
```

改动 Go 服务时先停止 Docker 版，避免两个进程共用数据库。用另一个终端运行以下命令，使用独立的开发库。

```sh
./scripts/docker.sh stop
mkdir -p .cache
go run ./cmd/server -db .cache/dev.db
```

服务默认只接收本机请求。修改浏览器交互后，请检查桌面和窄屏，至少试一次播放、回退、换输入和提交。涉及笔记、提交历史或备份恢复时只用测试数据。

## 贡献课程

1. 先在 [课程目录](content/problems) 查重。保留已有课程的 ID，学习数据按它关联。请用自己的话描述问题、适用条件、关键不变式、易错点和复杂度。具体字段见[内容和接口约定](specs/contracts.md)。
2. 准备至少 5 个不同输入，前两例公开展示，其余用于完整判题。默认输入要有对应期望结果。期望值请独立计算，并补充一个能让常见错误解法失败的例子。
3. 每条 `trace` 独占一行。移除这些行后 Go 函数仍要能编译且结果一致。动画应展示初始状态、决策过程和最终结果。自定义输入也须使用实际计算的状态。
4. 课程编辑需同步其生成来源。新增批次由 `scripts/thousand/` 管理。已有两个批次带文件哈希保护，请在修改原课时明确说明理由、复验方式及基线变更。若增加总题数，需要同步更新校验数量、题单索引、专题练习、封面和文档。
5. 保留来源说明，勿复制其他平台的题面、付费材料或隐藏用例。贡献前请阅读[授权范围](LICENSING.md)。

## 常用检查

在项目根目录执行。Python 脚本使用 Python 3.9+ 标准库。Docker 集成测试会在本机创建和清理临时判题容器。

```sh
go test -race ./...
go vet ./...
ALGO_DOCKER_TEST=1 go test -race -count=1 ./internal/app -run '^TestDocker'
npm test --prefix web
npm run format:check --prefix web
npm run build --prefix web
python3 scripts/audit-curriculum.py
node scripts/check-autosave.cjs
```

修改单题时可以先在 Docker 中验证该题，例如二分查找。

```sh
go run ./cmd/verify-content -id binary-search
```

全量验证会编译并运行所有课程，需要较长时间。以下命令从源码重新采集每题的默认轨迹，再核对封面、预测问题和画布布局。不需要下载任何个人学习记录。

```sh
go run ./cmd/verify-content -traces .cache/studio-verification/traces -output .cache/verified.json
python3 scripts/build-lesson-covers.py
web/node_modules/.bin/prettier --write web/src/components/lesson-previews.json
node scripts/check-studio.cjs --cached
```

提交时简述变化、相关课号、已验证范围和还未覆盖的场景。不要包含本地数据库、缓存、日志、令牌、个人路径或体积庞大的镜像文件。安全问题见 [SECURITY.md](SECURITY.md)。
