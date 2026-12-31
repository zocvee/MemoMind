import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field
from typing import Literal
from pydantic import BaseModel, Field, ValidationError

load_dotenv()

api_key = os.getenv("LLM_API_KEY")
base_url = os.getenv("LLM_BASE_URL")
model = os.getenv("LLM_MODEL")
client = OpenAI(
    api_key=api_key,
    base_url=base_url
)

class DocumentAnalysis(BaseModel):
    title: str = Field(min_length=1,max_length=20)
    summary: str = Field(min_length=1,max_length=80)
    keywords: list[str] = Field(min_length=3, max_length=5)
    category: Literal["后端开发","前端开发","数据库","人工智能","其他"]


def ask_llm(question: str):
    # 构造消息
    messages = [
        {
            "role": "system",
            "content": "你是一名专业的技术文档分析助手,提取标题最多二十字,生成摘要最多八十字,提取3到5个关键字,判断文章所属分类,禁止编造原文没有的信息,只返回合法的 JSON 对象,不使用 Markdown 代码块,不添加任何解释性文字,必须包含 title、summary、keywords、category 四个字段,keywords 必须是字符串数组,分类只能从「后端开发、前端开发、数据库、人工智能、其他」中选择"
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

def parse_analysis(content: str) -> DocumentAnalysis:
    # JSON 解析
    data = json.loads(content)
    # Pydantic 校验
    result = DocumentAnalysis.model_validate(data)
    # 返回校验结果
    return result

def calculate_cost(input_tokens: int, output_tokens: int) -> float:
    # 计算费用
    input_cost = input_tokens / 1_000_000 * 0.5
    output_cost = output_tokens / 1_000_000 * 2
    # 返回总费用
    return input_cost + output_cost

def main():
    # 接收文档内容 / 问题
    question = input("请输入问题：")
    # 调用模型
    response = ask_llm(question)
    # 获取 Token 用量
    content = response.choices[0].message.content
    usage = response.usage

    input_tokens = usage.prompt_tokens
    output_tokens = usage.completion_tokens
    total_tokens = usage.total_tokens
    # 调用费用计算函数
    total_cost = calculate_cost(input_tokens, output_tokens)
    # 打印用量和费用
    print(f"输入Token: {input_tokens}")
    print(f"输出Token: {output_tokens}")
    print(f"总Token: {total_tokens}")
    print(f"预估费用: {total_cost:.8f} 元")
    try:
        # 调用解析函数
        result = parse_analysis(content)
    except json.JSONDecodeError:
        print("模型返回的内容不是合法的JSON")
        return
    except ValidationError as e:
        print("模型返回的数据不符合要求")
        print(e)
        return
    # 打印文档分析结果
    print("标题：", result.title)
    print("摘要：", result.summary)
    print("关键词：", ", ".join(result.keywords))
    print("分类：", result.category)

if __name__ == "__main__":
    main()