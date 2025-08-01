from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv
from pymongo import MongoClient
import os 
from bson.objectid import ObjectId

load_dotenv()

app = FastAPI()

# DB_URI = os.getenv("DB_URI")

def get_db():
    try:
        client = MongoClient(os.getenv("DB_URI"),serverSelectionTimeoutMS=5000)
        client.server_info()
        print("Connected to MongoDB")
        return client
    except Exception as e:
        print(f"Error connecting to MongoDB: {e}")
        return None

client = get_db()
if client:
    db = client["fastapipractice"]
else:
    print("Failed to connect to MongoDB")

@app.get("/")
def read_root():
    return {"message": "Hello World"}

@app.get("/todos")
def read_todos():
    try:
        todos = db.todos.find()
        listtodos = []
        for todo in todos:
            listtodos.append({
                "id": str(todo["_id"]),
                "title": todo["title"],
                "description": todo["description"],
                "completed": todo["isCompleted"]
            })
        return listtodos
    except Exception as e:
        return {"error": str(e)}
    
@app.get("/todos/{id}")
def read_todo_by_id(id: str):
    try:
        todo = db.todos.find_one({"_id": ObjectId(id)})
        if todo:
            return {
                "id": str(todo["_id"]),
                "title": todo["title"],
                "description": todo["description"],
                "completed": todo["isCompleted"]
            }
        else:
            return {"error": "Todo not found",
            "data": None,
            "error" : "Todo not found",
            "status_code": 404
            }
    except Exception as e:
        print(f"Error reading todo by id: {e}")
        return {
            "id": None,
            "title": None
        }
    


@app.get("/todos")
def read_todo_by_title(title: str):
    try:
        todo = db.todos.find_one({"title": title})
        if todo is None:
            print(f"Todo with title {title} not found")
            return {
                "data" : None,
                "error" : "Todo not found",
                "status" : "failed",
                "message" : "Todo not found"
            }
        return {
            "data" : {
                "id" : str(todo["_id"]),
                "title" : todo["title"],
                "description" : todo["description"],
                "completed" : todo["isCompleted"]
            },
            "status" : "success",
            "message" : "Todo found"
        }
    except Exception as e:
        print(f"Error reading todo by title: {e}")
        return {
            "id" : None,
            "title" : None,
            "description" : None,
            "completed" : None,
            "status" : "failed",
            "message" : "Error reading todo by title"
        }




print("________________________________________________________________________________________________________________________________________________")





from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv
from pymongo import MongoClient
from pydantic import BaseModel
from bson.objectid import ObjectId
import os

load_dotenv()

app = FastAPI()

DB_URI = os.getenv("DB_URI")
print(f"Loaded DB_URI: {DB_URI}")  # Debug line

class Todo(BaseModel):
    title: str
    description: str
    isCompleted: str


def get_db():
    try:
        client = MongoClient(DB_URI, serverSelectionTimeoutMS=5000)
        client.server_info()
        print("Connected to MongoDB")
        return client
    except Exception as e:
        print(f"Error connecting to MongoDB: {e}")
        return None

client = get_db()
if client:
    db = client["fastapipractice"]
else:
    print("Failed to connect to MongoDB")

@app.get("/")
def read_root():
    return {"message": "Hello World"}

@app.get("/todos")
def read_todos():
    try:
        todos = db.todos.find()
        listtodos = []
        for todo in todos:
            listtodos.append({
                "id": str(todo["_id"]),
                "title": todo["title"],
                "description": todo["description"],
                "completed": todo["isCompleted"]
            })
        return listtodos
    except Exception as e:
        return {"error": str(e)}

@app.get("/todos/{id}")
def read_todo_by_id(id: str):
    try:
        todo = db.todos.find_one({"_id": ObjectId(id)})
        if todo:
            return {
                "id": str(todo["_id"]),
                "title": todo["title"],
                "description": todo["description"],
                "completed": todo["isCompleted"]
            }
        else:
            return {
                "error": "Todo not found",
                "data": None,
                "status_code": 404
            }
    except Exception as e:
        print(f"Error reading todo by id: {e}")
        return {
            "error": str(e),
            "status": "failed"
        }

@app.get("/todo-by-title")
def read_todo_by_title(title: str):
    try:
        todo = db.todos.find_one({"title": title})
        if todo is None:
            return {
                "data": None,
                "error": "Todo not found",
                "status": "failed",
                "message": "Todo not found"
            }
        return {
            "data": {
                "id": str(todo["_id"]),
                "title": todo["title"],
                "description": todo["description"],
                "completed": todo["isCompleted"]
            },
            "status": "success",
            "message": "Todo found"
        }
    except Exception as e:
        print(f"Error reading todo by title: {e}")
        return {
            "error": str(e),
            "status": "failed",
            "message": "Error reading todo by title"
        }


@app.post("/create-todo")
def create_todo(todo: Todo):
    try:
        todo1 = {
            "title" : todo.title,
            "description" : todo.description,
            "isCompleted" : todo.isCompleted
        }
        result = db.todos.insert_one(todo1)
        return{
            "data":{
            "id" : str(result.inserted_id),
            "title" : todo.title,
            "description" : todo.description,
            "isCompleted" : todo.isCompleted
        },
        "error" : None,
        "message" : "todo successfully created",
        "status" : "succcess"
        }
    except Exception as e:
        print(f"Error creating the todo: {e}")
        return {
            "data" : None,
            "error" : "Mongodb query failed",
            "message" : str(e)
        }

@app.delete("/delete-todo")
def delete_todo(id : str):
    try :
        todo = db.todos.delete_one({"_id": ObjectId(id)})
        if todo:
            return{
                "status" : "succcess",
                "data": None,
                "message" : "Todo successfully deleted"
            }
        return{
            "data" : None,
            "Message" : "Could not find the todo",
            "status" : "failed"
        }
    except Exception as e:
        print("the todo deletion has failed")
        return{
            "data" : None,
            "error" : f"error occured while deleting the todo : {str(e)}",
            "message" : "could not delete the todo"
        }
    
@app.put("/update-todo/{id}")
def update_todo(todo:Todo,id : str):
    try:
        if id:
            todo2 = {
                "title" : todo.title,
                "description" : todo.description,
                "isCompleted" : todo.isCompleted
            }
            result = db.todos.update_one({"_id" : ObjectId(id)}, {"$set" :todo2})
            return{
                "data" : {
                    "id" : str(id) ,
                    "title" : todo.title,
                    "description" : todo.description,
                    "isCompleted" : todo.isCompleted
                },
                "Message" : "todo updated succesfully",
                "status" : "success",
                "error" : None
            }
        return{
            "error" : "could not find the todo",
            "message" : "Todo not found",
            "status" : "failed"
        }
    except Exception as e:
        print("The todo could not be updated")
        return{
            "status" : "failed",
            "message" : "error while updating the todo",
            "error" : f"could not update the todo : {str(e)}"
        }