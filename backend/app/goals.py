from datetime import date
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field,field_validator
from .database import get_db
from .sessions import get_current_user

router=APIRouter(prefix='/api/goals',tags=['Savings goals'])


class GoalInput(BaseModel):
    name:str=Field(min_length=1,max_length=80)
    target_minor:int=Field(strict=True,ge=1,le=100_000_000_000)
    due_on:date|None=None

    @field_validator('name',mode='before')
    @classmethod
    def trim(cls,value):return value.strip() if isinstance(value,str) else value


def owned_goal(db,owner_id,goal_id):
    row=db.execute('SELECT id,name,target_minor,due_on FROM savings_goals WHERE owner_id=? AND id=?',(owner_id,goal_id)).fetchone()
    if row is None:raise HTTPException(404,'Goal not found')
    return dict(row)


def goal_progress(db,goal_id):
    return db.execute("SELECT COALESCE(SUM(CASE WHEN direction='add' THEN amount_minor ELSE -amount_minor END),0) FROM goal_entries WHERE goal_id=?",(goal_id,)).fetchone()[0]


@router.get('/')
def list_goals(db=Depends(get_db),user=Depends(get_current_user)):
    return [dict(row) for row in db.execute("""
      SELECT g.id,g.name,g.target_minor,g.due_on,COALESCE(SUM(CASE WHEN e.direction='add' THEN e.amount_minor WHEN e.direction='withdraw' THEN -e.amount_minor ELSE 0 END),0) AS tracked_minor
      FROM savings_goals g LEFT JOIN goal_entries e ON e.goal_id=g.id
      WHERE g.owner_id=? GROUP BY g.id,g.name,g.target_minor,g.due_on ORDER BY g.id DESC
    """,(user['id'],))]


@router.post('/',status_code=201)
def create_goal(data:GoalInput,db=Depends(get_db),user=Depends(get_current_user)):
    with db:
        goal_id=db.execute('INSERT INTO savings_goals(owner_id,name,target_minor,due_on) VALUES (?,?,?,?)',
                           (user['id'],data.name,data.target_minor,data.due_on.isoformat() if data.due_on else None)).lastrowid
    return owned_goal(db,user['id'],goal_id)|{'tracked_minor':0}


@router.put('/{goal_id}')
def update_goal(goal_id:int,data:GoalInput,db=Depends(get_db),user=Depends(get_current_user)):
    with db:
        result=db.execute('UPDATE savings_goals SET name=?,target_minor=?,due_on=? WHERE id=? AND owner_id=?',
                          (data.name,data.target_minor,data.due_on.isoformat() if data.due_on else None,goal_id,user['id']))
        if result.rowcount!=1:raise HTTPException(404,'Goal not found')
    return owned_goal(db,user['id'],goal_id)|{'tracked_minor':goal_progress(db,goal_id)}


@router.delete('/{goal_id}',status_code=204)
def delete_goal(goal_id:int,db=Depends(get_db),user=Depends(get_current_user)):
    with db:
        if db.execute('DELETE FROM savings_goals WHERE id=? AND owner_id=?',(goal_id,user['id'])).rowcount!=1:
            raise HTTPException(404,'Goal not found')

from typing import Literal


class EntryInput(BaseModel):
    direction:Literal['add','withdraw']
    amount_minor:int=Field(strict=True,ge=1,le=100_000_000_000)
    recorded_on:date
    note:str=Field(default='',max_length=180)


@router.get('/{goal_id}/entries')
def list_entries(goal_id:int,db=Depends(get_db),user=Depends(get_current_user)):
    owned_goal(db,user['id'],goal_id)
    return [dict(row) for row in db.execute('SELECT id,direction,amount_minor,recorded_on,note FROM goal_entries WHERE goal_id=? ORDER BY recorded_on DESC,id DESC LIMIT 100',(goal_id,))]


@router.post('/{goal_id}/entries',status_code=201)
def record_entry(goal_id:int,data:EntryInput,db=Depends(get_db),user=Depends(get_current_user)):
    with db:
        db.execute('BEGIN IMMEDIATE')
        owned_goal(db,user['id'],goal_id)
        current=goal_progress(db,goal_id)
        if data.direction=='withdraw' and data.amount_minor>current:
            raise HTTPException(409,'Withdrawal exceeds tracked contributions')
        entry_id=db.execute('INSERT INTO goal_entries(goal_id,direction,amount_minor,recorded_on,note) VALUES (?,?,?,?,?)',
                            (goal_id,data.direction,data.amount_minor,data.recorded_on.isoformat(),data.note.strip())).lastrowid
        progress=goal_progress(db,goal_id)
    return {'id':entry_id,'tracked_minor':progress}
