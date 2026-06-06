# Design

本目录放 AI 模块设计文档。技术选型说明“为什么选”，HLD 说明“整体怎么组织”，LLD 说明“具体模块怎么落地”。

## 阅读顺序

1. `00-technical-selection.md`：先看技术取舍。
2. `01-hld-ai-rag.md`：再看整体架构和数据流。
3. `02-lld-knowledge-base.md`：看知识库构建细节。
4. `03-lld-rag-qa.md`：看 RAG 问答链路细节。
5. `04-lld-prompt-model-interface.md`：看 Prompt 和模型接口。
6. `05-lld-route-recommendation.md`、`06-lld-sentiment-report.md`：后续扩展模块。

## 文档职责

| 文档 | 作用 |
|---|---|
| `00-technical-selection.md` | RAG 一期关键技术决策、风险和范围 |
| `01-hld-ai-rag.md` | AI 智能问答模块高层架构、模块边界、关键流程 |
| `02-lld-knowledge-base.md` | 文档解析、知识切分、索引构建、知识来源 |
| `03-lld-rag-qa.md` | 检索、混合检索、重排、生成、兜底、日志 |
| `04-lld-prompt-model-interface.md` | Prompt 模板、模型接口、配置和错误处理 |
| `05-lld-route-recommendation.md` | 路线推荐后续设计 |
| `06-lld-sentiment-report.md` | 情感分析与报告后续设计 |

## 写作规则

- HLD 不写具体函数签名。
- LLD 可以写接口、数据结构、错误处理和测试点。
- 设计变更后同步更新 `99-project-planning.md` 和 `97-journal.md`。
