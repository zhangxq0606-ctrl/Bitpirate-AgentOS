# {{PROJECT_NAME}} 项目规则

## 项目定位

- 目标：{{PROJECT_PURPOSE}}
- 项目根目录：`{{PROJECT_ROOT}}`

## 事实源导航

| 事实 | 权威位置 |
|---|---|
| 产品定位、范围与业务规则 | `{{PRODUCT_SOURCE}}` |
| 技术架构、模块与公共契约 | `{{ARCHITECTURE_SOURCE}}` |
| 生命周期、已验证能力与阻塞 | `{{PROGRESS_SOURCE}}` |
| 运行与排障 | {{OPERATIONS_SOURCE}} |
| 活跃 Goal | `{{PROGRESS_SOURCE}}` 的 `active_goal` 指针；为空时不读取 `goals/` |

## 工作路径

- 读取 `{{PROGRESS_SOURCE}}` 判断生命周期；`work_status` 暂停或阻塞时保留原生命周期与活跃 Goal。
- `bootstrap` / `foundation-planning` / `foundation-goal`：按项目生命周期资产执行。
- `normal-development`：直接处理普通开发任务，不创建 Goal。
- `evolution-goal`：只执行已确认 Goal 的边界，闭环后返回正常开发。

## 验证入口

- 安装：{{INSTALL_COMMAND}}
- 构建：{{BUILD_COMMAND}}
- 测试：{{TEST_COMMAND}}
- 运行：{{RUN_COMMAND}}

每项验证入口只能是：真实且已验证的命令、`待建立`，或`不适用（原因）`。Foundation 退出前，所有适用命令必须实测；不适用项必须保留原因。

生命周期结构检查使用共享技能中的 `python <skill-root>/scripts/validate_project_scaffold.py <project-root>`；`<skill-root>` 是已定位的生命周期技能目录。事实源使用非默认名称时，传入本表登记的产品、架构与进度路径参数，不复制脚本到项目中。

## 项目特有约束

{{PROJECT_SPECIFIC_RULES}}

全局行为、安全、授权、Git 与终端规则由自动加载的全局 `AGENTS.md` 提供，本文件不重复，也不得降低其约束。
