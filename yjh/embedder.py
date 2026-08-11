import numpy as np
from typing import List
import dashscope
from config import DASHSCOPE_API_KEY, EMBEDDING_MODEL


class QwenEmbedding:

    def __init__(self, model: str = None):
        self.model = model or EMBEDDING_MODEL
        dashscope.api_key = DASHSCOPE_API_KEY

    def encode(self, texts: List[str]) -> np.ndarray:

        batch_size = 20
        all_embeds = []

        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            resp = dashscope.TextEmbedding.call(
                model=self.model,
                input=batch
            )

            if resp.status_code == 200:
                embeds = [item['embedding'] for item in resp.output['embeddings']]
                all_embeds.extend(embeds)
            else:
                raise RuntimeError(f"Embedding请求失败: {resp.message}")

        return np.array(all_embeds, dtype=np.float32)

    def encode_single(self, text: str) -> np.ndarray:

        return self.encode([text])[0]