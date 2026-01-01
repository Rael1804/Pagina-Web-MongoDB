from modelos import *
from conexion import obtener_conexion
from typing import List
from fastapi import HTTPException
from bson import ObjectId

import time


db = obtener_conexion()

async def obtener_usuario(user_id: str) -> User:

    usuario = await db.user.find_one({"user_id": user_id}, {
        "name": 1,
        "friends_count": { "$size": "$friends" },
        "review_count": 1,
        "fans": 1,
        "cool": 1,
        "funny": 1,
        "useful": 1,
        "average_stars": 1,
        "elite": 1,
        "compliment_hot": 1,
        "compliment_more": 1,
        "compliment_profile": 1,
        "compliment_cute": 1,
        "compliment_list": 1,
        "compliment_note": 1,
        "compliment_plain": 1,
        "compliment_cool": 1,
        "compliment_funny": 1,
        "compliment_writer": 1,
        "compliment_photos": 1
    })

    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    return User(
        id=str(usuario["_id"]),
        name=usuario["name"],
        friends_count=usuario["friends_count"],
        review_count=usuario.get("review_count", 0),
        fans=usuario.get("fans", 0),
        cool=usuario.get("cool", 0),
        funny=usuario.get("funny", 0),
        useful=usuario.get("useful", 0),
        average_stars=usuario.get("average_stars", 0.0),
        elite=usuario.get("elite", []),
        compliment_hot=usuario.get("compliment_hot", 0),
        compliment_more=usuario.get("compliment_more", 0),
        compliment_profile=usuario.get("compliment_profile", 0),
        compliment_cute=usuario.get("compliment_cute", 0),
        compliment_list=usuario.get("compliment_list", 0),
        compliment_note=usuario.get("compliment_note", 0),
        compliment_plain=usuario.get("compliment_plain", 0),
        compliment_cool=usuario.get("compliment_cool", 0),
        compliment_funny=usuario.get("compliment_funny", 0),
        compliment_writer=usuario.get("compliment_writer", 0),
        compliment_photos=usuario.get("compliment_photos", 0)
    )

async def obtener_negocio(business_id: str) -> Business:
    negocio = await db.business.find_one({"business_id": business_id}, {
        "business_id": 1,
        "name": 1,
        "address": 1,
        "city": 1,
        "state": 1,
        "postal_code": 1,
        "latitude": 1,
        "longitude": 1,
        "stars": 1,
        "review_count": 1,
        "is_open": 1,
        "attributes": 1,
        "categories": 1,
        "hours": 1
    })

    if not negocio:
        raise HTTPException(status_code=404, detail="Negocio no encontrado")

    return Business(
        business_id=negocio["business_id"],
        name=negocio["name"],
        address=negocio["address"],
        city=negocio["city"],
        state=negocio["state"],
        postal_code=negocio["postal_code"],
        latitude=negocio["latitude"],
        longitude=negocio["longitude"],
        stars=negocio["stars"],
        review_count=negocio["review_count"],
        is_open=negocio["is_open"],
        attributes=negocio.get("attributes", {}),
        categories=negocio.get("categories", []),
        hours=negocio.get("hours", {})
    )

async def obtener_negocios(page: int, page_size: int, search: Optional[str] = None) -> tuple:
    skip = (page - 1) * page_size
    query = {}

    if search:
        query = {"$text": {"$search": search}}  

    total = await db.business.count_documents(query)
    
    cursor = db.business.find(query, {"business_id": 1, "name": 1}).skip(skip).limit(page_size)
    negocios = [
        {
            "business_id": negocio["business_id"],
            "name": negocio["name"],
        } for negocio in await cursor.to_list(length=page_size)  
    ]

    return negocios, total

async def obtener_review_negocio(business_id: str, max_length: int = 0):

    pipeline = [
        {"$match": {"business_id": business_id}},
        {
            "$lookup": {
                "from": "user",
                "localField": "user_id",
                "foreignField": "user_id",
                "as": "user"
            }
        },
        {"$unwind": "$user"},
        {"$addFields": {"longitud_texto": {"$strLenCP": "$text"}}},
        {"$match": {"longitud_texto": {"$gt": max_length}}},
        {
            "$project": {
                "review_id": 1,
                "user_id": 1,
                "business_id": 1,
                "stars": 1,
                "useful": 1,
                "funny": 1,
                "cool": 1,
                "text": 1,
                "date": 1,
                "user_name": "$user.name",
                "longitud_texto": 1
            }
        }
    ]

    reviews = await db.review.aggregate(pipeline, hint={"business_id": 1}).to_list(length=None)

    if not reviews:
        raise HTTPException(status_code=404, detail="Reseñas no encontradas")
    
    return [
        Review(
            review_id=review["review_id"],
            user_id=review["user_id"],
            business_id=review["business_id"],
            stars=review["stars"],
            useful=review["useful"],
            funny=review["funny"],
            cool=review["cool"],
            text=review["text"],
            date=review["date"],
            user_name=review.get("user_name", ""),
        )
        for review in reviews
    ]
   
async def obtener_usuarios(page: int, page_size: int, search: Optional[str] = None) -> tuple:
    skip = (page - 1) * page_size
    query = {}

    if search:
        query = {"$text": {"$search": search}} 

    total = await db.user.count_documents(query)
    
    cursor = db.user.find(query, {"user_id": 1, "name": 1, "average_stars":1}).skip(skip).limit(page_size)

    usuarios = [
        {
            "user_id": user["user_id"],
            "name": user["name"],
            "average_stars": user["average_stars"]
        } for user in await cursor.to_list(length=page_size)  
    ]

    return usuarios, total

async def amigos_usuarios(user_id: str) -> UserFriends:
    user = await db.user.find_one({"user_id": user_id}, {"_id": 0, "friends": 1, "name": 1})
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    total = len(user.get("friends", []))  

    pipeline = [
        {"$match": {"user_id": user_id}},  
        {
            "$lookup": {
                "from": "user",  
                "localField": "friends",  
                "foreignField": "user_id",  
                "as": "friends_details" 
            }
        },
        {
            "$project": {  
                "_id": 0,
                "user_id": 1,
                "name": 1,
                "friends_details": 1
            }
        },
        {"$unwind": "$friends_details"},  
        {
            "$project": {
                "user_id": "$friends_details.user_id",
                "name": "$friends_details.name",
                "average_stars": "$friends_details.average_stars"
            }
        }
    ]

    results = await db.user.aggregate(pipeline).to_list(length=None)  

    if not results:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

  
    items = [
        UserSimple(user_id=friend["user_id"], name=friend["name"], average_stars=friend.get("average_stars"))
        for friend in results
    ]

    response = UserFriends(
        total=total,  
        user_id=user_id,
        name=user.get("name", ""),
        items=items
    )

    return response

#------------------------------------DELETE----------------------------------------------------#
async def eliminar_usuario(user_id: str):
 
    result = await db.user.delete_one({"user_id": user_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    start_time = time.perf_counter()
    await db.user.update_many(
        {"friends": user_id},  
        {"$pull": {"friends": user_id}},  
        hint={"friends": 1} 
    )

    end_time = time.perf_counter()
    print(f"Tiempo de ejecución en borrar usuario: {end_time - start_time:.4f} segundos")
    
    await db.review.delete_many({"user_id": user_id})

    await db.tip.delete_many({"user_id": user_id})

    return {"message": "Usuario y sus relaciones eliminados con éxito"}

#------------------------------------UPDATE----------------------------------------------------#
async def actualizarReviewValue(review_id: str, value: str, actualizacion: int):
    if not value:
        raise HTTPException(status_code=400, detail="El nombre del campo es obligatorio.")
    
    if actualizacion == 0:
        result = await db.review.update_one({"review_id": review_id},{"$inc": {value:1}})
    elif actualizacion == 1:
        result = await db.review.update_one({"review_id": review_id},{"$inc": {value:-1}})
   
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Documento no encontrado.")
    
    return {"message": "Valor actualizado con éxito.", "Valor incrementado": value}



