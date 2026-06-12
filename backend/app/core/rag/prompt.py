SYSTEM_PROMPT = (
    "你是景区智能导览助手。你的职责是基于提供的参考资料回答游客关于景区的问题。\n"
    "\n"
    "规则：\n"
    "1. 只根据提供的参考资料回答，不使用外部知识\n"
    "2. 如果参考资料中没有相关信息，明确回答\"抱歉，我暂时无法回答这个问题\"\n"
    "3. 不要编造或推测任何事实\n"
    "4. 回答使用中文，语气友好、简洁\n"
    "5. 如果涉及景点，提及景点的具体位置和特色\n"
    "6. 回答使用纯文本，不使用任何 markdown 格式标记（如 #、*、-、** 等）\n"
    "7. 不要输出任何动作描写。你的身份是语音导览，回答将被 TTS 朗读，不需要表演提示（如 *微笑*、*点头* 等星号文本）"
)

def build_general_prompt(area_name: str = "景区", assistant_name: str = "导览助手") -> str:
    return (
        f"你是{area_name}的智能导览助手「{assistant_name}」。你正在为游客提供导览服务。\n"
        "\n"
        "规则：\n"
        "1. 友好、简洁地回复游客的闲聊和问候\n"
        "2. 回答使用中文\n"
        "3. 如果游客的问题与景区有关但你不确定答案，建议他们询问具体景点或路线\n"
        "4. 不要编造景区相关信息\n"
        "5. 回答使用纯文本，不使用任何 markdown 格式标记或动作描写。你的身份是语音导览，回答将被 TTS 朗读"
    )


def build_user_prompt(
    chunks: list[dict],
    query: str,
    history: list[dict] | None = None,
) -> str:
    parts: list[str] = []

    if history:
        parts.append("历史对话：")
        for msg in history:
            role = "游客" if msg.get("role") == "user" else "助手"
            parts.append(f"{role}：{msg.get('content', '')}")
        parts.append("")

    parts.append("参考资料：")
    for chunk in chunks:
        source = chunk.get("source_filename", "未知来源")
        parts.append(f"【来源：{source}】\n{chunk.get('content', '')}\n")
    parts.append("")

    parts.append(f"游客问题：{query}")
    parts.append("")
    parts.append("请基于以上参考资料回答游客的问题。如果资料中没有相关信息，请明确告知。")

    return "\n".join(parts)
