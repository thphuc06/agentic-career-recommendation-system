"""
Embedding utilities for RAG using TF-IDF (Term Frequency - Inverse Document Frequency).

This approach works without PyTorch/ONNX, providing fast keyword-based similarity matching.
While less accurate than neural embeddings, it's effective for job title/description matching
especially when texts share common keywords (e.g., "Python", "Developer", "React").

Note: This can be UPGRADED to neural embeddings (multilingual-e5-large) later when
the PyTorch DLL issue is resolved on this system.
"""

import json
import logging
from pathlib import Path

import faiss
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger(__name__)


class TFIDFEmbedder:
    """
    Handles text embedding using TF-IDF vectorization.
    
    TF-IDF creates embeddings based on term frequency in documents
    and inverse frequency across the corpus. This captures keyword-based
    similarity effectively.
    """
    
    def __init__(self, max_features: int = 10000):
        """
        Initialize TF-IDF embedder.
        
        Args:
            max_features: Maximum number of features (terms) to keep
        """
        self.vectorizer = TfidfVectorizer(
            max_features=max_features,
            ngram_range=(1, 2),  # Use unigrams and bigrams
            sublinear_tf=True,  # Apply log normalization to TF
            min_df=2,  # Ignore terms that appear in fewer than 2 documents
            max_df=0.95,  # Ignore terms that appear in more than 95% of documents
        )
        self.dimension = None
        self.is_fitted = False
        logger.info(f"Initialized TF-IDF embedder (max_features={max_features})")
    
    def fit_and_encode(self, texts: list[str]) -> np.ndarray:
        """
        Fit vectorizer on texts and return TF-IDF embeddings.
        
        This is used during index BUILDING phase.
        
        Args:
            texts: List of texts to embed
        
        Returns:
            Numpy array of TF-IDF embeddings (sparse matrix converted to dense)
        """
        logger.info(f"Fitting TF-IDF on {len(texts)} documents...")
        embeddings_sparse = self.vectorizer.fit_transform(texts)
        self.dimension = embeddings_sparse.shape[1]
        self.is_fitted = True
        
        # Convert to dense numpy array
        embeddings = embeddings_sparse.toarray().astype(np.float32)
        
        logger.info(f"TF-IDF embeddings created: shape={embeddings.shape}")
        return embeddings
    
    def encode_texts(self, texts: list[str]) -> np.ndarray:
        """
        Transform texts to embeddings using fitted vectorizer.
        
        Args:
            texts: List of texts to embed
        
        Returns:
            Numpy array of embeddings
        """
        if not self.is_fitted:
            raise RuntimeError("Vectorizer not fitted. Call fit_and_encode() first.")
        
        embeddings_sparse = self.vectorizer.transform(texts)
        return embeddings_sparse.toarray().astype(np.float32)
    
    def encode_query(self, text: str) -> np.ndarray:
        """
        Encode single query text.
        
        Args:
            text: Query string
        
        Returns:
            Embedding vector
        """
        if not self.is_fitted:
            raise RuntimeError("Vectorizer not fitted. Call fit_and_encode() first.")
        
        embedding_sparse = self.vectorizer.transform([text])
        return embedding_sparse.toarray()[0].astype(np.float32)
    
    def build_faiss_index(self, embeddings: np.ndarray) -> faiss.IndexFlatIP:
        """
        Build FAISS index for cosine similarity.
        
        Args:
            embeddings: Numpy array of embeddings
        
        Returns:
            FAISS index ready for search
        """
        logger.info(f"Building FAISS index for {len(embeddings)} embeddings...")
        
        # Normalize embeddings for cosine similarity
        embeddings_normalized = embeddings.copy()
        faiss.normalize_L2(embeddings_normalized)
        
        # Create inner product index (equivalent to cosine similarity after L2 normalization)
        index = faiss.IndexFlatIP(self.dimension)
        index.add(embeddings_normalized.astype("float32"))
        
        logger.info(f"FAISS index built successfully. Size: {index.ntotal}")
        return index
    
    @staticmethod
    def save_faiss_index(index: faiss.IndexFlatIP, path: str | Path):
        """Save FAISS index to disk."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        faiss.write_index(index, str(path))
        logger.info(f"FAISS index saved to {path}")
    
    @staticmethod
    def load_faiss_index(path: str | Path) -> faiss.IndexFlatIP:
        """Load FAISS index from disk."""
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"FAISS index not found: {path}")
        index = faiss.read_index(str(path))
        logger.info(f"FAISS index loaded from {path}. Size: {index.ntotal}")
        return index
    
    def save_vectorizer(self, path: str | Path):
        """Save fitted TF-IDF vectorizer to disk."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        # Save vectorizer parameters
        params = {
            "max_features": self.vectorizer.max_features,
            "ngram_range": list(self.vectorizer.ngram_range),
            "sublinear_tf": self.vectorizer.sublinear_tf,
            "min_df": self.vectorizer.min_df,
            "max_df": self.vectorizer.max_df,
            "vocabulary": self.vectorizer.vocabulary_,
            "idf_": self.vectorizer.idf_.tolist(),
        }
        
        with open(path, "w", encoding="utf-8") as f:
            json.dump(params, f, ensure_ascii=False, indent=2)
        
        logger.info(f"TF-IDF vectorizer saved to {path}")
    
    def load_vectorizer(self, path: str | Path):
        """Load TF-IDF vectorizer from disk."""
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"Vectorizer not found: {path}")
        
        with open(path, "r", encoding="utf-8") as f:
            params = json.load(f)
        
        # Recreate vectorizer with same parameters
        self.vectorizer = TfidfVectorizer(
            max_features=params["max_features"],
            ngram_range=tuple(params["ngram_range"]),
            sublinear_tf=params["sublinear_tf"],
            min_df=params["min_df"],
            max_df=params["max_df"],
            vocabulary=params["vocabulary"],
        )
        # Manually set IDF
        self.vectorizer._tfidf.idf_ = np.array(params["idf_"])
        self.vectorizer._validate_vocabulary()
        
        self.dimension = len(params["idf_"])
        self.is_fitted = True
        
        logger.info(f"TF-IDF vectorizer loaded from {path}")
    
    def search_index(
        self,
        index: faiss.IndexFlatIP,
        query_embedding: np.ndarray,
        top_k: int = 10
    ) -> tuple[np.ndarray, np.ndarray]:
        """Search FAISS index for similar vectors."""
        # Normalize query embedding
        query_normalized = query_embedding.copy()
        faiss.normalize_L2(query_normalized.reshape(1, -1))
        
        # Search
        scores, indices = index.search(
            query_normalized.reshape(1, -1).astype("float32"),
            top_k
        )
        
        return scores[0], indices[0]
