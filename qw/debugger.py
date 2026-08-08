# debugger.py
import re

class Debugger:
    def _analyze_error_log(self, error_log, status):
        """
        内部方法：分析原始错误日志，提取关键信息
        新增参数: status (来自 solver 的求解状态)
        """
        print("\n--- 🔬 正在分析原始错误日志... ---")
        analysis_report = []

        # --- 核心改动开始：根据状态码进行智能诊断 ---
        if status == "RUNTIME_ERROR":
            analysis_report.append("🔴 检测到 Python 运行时错误 (Runtime Error)。")
            analysis_report.append(" - **原因**: 代码存在语法错误或运行时异常（如索引越界、变量未定义）。")
            analysis_report.append(" - **建议**: 检查 Traceback 信息，修复代码语法和逻辑。")

            # 尝试提取最后一行的错误类型和描述
            lines = error_log.strip().split('\n')
            last_line = lines[-1] if lines else ""
            if last_line:
                analysis_report.append(f" - **错误摘要**: {last_line}")

        elif status == "INFEASIBLE":
            analysis_report.append("🟡 检测到求解器返回状态：**INFEASIBLE (无可行解)**。")
            analysis_report.append(" - **原因**: 约束条件之间存在冲突，导致没有满足所有条件的解。")
            analysis_report.append(
                " - **建议**: 检查是否有过于严格的约束，例如时间窗冲突、容量不足等。可以尝试松弛约束或检查数据。")

        elif status == "UNBOUNDED":
            analysis_report.append("🟡 检测到求解器返回状态：**UNBOUNDED (无界)**。")
            analysis_report.append(" - **原因**: 目标函数可以无限优化，通常是因为缺少必要的约束。")
            analysis_report.append(" - **建议**: 检查是否漏掉了变量的上下界约束或流量平衡约束。")

        elif status == "TIMEOUT":
            analysis_report.append("🟠 检测到执行超时 (Timeout)。")
            analysis_report.append(" - **原因**: 问题规模过大或搜索空间太复杂，在限定时间内无法找到解。")
            analysis_report.append(" - **建议**: 尝试增加求解器的时间限制，或简化模型，或接受一个次优解。")

        else:
            # 兜底情况，处理未知状态或 OPTIMAL/FEASIBLE 但输出包含错误的情况
            analysis_report.append(f"❓ 未识别到特定错误类型 (Status: {status})，将原始日志作为上下文。")
            analysis_report.append(f" - **原始日志**: {error_log[:200]}...")

        # --- 核心改动结束 ---

        final_report = "\n".join(analysis_report)
        print(final_report)
        print("--- 日志分析结束 ---\n")
        return final_report

    def generate_debug_prompt(self, original_question, context_data, old_code, error_log, status):
        # 1. 先分析日志，并打印报告 (传入 status)
        error_analysis = self._analyze_error_log(error_log, status)

        # 2. 将分析报告整合进给 AI 的 Prompt 中
        prompt = f"""
你是一个资深的运筹学算法工程师。你之前编写的 OR-Tools 代码执行失败了。

【原始需求】：
{original_question}

【失败的代码】：
{old_code}

【系统诊断报告】：
{error_analysis}

【原始运行反馈】：
{error_log}

【任务】：
请不要直接输出代码！你必须严格按照以下步骤进行思考和修复：
1. **错误定位**：结合【系统诊断报告】和【原始运行反馈】，精确定位是哪一行或哪个逻辑导致了失败。
2. **根因分析**：结合运筹学知识，解释为什么会发生这个错误（是约束冲突、索引转换错误，还是目标函数写反？）。
3. **修复策略**：简述你打算如何修改代码来解决这个问题。
4. **输出新代码**：在分析完成后，使用 ```python 代码块输出修复后的完整代码。
"""
        return prompt