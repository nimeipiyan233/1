from embedder import QwenEmbedding
from chunker import DocumentChunker
from vector_store import VectorStore
from documents import FULL_TEXT
from config import DEFAULT_TOP_K

"""pip install dashscope chromadb langchain-text-splitters numpy"""

class RAGOuterBrain:

    def __init__(self):
        self.top_k = DEFAULT_TOP_K
        self.embedder = QwenEmbedding()
        self.chunker = DocumentChunker()
        self.vector_store = VectorStore(self.embedder)
        self.is_indexed = False

    def ingest(self, text: str = None):

        print("正在处理文档...")
        if text is None:
            text = FULL_TEXT
        chunks = self.chunker.chunk(text)
        print(f"文档分为 {len(chunks)} 个块")
        self.vector_store.index(chunks)
        self.is_indexed = True
        print("索引构建完成！\n")
        return chunks

    def retrieve(self, question: str, top_k: int = None) -> list:

        if not self.is_indexed:
            raise RuntimeError("请先调用ingest()构建索引")
        k = top_k or self.top_k
        return self.vector_store.search(question, top_k=k)


def main():
    brain = RAGOuterBrain()
    brain.ingest()

    print("=" * 50)
    print("组合优化问题检索系统（输入 quit 退出）")
    print("=" * 50)

    while True:
        query = input("\n请输入问题: ").strip()

        if not query:
            continue

        if query.lower() in ['quit']:
            break

        results = brain.retrieve(query)

        print("\n检索结果:")
        print("-" * 40)
        for i, text in enumerate(results, 1):
            preview = text[:200].replace('\n', ' ')
            print(f"[{i}] {preview}...")
        print("-" * 40)


if __name__ == "__main__":
    main()