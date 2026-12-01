import os
import json
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()


CHAT_FOLDER = os.getenv("CHAT_FOLDER")


# save a chat
def save_chat(path, messages):
    os.makedirs(CHAT_FOLDER, exist_ok=True)
    
    if path is None:
        filename = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        path = os.path.join(CHAT_FOLDER, f"{filename}.json")

    data = {
        "title": messages[0]["content"][:40] if messages else "(untitled)",
        "updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "messages": messages
    }
    
    # write to temp file fast then replace the original file
    temp_path = path +".tmp"
    with open(temp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    os.replace(temp_path, path)

    return path


#Load one chat
def load_chat(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data


#list saved chats
def list_chats():
    if not os.path.exists(CHAT_FOLDER):
        return []
    
    chats=[]
    for chat_file_name in os.listdir(CHAT_FOLDER):
        if not chat_file_name.endswith(".json"):
            continue
        
        path = os.path.join(CHAT_FOLDER, chat_file_name)
        data = load_chat(path)
        if data is None:
            print(f"Skipped unreachable chat files: {chat_file_name}")
            continue
        
        chats.append(
            {
                "path":path,
                "title":data.get("title","(untitled)"),
                "updated": data.get("updated",""),
                "count": len(data["messages"])
            }
        )
        
    chats.sort(key=lambda c:c["updated"], reverse=True)
    return chats