from fastapi import APIRouter, Depends, HTTPException

from app.api.auth import current_user
from app.db.models import UserAccount
from app.schemas.workspace import WorkspaceResponse
from app.services.dataset_service import DatasetServiceError
from app.services.workspace_service import WorkspaceServiceError, build_workspace

router = APIRouter(prefix="/workspace", tags=["workspace"])


@router.get("", response_model=WorkspaceResponse)
def get_workspace(user: UserAccount = Depends(current_user)) -> WorkspaceResponse:
    try:
        return WorkspaceResponse(**build_workspace(user.username, user.role))
    except (DatasetServiceError, WorkspaceServiceError) as exc:
        raise HTTPException(503, "Read-only workspace data is unavailable") from exc
