import logging
import numpy as np
import pandas as pd
import xgboost as xgb
import shap
from sklearn.calibration import CalibratedClassifierCV

logger = logging.getLogger(__name__)

class SafetyCarModel:
    """
    Predicts the probability of a safety car (SC) or VSC deployment occurring 
    within the target future laps using an XGBClassifier with SHAP arrays.
    """
    def __init__(self):
        # XGBoost explicitly supports isolated weighting parameters for heavy imbalances
        self.base_model = xgb.XGBClassifier(
            max_depth=4,
            learning_rate=0.05,
            n_estimators=200,
            objective="binary:logistic",
            eval_metric="aucpr",
            random_state=42
        )
        self.calibrated_model = None
        self.explainer = None
        self.is_fitted = False
        
    def fit(self, X_train: pd.DataFrame, y_train: pd.Series):
        """
        Fits the XGBoost Classifier onto binary encoded temporal datasets.
        """
        # Calculate isolated negative/positive scalar limits resolving the ~15% crash probability
        neg_count = (y_train == 0).sum()
        pos_count = (y_train == 1).sum()
        scale_weight = float(neg_count) / max(pos_count, 1)
        
        self.base_model.set_params(scale_pos_weight=scale_weight)
        
        # Cross Validation forces the raw probabilities to precisely shadow the mathematical output
        self.calibrated_model = CalibratedClassifierCV(
            estimator=self.base_model,
            method='isotonic',
            cv=4
        )
        
        self.calibrated_model.fit(X_train, y_train)
        
        # Re-initialize basic structural gradients primarily for SHAP
        self.base_model.fit(X_train, y_train)
        
        # The SHAP explainer generates granular LLM input structures
        self.explainer = shap.TreeExplainer(self.base_model)
        
        self.is_fitted = True
        logger.info("SafetyCarModel successfully integrated and fitted via XGBoost.")

    def predict_probability(self, X_live: pd.DataFrame) -> np.ndarray:
        """
        Returns calibrated absolute probability scalars (0.00 to 1.00) of deployment.
        """
        if not self.is_fitted:
            raise ValueError("SafetyCarModel is incomplete.")
            
        return self.calibrated_model.predict_proba(X_live)[:, 1]

    def explain_prediction(self, X_live: pd.DataFrame) -> dict:
        """
        Extracts native algorithm impact vectors resolving logical paths for Chatbot parsing.
        """
        if not self.is_fitted:
            raise ValueError("Model requires fitting to assign SHAP vectors.")
            
        shap_values = self.explainer.shap_values(X_live)
        
        feature_names = X_live.columns
        explanations = []
        
        # Assess single active temporal slice against history 
        last_lap_shap = shap_values[-1] if len(shap_values.shape) > 1 else shap_values
        
        sorted_indices = np.argsort(np.abs(last_lap_shap))[::-1]
        
        for idx in sorted_indices[:3]: 
            val = last_lap_shap[idx]
            feat = feature_names[idx]
            direction = "surging" if val > 0 else "suppressing"
            explanations.append({
                "feature": feat,
                "impact": direction,
                "shap_magnitude": float(val)
            })
            
        return {"primary_risk_drivers": explanations}
