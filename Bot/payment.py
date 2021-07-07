import requests
import uuid
import json
import datetime
import time
from configReader import QIWI_SECRET_KEY

def create_invoice(tgid, amount, comment):
    response = requests.put(f"https://api.qiwi.com/partner/bill/v1/bills/{uuid.uuid4()}", 
        headers={
            "Authorization": f"Bearer {QIWI_SECRET_KEY}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        },
        data=json.dumps({
            "amount": {
                "value": f"{amount}", #Денежная сумма
                "currency": "RUB",  #Валюта (только рубли или тенге)
            },
            "comment": f"Оплата за проект: {comment}", #Коммент
            "expirationDateTime": str((datetime.datetime.now() + datetime.timedelta(hours=1)).strftime(f'%Y-%m-%dT%H:%M:%S+00:00')),  
            "customer": {
                "account": f"{tgid}" # что-то идентифицируешее вашего пользователя, к примеру tgID
            }
        })
    )
    return json.loads(response.text)

def get_info_invoice(ids):
    response = requests.get(f"https://api.qiwi.com/partner/bill/v1/bills/{ids}", 
        headers={
            "Authorization": f"Bearer {QIWI_SECRET_KEY}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
    )
    return json.loads(response.text)