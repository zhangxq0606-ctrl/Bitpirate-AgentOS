# 个人私藏开源字体库（Font Vault）

船长亲自挑选并定调的 **6 款 SIL OFL 1.1 真开源** 终极字库（个人、商用、子集裁剪、随公开开源仓库打包分发均零限制）。按需读取使用：日常高频工作台默认仍守系统清晰无衬线栈，需要品牌展示、东方器物感、书卷长文或指定使用私藏字体时直接取用。

## 1. 推荐搭配组合

- **展示 / 器物铭牌搭档（高冷锐利）**：`Cormorant Garamond`（西文大字）+ `朱雀仿宋`（中文大字）
  - 适用：展示页首屏、个人名片、品牌字标、海报主视觉、深色器物与文化调性页面。
- **长文 / 笔记阅读搭档（温润耐读）**：`Newsreader`（西文正文）+ `霞鹜文楷`（中文正文）
  - 适用：长文博客、知识管理、读书卡片、视频字幕、人文与温和调性界面。
- **现代 UI 与遥测配角（不抢戏、高辨识）**：`Instrument Sans`（西文按钮/导航/表单，中文回退系统高清无衬线）+ `Maple Mono NF CN`（版本号、代码、终端与中英 2:1 对齐数据遥测）。

## 2. 完整收录表（6 款 · 全员 SIL OFL 1.1）

| 字体 | 角色与气质 | 官方正本 | Web 轻量接入（按需分片） |
|---|---|---|---|
| **朱雀仿宋** (`Zhuque Fangsong`) | 中文展示衬线 · 民国活字清冷剑锋 | `github.com/TrionesType/zhuque` | `https://fontsapi.zeoseven.com/7/main/result.css`（`font-family: "Zhuque Fangsong (technical preview)"`）或 `cn-font-split` 自托管 |
| **霞鹜文楷** (`LXGW WenKai`) | 中文人文长文 · 仿宋楷书之间温润笔意 | `github.com/lxgw/LxgwWenKai` | `https://fontsapi.zeoseven.com/292/main/result.css`（`font-family: "LXGW WenKai"`）或自托管分片 |
| **Cormorant Garamond** | 西文展示衬线 · 法式极细高对比雕塑感 | `github.com/CatharsisFonts/Cormorant` | Google Fonts：`Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500` 或自托管 WOFF2 |
| **Newsreader** | 西文出版衬线 · 带光学尺寸轴，大小字皆锐利 | `github.com/productiontype/Newsreader` | Google Fonts：`Newsreader:ital,opsz,wght@0,6..72,400..600;1,6..72,400..500` 或自托管 WOFF2 |
| **Instrument Sans** | 西文 UI 无衬线 · 修长干练带编辑锋芒 | `github.com/Instrument/instrument-sans` | Google Fonts：`Instrument+Sans:wght@400..700` 或自托管 WOFF2 |
| **Maple Mono NF CN** | 等宽代码与遥测 · 微圆角连字 + 中英 2:1 对齐 | `github.com/subframe7536/maple-font` | `https://fontsapi.zeoseven.com/442/main/result.css`（`font-family: "Maple Mono NF CN"`）或自托管 WOFF2 |

## 3. 使用纪律

- **国内直连与防白屏**：线上生产项目不强挂海外整包中文字体，须配 `font-display: swap`、按需分片（`cn-font-split` 或可靠分片 CDN）并设干净的系统回退栈。
- **角色克制**：西文衬线斜体（`italic`）留给引语、副标或轻强调；应用表单、按钮与表格数字交给 `Instrument Sans` / 系统无衬线与 `Maple Mono NF CN`，不把常规控件全页硬套衬线。
