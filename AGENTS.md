# AGENTS.md

如果我没有让你动AGENTS.md，不要动任何AGENTS.md。

任何完整的更改都要git commit。

你的思考过程跟消息都要用中文。

项目前端用pnpm，后端用uv。

### 文档驱动

这个项目的开发完全按照docs/的指导，不要编写任何与文档冲突的代码。

做出任何更改之后必须严格检查代码与文档是否对齐。

如果用户要求增减/修改功能，必须先修改相关文档，然后完全依据文档修改相关代码。

### 测试驱动

你编写的任何代码必须可测试，编写的测试必须覆盖所有代码。

如果用户要求增减/修改功能，必须编写相关测试，然后进行测试。

### Git 规范

- 分支命名：`feat/*`（功能）、`fix/*`（修复），从 `master` 切出
- 提交信息：Conventional Commits（`feat`/`fix`/`docs`/`refactor`/`chore`），用中文简述
- 完整的功能或修复完成后必须 commit，不要堆积大量未提交改动

### 代码质量

- 严格类型安全：后端 Pydantic + mypy，前端 TypeScript strict
- 禁止 `as any` / `@ts-ignore` / `# type: ignore`（vendor 第三方代码的适配点除外）
- 后端工具链：uv + ruff（格式化 + lint）+ pytest
- 前端工具链：pnpm + tsc + vitest
- 第三方 vendor 代码（如 `backend/vendor/`）保留原版，仅在必要处做最小适配并标注

