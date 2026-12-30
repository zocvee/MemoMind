import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

api_key = os.getenv("LLM_API_KEY")
base_url = os.getenv("LLM_BASE_URL")
model = os.getenv("LLM_MODEL")
client = OpenAI(
    api_key=api_key,
    base_url=base_url
)
def ask_llm(question: str):
    # 构造消息
    messages = [
        {
            "role": "system",
            "content": "你是一名温柔的Python老师,回答简洁明了,结尾加上 ≡ω≡"
        },
        {
            "role": "user",
            "content": question
        }
    ]
    # 调用模型
    response = client.chat.completions.create(
        model=model,
        messages=messages
    )
    # 返回结果
    return response

def main():
    # 接收用户输入
    question = input("请输入问题：")
    # 调用 ask_llm
    response = ask_llm(question)
    # 提取回复与Token
    content = response.choices[0].message.content
    usage = response.usage
    input_tokens = usage.prompt_tokens
    output_tokens = usage.completion_tokens
    total_tokens = usage.total_tokens
    # 计算费用
    input_cost = input_tokens / 1_000_000 * 0.5
    output_cost = output_tokens / 1_000_000 * 2
    total_cost = input_cost + output_cost
    # 打印结果
    print(f"\nAI: {content}\n")
    print(f"输入Token: {input_tokens}")
    print(f"输出Token: {output_tokens}")
    print(f"总Token: {total_tokens}")
    print(f"预估费用: {total_cost:.8f} 元")


if __name__ == "__main__":
    main()