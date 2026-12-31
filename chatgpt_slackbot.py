import os
import threading
import openai
from revChatGPT.revChatGPT import Chatbot
from flask import Flask, json, request
import requests
from config import config

os.environ["OPENAI_API_KEY"] =  "REDACTED_SECRET"
openai.api_key = os.getenv("OPENAI_API_KEY")

try:
    chatbot = Chatbot(config, conversation_id=None)
except:
    pass

# Initialize the Flask object which will be used to handle HTTP requests
# from Slack
app = Flask(__name__)

@app.route("/verify", methods=["POST"])
def verify_handler():

    req = request.get_json(force=True)
    return req["challenge"]

   

@app.route("/chatgpt", methods=["POST"])
def chatgpt_handler():

    url = request.form.get("response_url")  
    data = request.form.get("text")
    channel = request.form.get("channel_id"),

    # starting a new thread for doing the actual processing
    x = threading.Thread(
            target=sub_chatgpt,
            args=[url, data, channel])
    x.start()

    return f"/chatgpt {data}\nContacting OpenAI.... please wait (can take  ~30 sec)"


def sub_chatgpt(url, data, channel):

    try:
        message = chatbot.get_chat_response(data)['message']
    except:
        message = openai.Completion.create(
            engine="text-davinci-003",
            prompt=data,
            temperature=0,
            max_tokens=512,
            top_p=1,
            frequency_penalty=0,
            presence_penalty=0,
            best_of=1
        )
        message = message.choices[0].text.lstrip()

    message = f"Q: {data}\nA: {message}"
    payload = {"token": config["slack_token"],
               "channel": channel,
               "response_type": "in_channel",
               "text": message}

    requests.post(url=url,
                  headers={"Content-type": "application/json"},
                  data=json.dumps(payload))


# Run on local port 3000
if __name__ == "__main__":
    app.run(port=3000, debug=True)
