中文 | [English](README_EN.md)

# Bitpirate-AgentMD

独立开发者在真实项目中长期打磨的**跨宿主 AI 协作底座**：一份精炼的全局规范正本、11 个可独立拆走的高密度技能（Skills）、9 份独立开发参考手册，以及 3 个零依赖 Python 机械门禁脚本。

适合使用 Codex、Antigravity、OpenCode、Trae 等 AI 编程宿主的独立开发者与创作者——可以只挑单个技能或脚本直接抄作业，也可以整套挂载为全局工作台。

## 运转机制与自检实效

```text
~/.agents/ (唯一正本)
├── AGENTS.md        → 通过硬链接分发至多宿主，常驻约 80 行 + 按需路由指针
├── skills/  (11)    → 审美设计、跨模型审查、深度调研、反共识审计、项目生命周期...
├── docs/    (9)     → 个人产品与审美母本、开源发布/签名/CI 防呆、安全与文档规范
└── scripts/ (3)     → verify_links.py / check_public_repo.py / check_dev_disk.py
```

修改任何正本规则或技能后，运行一行自检脚本即可核验跨宿主硬链接身份、YAML 格式与全部文档指针：

```text
$ python ~/.agents/scripts/verify_links.py
[OK]   AGENTS.md: 5 link(s) verified, 0 skipped
[OK]   skills frontmatter & encoding: 11 SKILL.md verified
[OK]   markdown pointers: all references verified
[OK]   Antigravity skills.json points to ~/.agents/skills
SUMMARY: ALL CHECKS PASSED
```

## 快速开始

最低环境：支持 `AGENTS.md` / `SKILL.md` 的任意 AI 编程宿主；运行门禁脚本需 Python 3.10+（零第三方依赖）。

### 方式一：局部抄作业（最推荐）

不需要照搬整套体系，直接复制你最需要的单个目录或脚本即可生效：

- **治前端「AI 味」与模板化**：复制 [`skills/design-taste/`](skills/design-taste/SKILL.md) 到你的技能目录（内置四层设计词汇、6 篇细分参考、私藏开源字库清单及零依赖本地多稿对照壳）。
- **开源发版前防密钥与脚手架泄露**：直接下载 [`scripts/check_public_repo.py`](scripts/check_public_repo.py)，在目标仓库根目录运行：
  ```bash
  python check_public_repo.py --public
  ```

### 方式二：整套挂载为跨宿主全局底座

```bash
git clone https://github.com/zhangxq0606-ctrl/Bitpirate-AgentMD.git ~/.agents
python ~/.agents/scripts/verify_links.py
```

1. 按 [`docs/硬链接维护指南.md`](docs/硬链接维护指南.md) 将 `~/.agents/AGENTS.md` 硬链接到你本机使用的宿主入口（Codex / Antigravity / OpenCode / Trae 等），脚本会自动跳过未安装宿主。
2. 直接把 [`AGENTS.md`](AGENTS.md) 中的个人称呼（`船长`）和协作偏好替换成你自己的习惯，即可投入日常开发。

## 与普通提示词合集的 4 点不同

- **语义留模型，机械交脚本**：把多宿主静默断链、YAML 语法、死链指针、公开仓防泄密和开发盘体检全部下沉为零依赖 Python 校验，不靠长篇文字祈祷模型自觉；并配元技能 [`writing-for-agents`](skills/writing-for-agents/SKILL.md) 控制规则膨胀。
- **单一正本跨宿主，低常驻按需加载**：不绑定单一 IDE，所有厚知识与参考文档通过路由指针按场景读取，把上下文注意力留给当前真实任务。
- **保留真实脾气与反共识护栏**：包含拍板前防盲区审计 [`grill-xq`](skills/grill-xq/SKILL.md)、单回合跨模型批判质检 [`review`](skills/review/SKILL.md)、严禁代笔的口播结构教练 [`thinking-partner`](skills/thinking-partner/SKILL.md)，以及带反向盲区校准镜的 [`产品与审美母本.md`](docs/产品与审美母本.md)。
- **覆盖独立开发交付的最后一公里**：完整沉淀了免商业签名桌面端安全自更新、开源免费代码签名与微软商店避坑、国内直连 CI 防呆与防文档膨胀契约，全部来自真实上线产品踩坑。

## 核心资产速查

| 分类 | 代表文件 | 解决的核心问题 |
|---|---|---|
| 全局与理念 | [`AGENTS.md`](AGENTS.md) · [`产品与审美母本.md`](docs/产品与审美母本.md) | 独立判断、授权红线、产品否决尺与双轨审美标准 |
| 设计与创作 | [`design-taste`](skills/design-taste/SKILL.md) · [`thinking-partner`](skills/thinking-partner/SKILL.md) | 打破 AI 模板味、多稿本地对照预览、口播脚本收束 |
| 调研与决策 | [`deep-research`](skills/deep-research/SKILL.md) · [`grill-xq`](skills/grill-xq/SKILL.md) · [`review`](skills/review/SKILL.md) | 双层验真深度调研、反共识盲区审计、跨模型批判过滤 |
| 工程与交付 | [`project-lifecycle`](skills/project-lifecycle/SKILL.md) · [`git-commit`](skills/git-commit/SKILL.md) · [`handoff`](skills/handoff/SKILL.md) · [`desktop-self-update`](skills/desktop-self-update/SKILL.md) · [`browser-ops`](skills/browser-ops/SKILL.md) | 项目状态机、提交安全门禁、增量交接、免签名自更新与浏览器防风控 |
| 参考手册 | [`开源代码签名与上架指南.md`](docs/开源代码签名与上架指南.md) · [`开源交付与CI防呆.md`](docs/开源交付与CI防呆.md) · [`公开仓库发布规范.md`](docs/公开仓库发布规范.md) · [`工作区文件管理.md`](docs/工作区文件管理.md) · [`文档与进度规范.md`](docs/文档与进度规范.md) | 覆盖安全、发版、文档防膨胀与磁盘分层清理的实战避坑 |
| 门禁脚本 | [`verify_links.py`](scripts/verify_links.py) · [`check_public_repo.py`](scripts/check_public_repo.py) · [`check_dev_disk.py`](scripts/check_dev_disk.py) | 跨宿主一致性、开源防泄密、只读开发盘体检 |

## 说明与许可

- 本仓库由作者（比特海盗 / bitpirate）日常自用的私有 `.agents` 底座经白名单脱敏导出，保留原始个人风格与实战心法，按阶段低频同步更新。
- 全部内容仅在本地运行，不上传任何代码或对话数据；遵循 [MIT License](LICENSE) 开源。
