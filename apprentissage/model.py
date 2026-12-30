import os

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()

modele = init_chat_model(os.environ["LLM_MODEL"])

reponse = modele.invoke("Où en est mon ticket INC-1042 ?")
print(reponse.content)