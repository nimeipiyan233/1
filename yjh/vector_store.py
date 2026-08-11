from typing import List, Optional
import chromadb
from chromadb.config import Settings
from embedder import QwenEmbedding
from config import COLLECTION_NAME


class VectorStore:

    def __init__(
            self,
            embedder: QwenEmbedding,
            collection_name: str = None
    ):
        self.embedder = embedder
        self.collection_name = collection_name or COLLECTION_NAME


        self.client = chromadb.Client(
            Settings(anonymized_telemetry=False)
        )

        self.collection = self.client.get_or_create_collection(
            name=self.collection_name
        )

    def index(self, chunks: List[str], metadata: Optional[List[dict]] = None):

        if not chunks:
            print("警告: 没有文本块需要索引")
            return


        print(f"正在为 {len(chunks)} 个文本块生成向量...")
        embeddings = self.embedder.encode(chunks)


        ids = [f"chunk_{i}" for i in range(len(chunks))]


        add_kwargs = {
            "embeddings": embeddings.tolist(),
            "documents": chunks,
            "ids": ids
        }
        if metadata:
            add_kwargs["metadatas"] = metadata

        self.collection.add(**add_kwargs)
        print(f"成功索引 {len(chunks)} 个文本块")

    def search(
            self,
            query: str,
            top_k: int = 3,
            return_scores: bool = False
    ) -> List[str]:

        query_emb = self.embedder.encode([query])

        # 检索
        results = self.collection.query(
            query_embeddings=query_emb.tolist(),
            n_results=top_k
        )

        documents = results['documents'][0]

        if return_scores:
            distances = results.get('distances', [[0] * len(documents)])[0]
            # Chroma返回的是距离，转换为相似度分数
            scores = [1 - d for d in distances]
            return list(zip(documents, scores))

        return documents

    def delete_collection(self):

        self.client.delete_collection(self.collection_name)
        self.collection = self.client.create_collection(name=self.collection_name)
        print(f"已重置集合: {self.collection_name}")