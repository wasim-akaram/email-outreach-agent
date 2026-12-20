import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY"),
    timeout=30.0,
    max_retries=1
)

try:
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "user", "content": "Write one short hello message."}
        ]
    )

    print(response.choices[0].message.content)
except Exception as e:
    print(type(e).__name__)
    print("Details:", repr(e))
    print("Underlying cause:", repr(e.__cause__))