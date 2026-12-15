import os
import json

HISTORY_FILE="ecodrive_chat_history.json"


def mock_rag_answer(full_question):
  text = full_question.lower()

  if "2023" in text and ("revenue" in text or "2022" in text):
        return "EcoDrive revenue in 2023 was 14.1 billion dollars."

  if "2022" in text and "revenue" in text:
        return "EcoDrive revenue in 2022 was 12.4 billion dollars."

  return "I need more context about which metric and year you mean."
  
def save_history(history):
  with open(HISTORY_FILE,"w")as f:
    json.dump(history,f,indent= 2)
    
def load_history():
  try:
    with open(HISTORY_FILE,"r") as f:
      return json.load(f)
  except FileNotFoundError:
    return []

    



def append_turn(history,user_text,bot_text):
  history.append({"role":"user","content":user_text})
  history.append({"role":"assistant","content":bot_text})
  save_history(history)
  return history
  

def chat_once(user_message,history):
  # Build question using previous conversation
  parts = []

  for msg in history:
      parts.append(f"{msg['role']}: {msg['content']}")

  parts.append(f"user: {user_message}")

  full_question = "\n".join(parts)

  # Get answer with error handling
  try:
      bot_reply = mock_rag_answer(full_question)

  except Exception:
      bot_reply = "Search is unavailable right now. Please try again in a minute."

  # Save conversation
  append_turn(history, user_message, bot_reply)

  return bot_reply

def main():
  if os.path.exists(HISTORY_FILE):
    os.remove(HISTORY_FILE)
  history=[]
  
    # Turn 1
  question1 = "What was EcoDrive revenue in 2022?"
  reply1 = chat_once(question1, history)

  print("Turn 1:", reply1)

  # Reload history from JSON file
  history = load_history()

  # Turn 2
  question2 = "And in 2023?"
  reply2 = chat_once(question2, history)

  print("Turn 2:", reply2)
  
if __name__ == "__main__":
  main()