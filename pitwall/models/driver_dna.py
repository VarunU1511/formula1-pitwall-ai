import logging
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score

logger = logging.getLogger(__name__)

class DriverDNAModel:
    """
    Unsupervised learning matrix that identifies intrinsic driver behavior patterns
    from clustered telemetry aggregates using K-Means and dimensionality reduction (PCA).
    """
    def __init__(self, max_clusters: int = 6):
        self.max_clusters = max_clusters
        self.scaler = StandardScaler()
        self.pca = PCA(n_components=2)
        
        # We automatically select the best k based on Silhouette Scores
        self.best_k = None
        self.kmeans = None
        self.is_fitted = False
        
    def fit(self, X_train: pd.DataFrame):
        """
        Fits the unsupervised clusters against normalized driver features.
        
        Args:
           X_train: DataFrame containing raw telemetry feature columns unconditionally 
                    indexed by Driver names (so index isn't scaled).
        """
        if X_train.empty:
            raise ValueError("Empty Dataframe provided to DriverDNAModel")
            
        # 1. Scale Features to perfectly neutralize raw unit biases (e.g., m vs kph)
        X_scaled = self.scaler.fit_transform(X_train)
        
        # 2. Automatically discover the structural truth (Number of clusters 'k')
        best_score = -1.0
        best_k = 2
        
        # Determine maximum cluster size safely
        max_possible = min(self.max_clusters, len(X_train) - 1)
        if max_possible < 2:
            max_possible = 2
        
        for k in range(2, max_possible + 1):
            temp_kmeans = KMeans(n_clusters=k, random_state=42, n_init='auto')
            labels = temp_kmeans.fit_predict(X_scaled)
            score = silhouette_score(X_scaled, labels)
            
            if score > best_score:
                best_score = score
                best_k = k
                
        self.best_k = best_k
        logger.info(f"Optimal F1 Driving clusters dynamically identified at k={best_k} (Silhouette: {best_score:.3f})")
        
        # 3. Finalize the permanent model algorithm using objectively the highest scoring configuration
        self.kmeans = KMeans(n_clusters=self.best_k, random_state=42, n_init='auto')
        self.kmeans.fit(X_scaled)
        
        # 4. Fit the PCA topology explicitly for 2D frontend scatter plots
        self.pca.fit(X_scaled)
        
        self.is_fitted = True

    def get_dna_fingerprints(self, X_live: pd.DataFrame) -> pd.DataFrame:
        """
        Retrieves the clustered assignments, effectively fingerprinting the drivers
        along with the 2D PCA coordinate reductions.
        """
        if not self.is_fitted:
            raise ValueError("DriverDNAModel has not been mathematically fitted.")
            
        X_scaled = self.scaler.transform(X_live)
        
        labels = self.kmeans.predict(X_scaled)
        pca_coords = self.pca.transform(X_scaled)
        
        # Safely copy into output struct
        results = X_live.copy()
        results['Cluster_ID'] = labels
        results['PCA_X'] = pca_coords[:, 0]
        results['PCA_Y'] = pca_coords[:, 1]
        
        return results
