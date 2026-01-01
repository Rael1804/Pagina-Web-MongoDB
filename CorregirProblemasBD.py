from pymongo import MongoClient
import json
import ast
import re

# Conectar a MongoDB con autenticación
client = MongoClient("mongodb://super:AGI@127.0.0.1:27017/", authSource="admin")
db = client["yelp"]

# Probar consulta
business_collection = db["business"]
#print(business_collection.find_one())  # Verifica si se puede acceder a los datos

def normalize_categories():
    business_collection = db["business"]
    
    for doc in business_collection.find({"categories": {"$exists": True}}):  # Aseguramos que 'categories' exista
        # Si 'categories' es un string, lo convertimos en un array
        if isinstance(doc["categories"], str):  # Verificamos si es un string
            categories = doc["categories"].split(", ")  # Convertir a array
            business_collection.update_one({"_id": doc["_id"]}, {"$set": {"categories": categories}})
        # Si es None o vacío, lo convertimos en un array vacío
        elif doc["categories"] is None or doc["categories"] == "":
            business_collection.update_one({"_id": doc["_id"]}, {"$set": {"categories": []}})
        # Si 'categories' ya es un array, no hacemos nada
        elif isinstance(doc["categories"], list):
            continue  # Ya está como array, no es necesario actualizar

    print("Normalización de 'categories' completada.")

# Normalización de 'attributes' en business
def normalize_attributes():
    business_collection = db["business"]
    for doc in business_collection.find({"attributes": {"$type": "object"}}):
        updated_attributes = {}
        modified = False

        for key, value in doc["attributes"].items():
            if isinstance(value, str):
                # Limpiar el prefijo `u'` y las comillas adicionales
                value = re.sub(r"^u'|'$", "", value)
                value = re.sub(r'^u"|"$', "", value)
                value = value.strip("'\"")  # Eliminar cualquier comilla simple o doble adicional

                try:
                    # Intenta convertir la cadena a un diccionario o JSON válido
                    converted_value = ast.literal_eval(value)
                    if isinstance(converted_value, dict):
                        updated_attributes[key] = converted_value
                        modified = True
                    elif value == "True":  # Convierte "True" a true
                        updated_attributes[key] = True
                        modified = True
                    elif value == "False":  # Convierte "False" a false
                        updated_attributes[key] = False
                        modified = True
                    else:
                        # Si no es un diccionario, conserva el valor limpio
                        updated_attributes[key] = value
                except (ValueError, SyntaxError):
                    # Si no se puede convertir, conserva el valor limpio
                    if value == "True":
                        updated_attributes[key] = True
                        modified = True
                    elif value == "False":
                        updated_attributes[key] = False
                        modified = True
                    else:
                        updated_attributes[key] = value                      
            else:
                # Mantén el valor original si no es una cadena
                updated_attributes[key] = value

        if modified:
            # Actualiza el documento solo si hubo cambios
            business_collection.update_one(
                {"_id": doc["_id"]},
                {"$set": {"attributes": updated_attributes}}
            )
            print(f"Updated document ID {doc['_id']}.")

    print("String-to-object normalization complete.")

# Normalización de 'friends' en user
def normalize_friends():
    user_collection = db["user"]
    for doc in user_collection.find({"friends": {"$type": "string"}}):
        friends = doc["friends"].split(", ")  # Convertir a array
        user_collection.update_one({"_id": doc["_id"]}, {"$set": {"friends": friends}})
        print(f"Updated document ID {doc['_id']}.")

# Normalización de 'elite' en user
def normalize_elite():
    user_collection = db["user"]
    for doc in user_collection.find({"elite": {"$type": "string"}}):
        elite = doc["elite"].split(",")  # Usar coma para dividir
        elite = [year.strip() for year in elite]  # Eliminar posibles espacios extra
        user_collection.update_one({"_id": doc["_id"]}, {"$set": {"elite": elite}})

# Ejecutar normalizaciones
if __name__ == "__main__":
    normalize_categories()
    normalize_attributes()
    normalize_friends()
    normalize_elite()
    print("Normalización completada.")
