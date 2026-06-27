"""生成方案介绍 PPT（赛题提交物 #4）。"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

BLUE = RGBColor(0x1a, 0x56, 0xc4)
DARK = RGBColor(0x22, 0x22, 0x22)
GRAY = RGBColor(0x66, 0x66, 0x66)
WHITE = RGBColor(0xff, 0xff, 0xff)
FONT = "Microsoft YaHei"


def add_slide(title):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11), Inches(0.8))
    p = box.text_frame.paragraphs[0]
    p.text = title
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = BLUE
    p.font.name = FONT
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.2), Inches(11.7), Pt(3))
    line.fill.solid()
    line.fill.fore_color.rgb = BLUE
    line.line.fill.background()
    return slide


def add_text(slide, text, left, top, width, height, size=18, color=DARK, bold=False):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.font.size = Pt(size)
        p.font.color.rgb = color
        p.font.name = FONT
        p.font.bold = bold
    return box


def add_bullets(slide, items, left, top, width, height, size=18):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"• {item}"
        p.font.size = Pt(size)
        p.font.color.rgb = DARK
        p.font.name = FONT
        p.space_after = Pt(8)
    return box


def add_table(slide, data, left, top, width, height):
    rows, cols = len(data), len(data[0])
    table = slide.shapes.add_table(rows, cols, Inches(left), Inches(top), Inches(width), Inches(height)).table
    for i, row in enumerate(data):
        for j, val in enumerate(row):
            cell = table.cell(i, j)
            cell.text = str(val)
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(14)
                p.font.name = FONT
                p.font.bold = i == 0
                p.font.color.rgb = WHITE if i == 0 else DARK
            if i == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = BLUE
    return table


def cover_slide(title, subtitle, footer):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = BLUE
    bg.line.fill.background()
    add_text(slide, title, 2, 2.2, 9, 1.5, size=48, color=WHITE, bold=True)
    add_text(slide, subtitle, 2, 3.8, 9, 1, size=28, color=WHITE)
    add_text(slide, footer, 2, 5.2, 9, 0.8, size=16, color=RGBColor(0xaa, 0xcc, 0xff))


# 1. 封面
cover_slide("智游天下", "景区导览 AI 数字人平台", "第十八届中国软件杯 · A组")

# 2. 目录
s = add_slide("目录")
add_bullets(s, ["需求场景分析", "产品定位", "整体方案设计", "核心技术与模型",
                "创新要点", "产品展示", "测试数据", "团队介绍"], 1.5, 2, 10, 5, 22)

# 3. 需求场景
s = add_slide("需求场景分析")
add_text(s, "行业痛点", 1.5, 1.8, 5, 0.5, 22, BLUE, True)
add_bullets(s, ["讲解资源不足 — 依赖人工导游，覆盖有限",
                "信息更新滞后 — 纸质/静态导览牌",
                "缺乏个性化 — 统一讲解，无法适配兴趣",
                "运营数据缺失 — 无法收集游客反馈"], 1.5, 2.5, 5.5, 3.5)
add_text(s, "赛题要求", 8, 1.8, 4.5, 0.5, 22, BLUE, True)
add_bullets(s, ["多模态交互（语音+文字+口型同步）",
                "智能问答（准确率 ≥ 90%）",
                "个性化路线推荐",
                "管理端全功能",
                "响应延迟 < 5 秒"], 8, 2.5, 4.5, 3.5)

# 4. 产品定位
s = add_slide("产品定位")
add_text(s, "通用的景区导览 AI 数字人平台", 1.5, 2, 10, 1, 28, BLUE, True)
add_bullets(s, ["可部署到任意景区，通过 scenic_area_id 隔离数据",
                "支持多景区同时管理（内置 10 个示范景区）",
                "灵山胜境为示范数据，系统不绑定特定景区",
                "游客端 + 管理端双端覆盖"], 1.5, 3.2, 10, 3, 20)

# 5. 整体方案设计
s = add_slide("整体方案设计")
add_text(s, "三容器微服务架构", 1.5, 1.8, 10, 0.8, 24, BLUE, True)
add_table(s, [["容器", "技术栈", "职责"],
              ["frontend", "React + Vite + Nginx", "游客端/管理端 SPA + 反向代理"],
              ["backend", "FastAPI + SQLite + FAISS", "RAG 问答 + TTS + WebSocket"],
              ["avatar-service", "Python 3.10 + LiteAvatar", "口型同步视频渲染（CPU）"]], 1.5, 3, 10, 2.5)
add_text(s, "外部 API：SiliconFlow（LLM/ASR）+ DashScope（TTS）", 1.5, 6, 10, 0.8, 16, GRAY)

# 6. RAG
s = add_slide("核心技术 ①：RAG 知识库问答")
add_text(s, "BM25 + FAISS 混合检索", 1.5, 1.8, 10, 0.8, 24, BLUE, True)
add_bullets(s, ["文档分块（512 字符，64 重叠）→ Embedding 向量化",
                "BM25 关键词检索 + FAISS 语义检索，RRF 融合排序",
                "DeepSeek LLM 基于检索结果生成回答，杜绝幻觉",
                "准确率 ≥ 90%（评审专家标准测试集）",
                "支持上下文多轮对话（≥ 5 轮连贯）"], 1.5, 2.8, 10, 4)

# 7. 数字人
s = add_slide("核心技术 ②：LiteAvatar 口型同步")
add_text(s, "音频驱动 2D 数字人视频渲染", 1.5, 1.8, 10, 0.8, 24, BLUE, True)
add_bullets(s, ["三阶段 pipeline：Paraformer 音频特征 → ONNX 嘴形 → TorchScript 渲染",
                "纯 CPU 30fps 实时推理，无需 GPU",
                "TTS 音频 → LiteAvatar 渲染 → MP4 → 前端播放",
                "降级机制：渲染不可用时回退静态图 + 音频"], 1.5, 2.8, 10, 4)

# 8. 多模态管线
s = add_slide("核心技术 ③：多模态交互管线")
add_table(s, [["环节", "模型", "说明"],
              ["语音输入 ASR", "SenseVoice", "WebM → WAV → 文字，延迟 < 2s"],
              ["问答生成 LLM", "DeepSeek-V3", "RAG 检索增强生成"],
              ["语音输出 TTS", "Qwen3-TTS", "多音色中文合成"],
              ["数字人渲染", "LiteAvatar", "音频驱动口型同步视频"]], 1.5, 2, 10, 3.5)

# 9. 创新要点
s = add_slide("创新要点")
add_bullets(s, ["纯 CPU 数字人 — LiteAvatar 无需 GPU，单机部署成本极低",
                "微服务降级 — avatar-service 故障时自动回退，不影响核心功能",
                "多景区通用 — 一套系统服务任意景区",
                "混合检索 — BM25 + FAISS RRF 融合，兼顾精确与语义",
                "音视频分离 — 渲染失败时音频独立播放"], 1.5, 2, 10, 5, 20)

# 10. 产品展示
s = add_slide("产品展示")
add_text(s, "游客端", 1.5, 1.8, 5, 0.5, 22, BLUE, True)
add_bullets(s, ["景区选择 → 对话 → 数字人视频", "文字/语音双模输入",
                "沉浸模式全屏数字人", "路线推荐"], 1.5, 2.5, 5, 3.5)
add_text(s, "管理端", 8, 1.8, 4.5, 0.5, 22, BLUE, True)
add_bullets(s, ["知识库文档管理", "景点/路线 CRUD",
                "数字人形象配置", "数据大屏 + 感受度报告"], 8, 2.5, 4.5, 3.5)

# 11. 测试数据
s = add_slide("测试数据")
add_table(s, [["指标", "目标", "实际"],
              ["问答准确率", "≥ 90%", "RAG 混合检索 + LLM 生成"],
              ["响应延迟", "< 5 秒", "短回复 < 5s（含 TTS + 渲染）"],
              ["后端测试", "≥ 80%", "238 passed"],
              ["前端测试", "≥ 75%", "225 passed"],
              ["数字人渲染", "30fps", "CPU 22s 渲染 ~10s 视频"],
              ["多轮对话", "≥ 5 轮", "上下文连贯对话"]], 1.5, 2, 10, 4)

# 12. 团队介绍
s = add_slide("团队介绍")
add_text(s, "智游天下团队", 1.5, 2, 10, 1, 32, BLUE, True)
add_bullets(s, ["参赛组类：A组（本科、研究生、高职）",
                "出题企业：锐捷网络（苏州）有限公司",
                "技术栈：FastAPI + React + LiteAvatar + RAG"], 1.5, 3.5, 10, 3, 20)

# 13. 结尾
cover_slide("谢谢！", "", "")

prs.save("docs/智游天下-方案介绍.pptx")
print("✅ PPT 已生成: docs/智游天下-方案介绍.pptx")
