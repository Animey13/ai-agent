import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(api_key=os.getenv("AIzaSyBmPeEfuzOacTUX_zl9KfaXBL74YbofO3A"))

for model in client.models.list():
    print(model.name)
