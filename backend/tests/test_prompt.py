import pytest

from app.core.rag.prompt import SYSTEM_PROMPT, build_user_prompt, build_general_prompt


class TestBuildUserPrompt:
    def test_prompt_with_chunks_and_query(self):
        chunks = [
            {"content": "灵山大佛高88米", "source_filename": "guide.txt"},
            {"content": "梵宫是一座佛教艺术殿堂", "source_filename": "intro.txt"},
        ]
        result = build_user_prompt(chunks, "灵山大佛有多高？")
        assert "灵山大佛高88米" in result
        assert "梵宫是一座佛教艺术殿堂" in result
        assert "游客问题：灵山大佛有多高？" in result
        assert "来源：guide.txt" in result
        assert "来源：intro.txt" in result
        assert "---" not in result
        assert "【来源：" in result

    def test_prompt_with_history(self):
        chunks = [{"content": "灵山大佛高88米", "source_filename": "guide.txt"}]
        history = [
            {"role": "user", "content": "你好"},
            {"role": "assistant", "content": "你好！有什么可以帮你的？"},
        ]
        result = build_user_prompt(chunks, "大佛多高？", history=history)
        assert "历史对话：" in result
        assert "游客：你好" in result
        assert "助手：你好！有什么可以帮你的？" in result

    def test_empty_chunks(self):
        result = build_user_prompt([], "测试问题")
        assert "游客问题：测试问题" in result
        assert "参考资料：" in result

    def test_system_prompt_exists(self):
        assert isinstance(SYSTEM_PROMPT, str)
        assert len(SYSTEM_PROMPT) > 0
        assert "景区智能导览助手" in SYSTEM_PROMPT
        assert "markdown" in SYSTEM_PROMPT
        assert "动作描写" in SYSTEM_PROMPT
        assert "TTS 朗读" in SYSTEM_PROMPT


class TestBuildGeneralPrompt:
    def test_includes_new_rules(self):
        result = build_general_prompt("峨眉山", "峨眉仙")
        assert "峨眉山" in result
        assert "峨眉仙" in result
        assert "markdown" in result
        assert "TTS 朗读" in result
        assert "纯文本" in result
