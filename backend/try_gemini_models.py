from dotenv import load_dotenv     # reads .env into os.environ
from google import genai

load_dotenv()                      # call this BEFORE creating the client
client = genai.Client()            # finds GEMINI_API_KEY in the environment by itself

for m in client.models.list():     # an iterator, like a generator in Python
    print(m.name)                            # print m.name, but only if "flash" is in it

