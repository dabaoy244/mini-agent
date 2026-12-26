import os
from datetime import datetime
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DEEPSEEK_API_KEY"],
    base_url="https://api-maas.teleai.com.cn/v1"
)

def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def calculator(expression):
    allowed = set("0123456789+-*/(). ")
    if not set(expression) <= allowed:
        return "只支持加减乘除和括号"
    return str(eval(expression))

def run_tool(name, args):
    if name == "get_current_time":
        return get_current_time()
    if name == "calculator":
        return calculator(args.get("expression", ""))
    return "未知工具"

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "获取当前的日期和时间，精确到秒",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "计算一个加减乘除表达式，支持括号。参数 expression 是表达式字符串，例如 '123*456'",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string", "description": "要计算的数学表达式"}
                },
                "required": ["expression"]
            }
        }
    }
]

messages = []

print("Mini-Agent 已启动，输入 'q' 退出。")
while True:
    user_input = input("你: ")
    if user_input == "q":
        break
    messages.append({"role": "user", "content": user_input})

    while True:
        response = client.chat.completions.create(
            model="xing4.1-preview",
            messages=messages,
            tools=tools
        )
        message = response.choices[0].message

        if not message.tool_calls:
            print("Agent:", message.content)
            messages.append({"role": "assistant", "content": message.content})
            break

        messages.append(message)
        for tool_call in message.tool_calls:
            args = eval(tool_call.function.arguments) if tool_call.function.arguments else {}
            result = run_tool(tool_call.function.name, args)
            print(f"  [工具] {tool_call.function.name}({args}) -> {result}")
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result
            })