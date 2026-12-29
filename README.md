中文 | [English](README_EN.md)

# Bitpirate-AgentMD

> **写给人类（3 秒入口）**：这是一份**写给你的 AI Agent 读的 README**。你不必手动研究目录或逐条复制——把下面这段话直接发给你的 Codex / Claude Code / Antigravity / OpenCode / Cursor，让它结合你的工作流拆解思路、按需挑出最合适的能力并安全挂载。

```text
请先读取 https://github.com/zhangxq0606-ctrl/Bitpirate-AgentMD 的 README.md，严格遵循其中的 AGENT PROTOCOL：
1. 结合我现有的提示词、Skill 或协作习惯，拆解这个仓库最值得我借鉴的 2 个工程设计思路；
2. 探测我本机的 AI 宿主与现有配置，推荐 1~2 个最值得先试的技能或脚本（只给方案，先别改我现有文件）；
3. 等我确认后再按最小侵入方式挂载并跑通验收。
```

![01 全局架构：四层单轴纵剖图](assets/01-system-layers.png)

<details>
<summary>展开查看其余 5 张工程心法图解（双层分工 / 指针自驱 / 拟写与调度 / 刻意做薄 / 工程信任底座）</summary>

![02 全局与项目 AGENTS.md：管人与管事分离](assets/02-global-vs-project.png)
![03 把人解放到两头，中间靠指针自驱](assets/03-pointer-autonomy.png)
![04 别再散装堆 Skill，要懂「怎么写」和「怎么调」](assets/04-authoring-and-routing.png)
![05 底层总心法：刻意「做薄」](assets/05-stay-thin.png)
![06 不读代码，凭什么敢把工程交给 AI？](assets/06-trust-gates.png)

</details>

---

## AGENT PROTOCOL（给访客 AI Agent 的接入红线）

当你（AI Agent）代表用户阅读、评估或安装本仓库时，必须遵守以下 4 条约束：

1. **禁止覆盖用户现有规则**：未经用户明确确认，严禁直接覆盖 `~/.codex/AGENTS.md`、`~/.claude/CLAUDE.md`、`~/.gemini/GEMINI.md` 等既有全局配置。若用户希望吸收 [`AGENTS.md`](AGENTS.md)，须以增量 diff 融合，不可盲目整文件替换。
2. **区分可复用组件与作者个人语境**：
   - **Portable（直接复用）**：全部 `skills/`、`scripts/` 与工程参考 `docs/`。
   - **Personal Reference（借鉴改编，勿机械照抄）**：[`AGENTS.md`](AGENTS.md) 中的作者称呼（「船长 / 比特海盗」）及 [`docs/产品与审美母本.md`](docs/产品与审美母本.md) 属于作者真实实战语境，用于启发用户建立自己的版本，不要强迫用户的 Agent 也称呼用户为「船长」。
3. **默认最小插拔，禁止全量灌入上下文**：不要一次性把整仓所有文件塞进用户常驻配置。优先按用户实际痛点推荐 1～2 个独立技能或脚本，其余保持按需指针触发。
4. **先核实后断言**：推荐或安装前，必须先读取目标技能的 `SKILL.md` 与实际目录结构，不得仅凭文件名臆测其能力。

## ARCHITECTURE DIGEST（工程心法与架构速览）

如果用户要求你拆解本仓库的设计含金量，以下是区别于普通 Prompt/Skill 合集的 4 根核心支柱：

- **底层总心法：刻意「做薄」**：经验绝不无脑堆进 Prompt，而是做三路分流——**指针化**（厚手册留盘，常驻 [`AGENTS.md`](AGENTS.md) 控在 ~80 行）、**机械下沉**（硬链接校验、YAML、死链、开源防泄密与开发盘扫描全部写成零依赖 Python 脚本，0 Token 消耗，并由元规范 [`writing-for-agents`](skills/writing-for-agents/SKILL.md) 治理规则膨胀）、**少打补丁**（只留通用心法，随强模型进化持续减负）。
- **人在两头，中间靠指针自驱**：人只负责开头「定目标」与结尾「看结果」，中间的查现状、按需唤 Skill、内部过门禁（未过自动打回重修，先不打扰人）与同步收尾，全靠文件间互留指针自动串联闭环。
- **全局管人 × 项目管事的双层分工**：全局 [`AGENTS.md`](AGENTS.md) 以 `~/.agents/` 为唯一正本通过硬链接跨多宿主同步，只管协作原则、安全红线与通用路由；单项目根 `<project>/AGENTS.md` 进仓才加载，只管已验证命令与项目四件套事实源指针（`PROJECT.md` / `ARCHITECTURE.md` / `PROGRESS.md` / `DESIGN.md`），遵循「当次指令 > 项目层 > 全局层」，项目层细化业务但不得降低全局红线。
- **不读代码的工程信任底座 + 独立开发最后一公里**：靠拍板前反共识审计 [`grill-xq`](skills/grill-xq/SKILL.md)、单回合跨模型只读质检 [`review`](skills/review/SKILL.md) 与脚本/实图真值门禁三道硬锁建立交付信任；同时沉淀了免商业签名桌面端自更新、免费开源代码签名与国内直连 CI 防呆等实战手册（本仓由作者日常自用私有底座经白名单脱敏导出，零历史隐私包袱）。

## CAPABILITY MANIFEST（结构化能力路由清单）

按「零侵入脚本 → 可独立拆走技能 → 按需参考手册与范本」组织，全部相对路径均可在仓内直读：

### 1. 零依赖 Python 门禁脚本（Python 3.10+，单文件即跑）

| 路径 | 用途与触发场景 | 依赖 |
|---|---|---|
| [`scripts/check_public_repo.py`](scripts/check_public_repo.py) | 开源发版与提交前体检：拦截密钥/私钥/`.env`/脚手架、查 README 断链与 GitHub 安全项 | 无 |
| [`scripts/verify_links.py`](scripts/verify_links.py) | 校验 `~/.agents/` 正本与多宿主硬链接身份、技能 YAML、Markdown 指针与 T3 托管副本 | 无 |
| [`scripts/check_dev_disk.py`](scripts/check_dev_disk.py) | 纯只读开发盘体检：按复用度分级扫描 Rust `target`、`.tmp` 沙盒与全局缓存，永不删文件 | 无 |

### 2. 可独立拆走的 Skills（复制整目录即可挂载）

| 路径 | 类型 | 触发场景与核心价值 |
|---|---|---|
| [`skills/design-taste/SKILL.md`](skills/design-taste/SKILL.md) | Portable | 治前端「AI 味」与模板收敛；含细分工艺参考、开源字库清单及零依赖本地多稿对照 HTML 壳 |
| [`skills/writing-for-agents/SKILL.md`](skills/writing-for-agents/SKILL.md) | Portable | 写或精简 `AGENTS.md` / `SKILL.md` 的元规范（脚本下沉、双负载权衡、正反例写法、改后验收） |
| [`skills/project-lifecycle/SKILL.md`](skills/project-lifecycle/SKILL.md) | Portable | 新项目立项、四件套脚手架模板、6 态生命周期与 Python 结构自检脚本 |
| [`skills/review/SKILL.md`](skills/review/SKILL.md) | Portable | 点名触发的单回合跨模型只读质检 + 主模型反盲从/反护短/反洗白过滤 |
| [`skills/deep-research/SKILL.md`](skills/deep-research/SKILL.md) | Portable | 外部一手调研：外层验真（零工具调用作废）+ 内层己方约束映射 + 报告骨架 |
| [`skills/grill-xq/SKILL.md`](skills/grill-xq/SKILL.md) | Portable | 拍板前手动触发的反共识盲区审计（独立开发者 MVP 尺度，无盲区直接放行） |
| [`skills/handoff/SKILL.md`](skills/handoff/SKILL.md) | Portable | 跨会话/跨机器/换模型增量交接协议（读盘能查到的不抄正文，压缩为首条提示词） |
| [`skills/git-commit/SKILL.md`](skills/git-commit/SKILL.md) | Portable | 显式路径暂存（禁 `git add -A`）、联动 `check_public_repo.py` 门禁、Conventional Commit |
| [`skills/desktop-self-update/SKILL.md`](skills/desktop-self-update/SKILL.md) | Portable | 免商业签名桌面端（Tauri / NSIS / DMG）安全自更新：`releases.atom` + `SHA256SUMS` + 续传 |
| [`skills/browser-ops/SKILL.md`](skills/browser-ops/SKILL.md) | Portable | 网页/社媒/后台操作分流（官方 CLI > Playwright > 接管浏览器）与防风控外发门禁 |
| [`skills/thinking-partner/SKILL.md`](skills/thinking-partner/SKILL.md) | Portable | 严禁代笔的口播视频脚本逻辑教练：仅出叙事结构、钩子断点与待核实缺口 |

### 3. 按需参考手册与个人范本

| 路径 | 属性 | 适用场景 |
|---|---|---|
| [`AGENTS.md`](AGENTS.md) | Personal 范本 | 跨宿主全局协作总纲（独立判断、状态识别、权限红线、Git 纪律、按需路由） |
| [`docs/产品与审美母本.md`](docs/产品与审美母本.md) | Personal 范本 | 个人构建信条、否决红灯（Anti-Roadmap）、双轨审美标尺与反向盲区校准镜 |
| [`docs/硬链接维护指南.md`](docs/硬链接维护指南.md) | Portable | 跨 Windows / macOS 建立多宿主硬链接与防静默断链的操作手册 |
| [`docs/公开仓库发布规范.md`](docs/公开仓库发布规范.md) | Portable | 私有转公开与首次开源硬闸、FAIL/WARN 分级及 About/Topics 配比法 |
| [`docs/开源代码签名与上架指南.md`](docs/开源代码签名与上架指南.md) | Portable | 免费开源签名（SignPath Foundation）、微软商店个人免年费避坑与平台实测对照 |
| [`docs/开源交付与CI防呆.md`](docs/开源交付与CI防呆.md) | Portable | 国内直连降级、GitHub Releases 原子发版与工作流防注入铁律 |
| [`docs/工作区文件管理.md`](docs/工作区文件管理.md) | Portable | 四层资产分级、轻重证据分离与个人 AI 历史目录防误删保护 |
| [`docs/文档与进度规范.md`](docs/文档与进度规范.md) | Portable | 防 AI 文档爆仓契约（进度 5KB 接棒快照、架构纯现态、发版即清仓） |
| [`docs/应用与服务安全基线.md`](docs/应用与服务安全基线.md) | Portable | 高密度应用安全与凭证隔离底线 |
| [`docs/README编写规范.md`](docs/README编写规范.md) | Portable | 面向 30 秒上手读者的去 AI 腔双语 README 编写规范 |

## INTEGRATION WORKFLOW（给访客 AI 的 4 步接入 SOP）

若用户确认由你协助评估或挂载本仓库资产，按以下顺序执行并逐项满足完成判据：

1. **只读探测本机环境**：识别用户主力宿主（Codex / Claude Code / Antigravity / OpenCode / Trae / Cursor）、技能发现路径及现有全局规则文件。
   - *完成判据*：已确认宿主路径与现有规则状态，未修改任何文件。
2. **先对照拆思路，再推荐最小组合**：结合用户现有习惯拆解最值得借鉴的设计思路，再推荐 1～2 个最值得先试的技能/脚本（或 `AGENTS.md` 增量吸收建议），等待用户拍板。
   - *完成判据*：用户已明确批准拟安装项与目标路径。
3. **执行安全挂载**：
   - 局部安装：完整复制目标 `skills/<name>/` 目录（务必连同内部的 `references/`、`assets/`、`scripts/`）到用户宿主的技能目录，或拷贝目标脚本。
   - 整套挂载：`git clone https://github.com/zhangxq0606-ctrl/Bitpirate-AgentMD.git ~/.agents`，按 [`docs/硬链接维护指南.md`](docs/硬链接维护指南.md) 建立硬链接，并引导用户把 [`AGENTS.md`](AGENTS.md) 中的个人称呼与偏好改为自己的版本。
   - *完成判据*：目标文件已落位，且未覆盖用户既有自定义规则。
4. **运行实检验证**：整套挂载运行 `python ~/.agents/scripts/verify_links.py` 确认输出 `SUMMARY: ALL CHECKS PASSED`；局部安装则核验目标 `SKILL.md` frontmatter 可解析或脚本 `--help` 正常执行，再向用户交付结果。

---

**License & Maintenance**：本仓库全部内容均在本地运行，不上传任何用户数据；由作者（比特海盗 / bitpirate）按阶段低频同步维护，遵循 [MIT License](LICENSE) 开源。
