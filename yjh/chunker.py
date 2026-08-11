from typing import List
from langchain_text_splitters import (
    MarkdownHeaderTextSplitter,
    RecursiveCharacterTextSplitter
)
from config import CHUNK_SIZE, CHUNK_OVERLAP


class DocumentChunker:

    def __init__(
            self,
            chunk_size: int = None,
            chunk_overlap: int = None
    ):
        self.chunk_size = chunk_size or CHUNK_SIZE
        self.chunk_overlap = chunk_overlap or CHUNK_OVERLAP

        # Markdown标题分割器
        self.headers_to_split = [
            ("#", "h1"),
            ("##", "h2"),
            ("###", "h3"),
        ]

        # 递归文本分割器（兜底）
        self.recursive_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            separators=["\n\n", "\n", "。", ".", " ", ""]
        )

    def chunk(self, text: str) -> List[str]:

        md_splitter = MarkdownHeaderTextSplitter(
            headers_to_split_on=self.headers_to_split
        )
        md_chunks = md_splitter.split_text(text)

        final_chunks = []
        for doc in md_chunks:
            content = doc.page_content.strip()
            if not content:
                continue

            if len(content) > self.chunk_size:
                sub_chunks = self.recursive_splitter.split_text(content)
                final_chunks.extend(sub_chunks)
            else:
                final_chunks.append(content)

        return final_chunks

    def chunk_batch(self, texts: List[str]) -> List[str]:
        all_chunks = []
        for text in texts:
            all_chunks.extend(self.chunk(text))
        return all_chunks