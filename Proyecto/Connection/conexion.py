from motor.motor_asyncio import AsyncIOMotorClient

client = AsyncIOMotorClient("mongodb://super:AGI@127.0.0.1:27017/", authSource="admin")
db = client["yelp"] 

def obtener_conexion():
    return db

