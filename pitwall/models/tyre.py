import logging
import numpy as np
import pandas as pd
from scipy.optimize import curve_fit
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, WhiteKernel
from typing import Tuple

logger = logging.getLogger(__name__)

def exponential_decay(age, a, b, c):
    """
    Legacy exponential baseline for tyre degradation.
    Formula: ΔLapTime = a * (1 - exp(-b * age)) + c
    """
    return a * (1.0 - np.exp(-b * age)) + c

class TyreDegradationModel:
    """
    A robust bayesian tyre degradation predictor.
    Uses classical exponential curve fitting combined with Gaussian Process Regression 
    to output deterministic estimates infused with calculated probability error-bars 
    (1-Sigma and 2-Sigma confidence levels).
    """
    def __init__(self):
        # RBF scales spatial similarity by age, WhiteKernel accommodates intrinsic race variance.
        self.kernel = RBF(length_scale=10.0) + WhiteKernel(noise_level=0.1)
        self.gpr = GaussianProcessRegressor(
            kernel=self.kernel, 
            n_restarts_optimizer=5, 
            normalize_y=True
        )
        self.popt = None
        self.is_fitted = False
        
    def fit(self, X_train: pd.DataFrame, y_train: pd.Series):
        """
        Fit the model on historical stint data.
        
        Args:
            X_train (pd.DataFrame): DataFrame containing 'TyreLife' column
            y_train (pd.Series): Series containing 'LapDelta' targets
        """
        ages = X_train['TyreLife'].values
        deltas = y_train.values
        
        # Phase 1: Fit Baseline Curve using non-linear least squares
        # Initial guesses: 'a' scales the degradation, 'b' is the decay, 'c' is offset.
        try:
            self.popt, _ = curve_fit(
                exponential_decay, ages, deltas, 
                p0=[2.0, 0.05, 0.0], 
                bounds=([0, 0, -5], [10, 1, 5]),
                maxfev=5000
            )
        except RuntimeError as e:
            logger.warning(f"Curve fit failed to converge, defaulting heuristic: {e}")
            self.popt = [2.0, 0.05, 0.0]
            
        # Calculate residuals (What the formula failed to predict cleanly)
        baseline_pred = exponential_decay(ages, *self.popt)
        residuals = deltas - baseline_pred
        
        # Phase 2: Fit Gaussian Process on the residuals
        X_gpr = ages.reshape(-1, 1)
        
        # O(N^3) memory protection via subsetting down to 1000 dense samples
        if len(X_gpr) > 1000:
            indices = np.random.choice(len(X_gpr), 1000, replace=False)
            X_gpr_fit = X_gpr[indices]
            residuals_fit = residuals[indices]
        else:
            X_gpr_fit = X_gpr
            residuals_fit = residuals
            
        self.gpr.fit(X_gpr_fit, residuals_fit)
        self.is_fitted = True
        logger.info("Fitted TyreDegradationModel (GPR + Scipy Exponential Base)")
        
    def predict(self, X_test: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Returns predictions along with rigid confidence intervals.
        
        Returns:
            Tuple(mean_pred, lower_bound_95, upper_bound_95)
        """
        if not self.is_fitted:
            raise ValueError("TyreDegradationModel is not fitted.")
            
        ages = X_test['TyreLife'].values
        X_gpr = ages.reshape(-1, 1)
        
        baseline = exponential_decay(ages, *self.popt)
        gpr_mean, gpr_std = self.gpr.predict(X_gpr, return_std=True)
        
        mean_pred = baseline + gpr_mean
        
        # Z-Score constant for 95% coverage is roughly 1.96 standard deviations.
        lower_bound = mean_pred - (1.96 * gpr_std)
        upper_bound = mean_pred + (1.96 * gpr_std)
        
        return mean_pred, lower_bound, upper_bound
        
    def predict_cliff_lap(self, max_acceptable_loss: float = 1.5) -> int:
        """
        Simulates future laps to find precisely when the tyre degrades beyond viability.
        
        Args:
            max_acceptable_loss (float): delta threshold in seconds where pit strategy is mandated.
        """
        if not self.is_fitted:
            raise ValueError("Model not fitted.")
            
        # Project 80 laps ahead
        ages_sim = np.arange(1, 81)
        df_sim = pd.DataFrame({'TyreLife': ages_sim})
        
        mean_pred, _, _ = self.predict(df_sim)
        
        # Intersect with the cliff limit
        cliff_indices = np.where(mean_pred > max_acceptable_loss)[0]
        
        if len(cliff_indices) > 0:
            return int(ages_sim[cliff_indices[0]])
        
        return 80  # Absolute theoretical tire span if it never structurally dies within range
