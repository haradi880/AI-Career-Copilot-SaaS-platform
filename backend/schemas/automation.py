from pydantic import BaseModel

from schemas.common import Timestamped


class BrowserRunRequest(BaseModel):
    workflow_type: str = "job_discovery"
    start_url: str
    instructions: str


class ApprovalRequestCreate(BaseModel):
    action_type: str
    payload_json: dict


class ApprovalResponse(Timestamped):
    action_type: str
    payload_json: dict
    status: str


class WorkflowRunResponse(Timestamped):
    workflow_type: str
    status: str
    state_json: dict

