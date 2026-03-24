#Basic libraries import
from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv
load_dotenv(".env")

#Chatbot creation
from langchain_community.document_loaders import PyPDFLoader 
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import WebBaseLoader
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import PromptTemplate
from langchain_classic.chains.retrieval_qa.base import RetrievalQA

model = ChatOpenAI(model="arcee-ai/trinity-large-preview:free", base_url="https://openrouter.ai/api/v1", temperature=0.5)
def build_rag_chain():
    docs = PyPDFLoader("./hotel_facsheet.pdf").load()
    splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=50, separators=['\n\n', '\n', '.', ';'])
    all_splits = splitter.split_documents(docs)
    embedding = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    vectorstore = Chroma.from_documents(all_splits, embedding=embedding, persist_directory="./chroma_db")
    prompt = PromptTemplate(
        input_variables=["context", "question"],
        template="""You are a helpful assistant for Uzikhan AI Agency.
Use the context below to answer the user's question accurately.
If the answer isn't in the context, say so honestly — don't make things up.
 
Context:
{context}
 
Question: {question}
Answer:""",
    )
 
    return RetrievalQA.from_chain_type(
        llm=model,
        retriever=vectorstore.as_retriever(search_kwargs={"k": 4}),
        chain_type="stuff",
        chain_type_kwargs={"prompt": prompt},
        return_source_documents=False,
    )
 
rag_chain = build_rag_chain()

from pydantic import BaseModel
class ChatMessage(BaseModel):
    message: str

#Calendar update

import requests
from pyairtable import Api
import datetime as dt
from fastapi import HTTPException, FastAPI
api = Api(os.getenv("airtable_token"))
BASE_ID = os.getenv('base_id')
BookingTable = api.table(BASE_ID, table_name="Bookings")
app = FastAPI(title="AI Agency Backend", version="1.0.0")

app.post("/chat")
def chat_message(request: ChatMessage):
    try:
        result = rag_chain.invoke({"query": request.message})
        return {"response": result["result"]}
    except ValueError as e:
        raise HTTPException(500, detail=f"Chat error: {str(e)}")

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


#Booking calls
from yagmail import SMTP
def send_email(firstName, to):  
        yag = SMTP(user=os.getenv("USER_EMAIL"), password=os.getenv("EMAIL_PASS"))
        yag.send(to=to,
                 subject="Meeting booking confirmation",
                 contents=f"""Hey{firstName},
                 Your booking for online 1 on 1 meeting is confirmed. You'll soon recieve a meeting link for it. Make sure to be avialable on the time choosen. Thankyou for your consideration😊
                 
                 If you have any questions regarding booking, you can ask me on arshaduzair140@gmail.com.""") #change email later
        return {"message" : "Booking created successfully!"}

def create_booking(request: ScheduleBooking):
    new_record = {"FirstName" : request.FirstName, "LastName": request.LastName, "PhoneNumber": request.PhoneNumber,"Email": request.Email, "Service": request.Service, "CallBookingTime": request.CallBookingTime, "Stauts": "In progress", "Attachment": request.Attachment, "Website":request.Website}
    if request.Budget < 10000:
        raise ValueError("We can't move on with this budget")
    try:    
        BookingTable.create(new_record)
        send_email(request.FirstName, request.Email)
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Cannot create booking. Error : {str(e)}")
     
    
app.post("/schedule-booking")
def ScheduleBooking(data: ScheduleBooking):
    try:    
        create_booking(data)
        return {"message" : "Booking created successfully!"}
    except Exception as e:
        raise HTTPException(status_code=402, detail=f"Airtable error: {str(e)}")
    except ValueError as ve:
        raise HTTPException(status_code=502, detail=f"Airtable error: {str(ve)}")

#VAPI Backend



