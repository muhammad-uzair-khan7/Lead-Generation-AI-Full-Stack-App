import os
from dotenv import load_dotenv
from vapi import Vapi

load_dotenv(".env")
base = 

vapi = Vapi(token=os.getenv("token"))

call = vapi.calls.create(

)