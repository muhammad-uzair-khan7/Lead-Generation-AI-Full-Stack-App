#Libraries import
from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv
load_dotenv(".env")

#Chatbot creation
#Calendar update

#Booking calls
import requests
from pyairtable import Api
from pydantic import BaseModel
import datetime as dt
from fastapi import HTTPException, FastAPI
api = Api(os.getenv("airtbale_token"))
BASE_ID = os.getenv('base_id')
BookingTable = api.table(BASE_ID, table_name="Bookings")

class ScheduleBooking(BaseModel):
    FirstName: str
    LastName: str
    PhoneNumber: int
    Email: str
    Service: str
    Budget: int
    CallBookingTime: dt.datetime
    Attachment: str | None = None
    Website: str | None = None

app = FastAPI()

app.post("/schedule-booking")
def ScheduleBooking(request: ScheduleBooking):
    if request.Budget < 10000:
        raise HTTPException(405, "We can't move on with this budget")
    new_record = {"FirstName" : request.FirstName, "LastName": request.LastName, "PhoneNumber": request.PhoneNumber,"Email": request.Email, "Service": request.Service, "CallBookingTime": request.CallBookingTime, "Stauts": "In progress", "Attachment": request.Attachment, "Website":request.Website}
    try:    
        BookingTable.create(new_record)
        from yagmail import SMTP
        yag = SMTP(user=os.getenv("USER_EMAIL"), password=os.getenv("EMAIL_PASS"))
        yag.send(to=request.Email,
                 subject="Meeting booking confirmation",
                 contents=f"""Hey{request.FirstName},
                 Your booking for online 1 on 1 meeting is confirmed. You'll soon recieve a meeting link for it. Make sure to be avialable on the time choosen. Thankyou for your consideration😊
                 
                 If you have any questions regarding booking, you can ask me on arshaduzair14@gmail.com.""") #change email later
        return {"message" : "Booking created successfully!"}
    except Exception as e:
        raise HTTPException(status_code=402, detail=f"Airtable error: {str(e)}")

#VAPI Backend



