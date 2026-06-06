# AI 模块项目计划与进展

## 使用方式

- 本文件维护路线图、当前任务队列和任务完成标准。
- 日常进展写入 `97-journal.md`。
- 需求变化更新 `01-requirements/01-prd-ai-rag.md`。
- 架构变化更新 `02-design/01-hld-ai-rag.md`。
- 底层实现变化更新对应 LLD。

## 当前阶段

当前阶段：`M0 文档体系与 RAG 一期方案设计`

项目已有后端和 RAG 雏形，但 AI 模块设计文档正在重新收敛为简洁的 PRD/HLD/LLD 风格。

## 全局里程碑

- `[DONE]` M0-1：建立 AI 模块文档目录。
- `[DONE]` M0-2：重构文档管理风格为 PRD/HLD/LLD/Planning/Journal。
- `[DONE]` M1：完成 AI 智能问答模块 PRD。
- `[DONE]` M2：完成 AI 智能问答模块技术选型。
- `[TODO]` M3：完成 AI 智能问答模块 HLD。
- `[TODO]` M4：完成知识库构建 LLD。
- `[TODO]` M5：完成 RAG 问答 LLD。
- `[TODO]` M6：完成 Prompt 与模型接口 LLD。
- `[TODO]` M7：完成测试与验收方案。
- `[TODO]` M8：进入实现和验证。

## 当前执行队列

| 优先级 | 任务 | 输出文档 | DoD | 状态 |
|---|---|---|---|---|
| P0 | 明确 RAG 一期需求 | `01-requirements/01-prd-ai-rag.md` | 目标、非目标、功能需求、成功标准清楚 | DONE |
| P0 | 明确 RAG 一期技术选型 | `02-design/00-technical-selection.md` | 关键技术选择、风险、一期范围清楚 | DONE |
| P0 | 设计 HLD | `02-design/01-hld-ai-rag.md` | 架构、模块边界、关键流程清楚 | TODO |
| P0 | 设计知识库 LLD | `02-design/02-lld-knowledge-base.md` | 输入、输出、构建流程、错误处理清楚 | TODO |
| P0 | 设计 RAG 问答 LLD | `02-design/03-lld-rag-qa.md` | 检索、重排、生成、兜底、日志清楚 | TODO |
| P1 | 设计 Prompt/模型接口 LLD | `02-design/04-lld-prompt-model-interface.md` | Prompt 分类、模型接口、配置和异常清楚 | TODO |
| P1 | 测试与验收方案 | `03-validation/01-test-and-acceptance.md` | 测试问题、验收指标、记录格式清楚 | TODO |

## 下一步

下一步进入 `02-design/01-hld-ai-rag.md`，只写高层架构和数据流，不写底层接口。

## 更新记录

| 日期 | 更新内容 |
|---|---|
| 2026-06-06 | 将开发计划重构为参考项目风格的 Planning/Tracker |
