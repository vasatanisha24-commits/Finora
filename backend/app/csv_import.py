"""Parse a bounded Finora CSV into validated ledger input, without writing data."""
import csv
import hashlib
import io
import json
import re
from pydantic import ValidationError
from .schemas import TransactionInput

HEADERS=('date','direction','category','amount_inr','note')
MAX_ROWS=200
MAX_BYTES=128*1024


class ImportErrorDetail(ValueError):
    pass


def parse_csv(text):
    try:
        valid=isinstance(text,str) and len(text.encode('utf-8'))<=MAX_BYTES
    except UnicodeEncodeError:
        valid=False
    if not valid:raise ImportErrorDetail('CSV must be UTF-8 text of at most 128 KiB')
    reader=csv.reader(io.StringIO(text.removeprefix('\ufeff'),newline=''),strict=True)
    rows=[]
    try:
        if tuple(next(reader,[]))!=HEADERS:
            raise ImportErrorDetail('Expected columns: '+','.join(HEADERS))
        for line,values in enumerate(reader,2):
            if len(rows)>=MAX_ROWS:raise ImportErrorDetail('At most 200 transactions per import')
            if len(values)!=len(HEADERS):raise ImportErrorDetail(f'Record {line}: expected five columns')
            day,direction,category,amount,note=values
            if not re.fullmatch(r'[0-9]{1,10}(?:\.[0-9]{1,2})?',amount):
                raise ImportErrorDetail(f'Record {line}: amount must be a positive INR decimal with at most two fractional digits')
            whole,_,fraction=amount.partition('.')
            minor=int(whole)*100+int(fraction.ljust(2,'0'))
            if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}',day):
                raise ImportErrorDetail(f'Record {line}: date must be YYYY-MM-DD')
            try:
                row=TransactionInput(direction=direction,amount_minor=minor,category=category,occurred_on=day,note=note)
            except ValidationError as exc:
                field=exc.errors()[0]['loc'][0]
                raise ImportErrorDetail(f'Record {line}: invalid {field}') from None
            rows.append(row)
    except csv.Error:
        raise ImportErrorDetail('Malformed CSV quoting') from None
    if not rows:raise ImportErrorDetail('CSV contains no transactions')
    return rows


def digest_rows(rows):
    body=json.dumps([row.model_dump(mode='json') for row in rows],sort_keys=True,separators=(',',':'),ensure_ascii=False)
    return hashlib.sha256(body.encode('utf-8')).hexdigest()
