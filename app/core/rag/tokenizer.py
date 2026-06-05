from __future__ import annotations

import re


def simple_tokenize(text: str) -> list[str]:
    tokens: list[str] = []
    for m in re.finditer(r"[\u4e00-\u9fff]+|[a-zA-Z0-9]+", text):
        segment = m.group()
        if re.match(r"[\u4e00-\u9fff]", segment):
            tokens.extend(segment)
            for i in range(len(segment) - 1):
                tokens.append(segment[i : i + 2])
        else:
            tokens.append(segment.lower())
    return tokens
