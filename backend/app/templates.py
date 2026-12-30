from datetime import date
from typing import Literal
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field,field_validator
from .database import get_db
from .schemas import CATEGORIES
from .sessions import get_current_user

router=APIRouter(prefix='/api/templates',tags=['Transaction templates'])


class TemplateInput(BaseModel):
    name:str=Field(min_length=1,max_length=80)
    direction:Literal['income','expense']
    amount_minor:int=Field(strict=True,ge=1,le=100_000_000_000)
    category:str
    note:str=Field(default='',max_length=180)

    @field_validator('name','note',mode='before')
    @classmethod
    def trim(cls,value):return value.strip() if isinstance(value,str) else value

    @field_validator('category')
    @classmethod
    def known_category(cls,value):
        if value not in CATEGORIES:raise ValueError('Unknown category')
        return value


def values(data):return data.name,data.direction,data.amount_minor,data.category,data.note


def owned_template(db,owner_id,template_id):
    row=db.execute('SELECT id,name,direction,amount_minor,category,note FROM transaction_templates WHERE id=? AND owner_id=?',(template_id,owner_id)).fetchone()
    if row is None:raise HTTPException(404,'Template not found')
    return dict(row)


@router.get('/')
def list_templates(db=Depends(get_db),user=Depends(get_current_user)):
    return [dict(row) for row in db.execute('SELECT id,name,direction,amount_minor,category,note FROM transaction_templates WHERE owner_id=? ORDER BY name,id',(user['id'],))]


@router.post('/',status_code=201)
def create_template(data:TemplateInput,db=Depends(get_db),user=Depends(get_current_user)):
    with db:
        template_id=db.execute('INSERT INTO transaction_templates(owner_id,name,direction,amount_minor,category,note) VALUES (?,?,?,?,?,?)',(user['id'],*values(data))).lastrowid
    return owned_template(db,user['id'],template_id)


@router.put('/{template_id}')
def update_template(template_id:int,data:TemplateInput,db=Depends(get_db),user=Depends(get_current_user)):
    with db:
        result=db.execute('UPDATE transaction_templates SET name=?,direction=?,amount_minor=?,category=?,note=? WHERE id=? AND owner_id=?',(*values(data),template_id,user['id']))
        if result.rowcount!=1:raise HTTPException(404,'Template not found')
    return owned_template(db,user['id'],template_id)


@router.delete('/{template_id}',status_code=204)
def delete_template(template_id:int,db=Depends(get_db),user=Depends(get_current_user)):
    with db:
        if db.execute('DELETE FROM transaction_templates WHERE id=? AND owner_id=?',(template_id,user['id'])).rowcount!=1:
            raise HTTPException(404,'Template not found')

class TemplateApplication(BaseModel):
    occurred_on:date


@router.post('/{template_id}/apply')
def apply_template(template_id:int,data:TemplateApplication,db=Depends(get_db),user=Depends(get_current_user)):
    day=data.occurred_on.isoformat()
    with db:
        db.execute('BEGIN IMMEDIATE')
        template=owned_template(db,user['id'],template_id)
        previous=db.execute("""
            SELECT a.transaction_id FROM template_applications a JOIN account_transactions t ON t.id=a.transaction_id
            WHERE a.template_id=? AND a.occurred_on=? AND t.owner_id=?
        """,(template_id,day,user['id'])).fetchone()
        if previous:return {'transaction_id':previous['transaction_id'],'created':False}
        transaction_id=db.execute('INSERT INTO account_transactions(owner_id,direction,amount_minor,category,occurred_on,note) VALUES (?,?,?,?,?,?)',
            (user['id'],template['direction'],template['amount_minor'],template['category'],day,template['note'])).lastrowid
        db.execute('INSERT INTO template_applications(template_id,occurred_on,transaction_id) VALUES (?,?,?)',(template_id,day,transaction_id))
    return {'transaction_id':transaction_id,'created':True}
