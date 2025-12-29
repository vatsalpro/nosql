from pymongo import MongoClient

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["student_performance_db"]
collection = db["students"]

# ---------- CRUD OPERATIONS ----------

def add_student(student):
    collection.insert_one(student)

def get_all_students():
    return list(collection.find())

def delete_student(student_id):
    collection.delete_one({"_id": student_id})

def update_marks(student_id, subject, new_marks):
    collection.update_one(
        {"_id": student_id, "subjects.name": subject},
        {"$set": {"subjects.$.marks": new_marks}}
    )
