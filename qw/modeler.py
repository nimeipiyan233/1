# modeler.py
import json
from openai import OpenAI
from config import API_KEY, BASE_URL, MODEL_NAME

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)


class Modeler:
    def generate_code(self, user_question, context_data):
        """
        根据用户问题和检索到的上下文生成代码
        """
        # 组装 RAG 上下文
        context_str = ""
        if isinstance(context_data, list):
            for item in context_data:
                context_str += f"- 问题类型: {item['problem_name']} ({item['problem_type']})\n"
                context_str += f"  公式: {item['math_formula_objective']}\n"
                context_str += f"  提示: {item['coding_hint']}\n"
        else:
            context_str = str(context_data)

        system_prompt = "你是一个资深的运筹学专家，擅长使用 OR-Tools 解决组合优化问题。"

        user_prompt = f"""
        【用户需求】：
        {user_question}

        【参考知识库信息】：
        {context_str}

        【任务】：
        请编写一个完整的 Python 脚本解决上述问题。
        1. 必须使用 `ortools` 库。
        2. 代码必须包含必要的 `print` 语句输出最终结果（如最短距离、路径等）。
        3. 如果求解失败，请打印 "No Feasible Solution"。
        4. 请直接输出代码，用 ```python 包裹。
        """

        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.2
        )
        return response.choices[0].message.content