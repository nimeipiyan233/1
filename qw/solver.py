# solver.py
import subprocess
import sys
import tempfile
import os
import re  # 新增：用于正则匹配


class Solver:
    def execute_code(self, code_str):
        """
        使用子进程执行代码，确保安全并捕获输出
        返回: (success: bool, output: str, status: str)
        """
        tmp_file_path = None
        try:
            # 1. 创建临时文件并写入代码
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as tmp_file:
                tmp_file.write(code_str)
                tmp_file_path = tmp_file.name

            # 2. 使用 subprocess 运行该脚本
            result = subprocess.run(
                [sys.executable, tmp_file_path],
                capture_output=True,
                text=True,
                timeout=300,
                encoding='utf-8'
            )

            # 合并 stdout 和 stderr
            output = result.stdout + "\n" + result.stderr

            # --- 核心改动开始 ---
            # 检查返回码，0 表示 Python 脚本本身没有崩溃
            if result.returncode == 0:
                # 脚本运行成功，现在检查 OR-Tools 的求解状态
                # 我们约定 AI 生成的代码中，最后一行打印求解状态，例如: print(f"Solver Status: {status}")
                status_match = re.search(r"Solver Status: (\w+)", output)
                if status_match:
                    status = status_match.group(1)
                    if status == "OPTIMAL" or status == "FEASIBLE":
                        return True, output, status  # 找到解，成功
                    else:
                        # 求解器运行了，但没找到解 (INFEASIBLE, UNBOUNDED, etc.)
                        return False, output, status
                else:
                    # 没找到状态码，可能是 AI 忘了打印，姑且认为成功
                    return True, output, "UNKNOWN_STATUS"
            else:
                # Python 脚本崩溃了 (SyntaxError, RuntimeError, etc.)
                return False, output, "RUNTIME_ERROR"
            # --- 核心改动结束 ---

        except subprocess.TimeoutExpired:
            return False, "Error: Code execution timed out.", "TIMEOUT"
        except Exception as e:
            return False, str(e), "SYSTEM_ERROR"
        finally:
            # 4. 无论成功与否，最后手动清理临时文件
            if tmp_file_path and os.path.exists(tmp_file_path):
                try:
                    os.remove(tmp_file_path)
                except OSError:
                    pass