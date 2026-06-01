from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.deps import AuthContext, get_current_context
from agents.browser_agent import BrowserAgent
from agents.linkedin_agent import LinkedInAgent
from database.session import get_db
from models.domain import ApprovalRequest, SearchHistory, WorkflowRun
from schemas.automation import ApprovalRequestCreate, ApprovalResponse, BrowserRunRequest, WorkflowRunResponse
from schemas.intelligence import ApprovalCenterItem, LinkedInDMRequest, LinkedInDMWorkflowResponse, LinkedInSearchRequest, LinkedInSearchResponse

router = APIRouter()


@router.post("/runs", response_model=WorkflowRunResponse)
def create_run(
    payload: BrowserRunRequest,
    ctx: AuthContext = Depends(get_current_context),
    db: Session = Depends(get_db),
):
    run = WorkflowRun(
        organization_id=ctx.organization_id,
        user_id=ctx.user.id,
        workflow_type=payload.workflow_type,
        status="queued",
        state_json=payload.model_dump(),
    )
    db.add(run)
    db.commit()
    db.refresh(run)
    return run


@router.post("/approvals", response_model=ApprovalResponse)
def create_approval(
    payload: ApprovalRequestCreate,
    ctx: AuthContext = Depends(get_current_context),
    db: Session = Depends(get_db),
):
    approval = ApprovalRequest(organization_id=ctx.organization_id, user_id=ctx.user.id, **payload.model_dump())
    db.add(approval)
    db.commit()
    db.refresh(approval)
    return approval


@router.get("/search-history")
def search_history(ctx: AuthContext = Depends(get_current_context), db: Session = Depends(get_db)):
    return list(
        db.scalars(
            select(SearchHistory)
            .where(SearchHistory.organization_id == ctx.organization_id, SearchHistory.deleted_at.is_(None))
            .order_by(SearchHistory.created_at.desc())
            .limit(100)
        )
    )


@router.delete("/search-history")
def clear_search_history(ctx: AuthContext = Depends(get_current_context), db: Session = Depends(get_db)):
    from datetime import datetime

    items = list(
        db.scalars(select(SearchHistory).where(SearchHistory.organization_id == ctx.organization_id, SearchHistory.deleted_at.is_(None)))
    )
    now = datetime.utcnow()
    for item in items:
        item.deleted_at = now
    db.commit()
    return {"affected": len(items)}


@router.get("/approvals", response_model=list[ApprovalCenterItem])
def list_approvals(ctx: AuthContext = Depends(get_current_context), db: Session = Depends(get_db)):
    approvals = db.scalars(
        select(ApprovalRequest)
        .where(ApprovalRequest.organization_id == ctx.organization_id, ApprovalRequest.deleted_at.is_(None))
        .order_by(ApprovalRequest.created_at.desc())
    )
    return [
        ApprovalCenterItem(
            id=item.id,
            action_type=item.action_type,
            status=item.status.value,
            payload_json=item.payload_json,
            created_at=item.created_at.isoformat(),
        )
        for item in approvals
    ]


@router.post("/approvals/{approval_id}/{decision}", response_model=ApprovalResponse)
def decide_approval(
    approval_id: str,
    decision: str,
    ctx: AuthContext = Depends(get_current_context),
    db: Session = Depends(get_db),
):
    if decision not in {"approve", "reject"}:
        raise HTTPException(status_code=400, detail="Decision must be approve or reject")
    approval = db.scalar(
        select(ApprovalRequest).where(
            ApprovalRequest.id == approval_id,
            ApprovalRequest.organization_id == ctx.organization_id,
            ApprovalRequest.deleted_at.is_(None),
        )
    )
    if not approval:
        raise HTTPException(status_code=404, detail="Approval not found")
    approval.status = "approved" if decision == "approve" else "rejected"
    db.commit()
    db.refresh(approval)
    return approval


@router.post("/linkedin/search", response_model=LinkedInSearchResponse)
async def linkedin_search(
    payload: LinkedInSearchRequest,
    ctx: AuthContext = Depends(get_current_context),
    db: Session = Depends(get_db),
):
    result = await LinkedInAgent(db, ctx.organization_id, ctx.user.id).search_jobs(
        payload.keywords, payload.location, payload.limit
    )
    return LinkedInSearchResponse(**result)


@router.post("/linkedin/connection-dms", response_model=LinkedInDMWorkflowResponse)
async def linkedin_connection_dms(
    payload: LinkedInDMRequest,
    ctx: AuthContext = Depends(get_current_context),
    db: Session = Depends(get_db),
):
    result = await LinkedInAgent(db, ctx.organization_id, ctx.user.id).prepare_connection_dm_approvals(
        payload.limit, payload.message_template
    )
    return LinkedInDMWorkflowResponse(**result)


@router.post("/browser-check")
async def browser_check(ctx: AuthContext = Depends(get_current_context)):
    result = await BrowserAgent().inspect_page("https://example.com", f"browser-check-{ctx.user.id}.png")
    return {"ok": True, "title": result["title"], "screenshot_path": result["screenshot_path"]}
