# rag_engine.py
import json


class RAGEngine:
    def __init__(self, db_path='database.json'):
        self.db_path = db_path
        # 这里可以加载更复杂的向量数据库，为了不使用额外包，我们直接加载json
        with open(self.db_path, 'r', encoding='utf-8') as f:
            self.knowledge_base = json.load(f)

    def retrieve(self, user_question):
        """
        简单的检索逻辑：
        这里只是一个示例，实际RAG应该计算问题与知识库中条目的相似度。
        为了演示，我们暂时返回知识库中的第一个条目，或者根据关键词简单筛选。
        """
        # 简单逻辑：直接返回所有知识，让大模型自己去判断哪部分有用（或者你可以写简单的关键词匹配）
        # 更好的做法是：遍历 knowledge_base，看 user_question 是否包含 problem_name 关键词
        relevant_knowledge = []
        for item in self.knowledge_base:
            if item['problem_name'] in user_question or item['problem_type'] in user_question:
                relevant_knowledge.append(item)

        # 如果没有匹配到，返回全部作为上下文（或者返回一个通用的提示）
        if not relevant_knowledge:
            return self.knowledge_base

        return relevant_knowledge