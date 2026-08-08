# main.py
import re
from rag_engine import RAGEngine
from modeler import Modeler
from solver import Solver
from debugger import Debugger


def extract_code(text):
    pattern = r"```(?:python)?(.*?)```"
    match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return text.strip()


def main():
    # 初始化模块
    rag = RAGEngine()
    modeler = Modeler()
    solver = Solver()
    debugger = Debugger()

    # 用户输入
    user_question = """
    我这里有一些城市坐标：(565.0, 575.0), (25.0, 185.0), (345.0, 750.0), (945.0, 685.0), (845.0, 655.0),
(880.0, 660.0), (25.0, 230.0), (525.0, 1000.0), (580.0, 1175.0), (650.0, 1130.0),
(1605.0, 620.0), (1220.0, 580.0), (1465.0, 200.0), (1530.0, 5.0), (845.0, 680.0),
(725.0, 370.0), (145.0, 665.0), (415.0, 635.0), (510.0, 875.0), (560.0, 365.0),
(300.0, 465.0), (520.0, 585.0), (480.0, 415.0), (835.0, 625.0), (975.0, 580.0),
(1215.0, 245.0), (1320.0, 315.0), (1250.0, 400.0), (660.0, 180.0), (410.0, 250.0),
(420.0, 555.0), (575.0, 665.0), (1150.0, 1160.0), (700.0, 580.0), (685.0, 595.0),
(685.0, 610.0), (770.0, 610.0), (795.0, 645.0), (720.0, 635.0), (760.0, 650.0),
(475.0, 960.0), (95.0, 260.0), (875.0, 920.0), (700.0, 500.0), (555.0, 815.0),
(830.0, 485.0), (1170.0, 65.0), (830.0, 610.0), (605.0, 625.0), (595.0, 360.0),
(1340.0, 725.0), (1740.0, 245.0)    
你帮我求解一条最短路径，从一个点出发经过每一个点最后回到出发点。"""
    print(f"🚀 开始解决问题: {user_question[:30]}...")

    # 1. RAG 检索
    print("🔍 正在检索知识库...")
    context = rag.retrieve(user_question)

    current_code = ""
    error_output = ""
    current_status = ""  # 新增：记录当前状态
    max_retries = 3

    for i in range(max_retries):
        print(f"--- 第 {i + 1} 次尝试 ---")

        # 2. 生成/修改代码
        if i == 0:
            print("🤖 AI 正在建模...")
            response = modeler.generate_code(user_question, context)
        else:
            print("🔧 AI 正在根据错误进行修复...")
            # 调用 debugger 时传入 status
            prompt = debugger.generate_debug_prompt(user_question, context, current_code, error_output, current_status)

            # 这里为了简化，直接调用 client，实际应封装在 Modeler 中支持传入 history
            from modeler import client, MODEL_NAME
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2
            ).choices[0].message.content

        current_code = extract_code(response)
        if not current_code:
            print("❌ 未能提取到代码")
            break

        # 3. 执行代码
        print("⚙️ 正在运行求解器...")
        # 接收 solver 的三个返回值
        success, output, status = solver.execute_code(current_code)
        current_status = status  # 更新状态
        print(output)  # 打印运行结果

        # 4. 结果判定
        if success:
            print("✅ 求解成功！")
            break
        else:
            print(f"❌ 求解失败，状态: {status}")
            error_output = output
            # 继续下一次循环进行 Debug

    print("🏁 流程结束")
    if not success:
        print(f"⚠️ 经过 {max_retries} 次尝试后仍未成功。最终状态: {current_status}")
        # 这里可以输出最后一次生成的代码和错误日志，方便人工排查


if __name__ == "__main__":
    main()