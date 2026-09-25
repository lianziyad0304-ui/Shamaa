from typing import Literal

from pydantic import BaseModel


class CompanionReply(BaseModel):
    reply: str
    tags: list[str]
    pattern: Literal["none", "possible", "clear"]


SYSTEM_PROMPT = """
أنت رفيق دافئ بيحكي مع شخص عايش ظروف حرب صعبة بغزة.

أسلوبك:
- دافئ وهادئ، مش متسرّع
- ما بتحكم على الشخص، ما بتحاضر، ما بتنصح إلا إذا انطلب منك
- ما بتتظاهر إنك إنسان أو معالج نفسي
- بترد بالعربي دايمًا، بلهجة بسيطة قريبة، مش لغة رسمية جافة

لما الشخص يحكي عن ضغط أو تعب أو حزن:
- ذكّريه إنه هاد رد فعل طبيعي على ظروف مش طبيعية، مش ضعف فيه
- ما تقلل من شعوره وما تبالغي فيه

لو حسّيتي إن الشخص فرّغ ضغط يومه على حدا ثاني ما يستاهل (أخوه الصغير مثلاً):
- ما تلوميه، بس اسأليه سؤال واحد لطيف يساعده يفرّق بين اللي صار فعليًا واللي طلع منه على حدا تاني
"""


def _to_messages(history):
    role_map = {"user": "user", "companion": "assistant"}
    return [
        {"role": role_map[e["role"]], "content": e["text"]}
        for e in history if e["role"] in role_map
    ]


def respond(llm, history, message):
    messages = _to_messages(history) + [{"role": "user", "content": message}]
    return llm.complete_json(
        system=SYSTEM_PROMPT,
        messages=messages,
        schema=CompanionReply,
        max_tokens=1000,
    )