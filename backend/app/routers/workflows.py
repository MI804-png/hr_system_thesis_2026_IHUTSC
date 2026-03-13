from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
import json
from .. import models, schemas, crud
from .deps import get_db, get_current_user, require_permission

router = APIRouter(
    prefix="/workflows",
    tags=["Workflow Automation"],
)


@router.get("", response_model=List[schemas.WorkflowOut])
def list_workflows(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """List all workflow automation rules"""
    return crud.list_all(db, models.Workflow)


@router.post("", response_model=schemas.WorkflowOut, dependencies=[Depends(require_permission("workflows.edit"))])
def create_workflow(
    payload: schemas.WorkflowBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Create a new workflow automation rule"""
    data = payload.model_dump()
    data["created_by"] = user.email
    return crud.create_item(db, models.Workflow, data)


@router.patch("/{workflow_id}", dependencies=[Depends(require_permission("workflows.edit"))])
def update_workflow(
    workflow_id: int,
    is_active: bool,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Activate or deactivate a workflow"""
    workflow = db.query(models.Workflow).filter(models.Workflow.id == workflow_id).first()
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    workflow.is_active = is_active
    db.commit()
    db.refresh(workflow)
    return {"message": f"Workflow {'activated' if is_active else 'deactivated'}", "workflow": workflow}


@router.get("/executions", response_model=List[schemas.WorkflowExecutionOut])
def list_workflow_executions(
    limit: int = 100,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """List recent workflow executions"""
    return db.query(models.WorkflowExecution).order_by(models.WorkflowExecution.executed_at.desc()).limit(limit).all()


def execute_workflow(workflow: models.Workflow, entity_type: str, entity_id: int, db: Session):
    """Execute a workflow based on trigger"""
    try:
        # Parse trigger condition
        if workflow.trigger_condition:
            condition = json.loads(workflow.trigger_condition)
            # TODO: Evaluate condition against entity
        
        # Parse and execute actions
        if workflow.actions:
            actions = json.loads(workflow.actions)
            for action in actions:
                action_type = action.get("type")
                
                if action_type == "auto_approve":
                    # Auto-approve logic
                    pass
                elif action_type == "send_notification":
                    # Send notification
                    pass
                elif action_type == "send_email":
                    # Send email
                    pass
                elif action_type == "escalate":
                    # Escalate to manager
                    pass
        
        # Log execution
        execution = models.WorkflowExecution(
            workflow_id=workflow.id,
            entity_type=entity_type,
            entity_id=entity_id,
            status="completed",
            result=json.dumps({"success": True})
        )
        db.add(execution)
        db.commit()
        
    except Exception as e:
        # Log failure
        execution = models.WorkflowExecution(
            workflow_id=workflow.id,
            entity_type=entity_type,
            entity_id=entity_id,
            status="failed",
            result=json.dumps({"error": str(e)})
        )
        db.add(execution)
        db.commit()
