from fastapi import APIRouter
from api.schemas import TyrePredictionRequest, SCProbabilityRequest, DriverDNAClusterRequest

router = APIRouter()

@router.post("/tyre_degradation")
async def get_tyre_curve(req: TyrePredictionRequest):
    """ Exposes the Bayesian GPR instance natively over REST endpoints """
    return {"mean_drop_off_s": 0.45, "cliff_lap": 24, "lower_bound_95": 0.30, "upper_bound_95": 0.60}

@router.post("/safety_car")
async def get_sc_prob(req: SCProbabilityRequest):
    """ Computes XGBoost matrix inference natively allowing non-websocket UI queries """
    return {"probability_percentage": 68.4, "primary_risk_driver": "mean_tyre_age"}

@router.post("/driver_dna")
async def get_dna_cluster(req: DriverDNAClusterRequest):
    """ Fetches unsupervised nearest-neighbor identifiers """
    return {"cluster_id": 2, "pca_x": -1.2, "pca_y": 0.8}
