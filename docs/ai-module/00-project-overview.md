# AI Module Documents Overview

本目录用于沉淀 AI 智能问答模块从需求、选型、设计、验证到交接的工程记录。文件管理风格参考 `polyu-internship-project/documents`：主线用 Planning 推进，日常用 Journal 记录，需求用 PRD，设计按 HLD/LLD 分层。

## 读者怎么开始

1. 先读 `99-project-planning.md`：知道当前任务队列、完成状态和下一步。
2. 再读 `97-journal.md`：知道最近做过什么、为什么改、还有什么阻塞。
3. 需要理解目标读 `01-requirements/01-prd-ai-rag.md`。
4. 需要理解选型和设计读 `02-design/README.md`，再跳到对应 HLD/LLD。
5. 需要测试验收读 `03-validation/01-test-and-acceptance.md`。

## 当前主线

当前主线是完成 AI 智能问答模块的一期闭环：

```text
景区资料 -> 知识库 -> 检索 -> 大模型生成 -> 兜底 -> 交互记录
```

第一阶段优先做 RAG 智能问答。路线推荐、情感分析、语音和数字人联动先作为后续扩展。

## 文档职责

| 位置 | 职责 |
|---|---|
| `99-project-planning.md` | 路线图、任务状态、下一步、DoD |
| `97-journal.md` | 关键进展、决策、验证、阻塞 |
| `01-requirements/` | PRD、需求边界、成功标准 |
| `02-design/` | 技术选型、HLD、LLD、模块边界、接口设计 |
| `03-validation/` | 测试范围、验收标准、测试记录 |
| `04-challenges/` | 风险、阻塞、兜底方案 |
| `98-runbook/` | 后续安装、运行、构建知识库、测试命令 |
| `99-knowledge-base/` | 文档写作规则、资料笔记、参考内容 |

## 写作规则

- PRD 只写要做什么、非目标、边界和成功标准。
- 技术选型只写为什么选，不写类和接口。
- HLD 写整体架构、数据流和模块边界。
- LLD 写接口、数据结构、错误处理和测试。
- Journal 只写关键进展、验证、阻塞和下一步，不写聊天流水。

## 更新记录

| 日期 | 更新内容 |
|---|---|
| 2026-06-06 | 重构 AI 模块文档为 PRD/HLD/LLD/Planning/Journal 风格 |
