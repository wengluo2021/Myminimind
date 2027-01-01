import argparse
import getpass
import os
import sys

from openai import OpenAI

parser = argparse.ArgumentParser(description="Chat with MiniMind or DeepSeek Flash")
parser.add_argument("--provider", choices=("local", "deepseek"), default="local")
parser.add_argument("--model", help="Override the selected provider's model ID")
args = parser.parse_args()

if args.provider == "deepseek":
    api_key = os.environ.get("DEEPSEEK_API_KEY", "").strip()
    if not api_key and sys.stdin.isatty():
        api_key = getpass.getpass("DeepSeek API key: ").strip()
    if not api_key:
        parser.error("Set DEEPSEEK_API_KEY before selecting the DeepSeek provider.")
    base_url = "https://api.deepseek.com"
    model = args.model or "deepseek-flash"
    request_options = {}
else:
    api_key = "sk-123"
    base_url = "http://localhost:11434/v1"
    model = args.model or "minimind-local:latest"
    request_options = {
        "extra_body": {
            "chat_template_kwargs": {"open_thinking": True},
            "reasoning_effort": "medium",
        }
    }

client = OpenAI(api_key=api_key, base_url=base_url)
stream = True
conversation_history_origin = []
conversation_history = conversation_history_origin.copy()
history_messages_num = 0  # 必须设置为偶数（Q+A），为0则不携带历史对话
while True:
    try:
        query = input('[Q]: ')
    except (EOFError, KeyboardInterrupt):
        break
    conversation_history.append({"role": "user", "content": query})
    response = client.chat.completions.create(
        model=model,
        messages=conversation_history[-(history_messages_num or 1):],
        stream=stream,
        temperature=0.8,
        max_tokens=2048,
        top_p=0.8,
        **request_options,
    )
    if not stream:
        if not response.choices or response.choices[0].message is None:
            raise ValueError("LLM returned empty or filtered response")
        assistant_res = response.choices[0].message.content
        print('[A]: ', assistant_res)
    else:
        print('[A]: ', end='', flush=True)
        assistant_res = ''
        for chunk in response:
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta
            if delta is None:
                continue
            r = getattr(delta, 'reasoning_content', None) or ""
            c = delta.content or ""
            if r:
                print(f'\033[90m{r}\033[0m', end="", flush=True)
            if c:
                print(c, end="", flush=True)
            assistant_res += c

    conversation_history.append({"role": "assistant", "content": assistant_res})
    print('\n\n')
