from fastapi import FastAPI, HTTPException, Query
from funciones import *
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import json
from fastapi.responses import JSONResponse
import os

#fastapi dev Connection/app.py
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Permitir todos los orígenes
    allow_credentials=True,
    allow_methods=["*"],  # Permitir todos los métodos (GET, POST, etc.)
    allow_headers=["*"],  # Permitir todos los encabezados
)

@app.get("/usuario/{user_id}")
async def get_usuario(user_id: str):
    try:
        usuario = await obtener_usuario(user_id)
        return {"usuario": usuario}
    except HTTPException as e:
        raise e
    
@app.get("/negocios/{negocio_id}")
async def get_usuario(negocio_id: str):
    try:
        negocio = await obtener_negocio(negocio_id)
        return {"negocio": negocio}
    except HTTPException as e:
        raise e
    
@app.get("/negocios", response_model=BusinessResponse)
async def get_negocios(
    page: int = Query(1, ge=1, description="Número de página (1 en adelante)"),
    page_size: int = Query(21, ge=1, le=100, description="Cantidad de elementos por página (máximo 100)"),
    search: Optional[str] = Query(None, description="Término para buscar negocios por nombre")
):
  
    negocios, total = await obtener_negocios(page=page, page_size=page_size, search=search)
    return BusinessResponse(total=total, items=negocios)

@app.get("/reviews/{negocio_id}/")
async def get_reseñas(negocio_id: str, max_length: Optional[int] = 0):

    try:
        start_time = time.perf_counter()
        print(f"Tiempo ")
        reviews = await obtener_review_negocio(negocio_id, max_length)
        end_time = time.perf_counter()
        print(f"Tiempo de ejecución en búsqueda de reviews: {end_time - start_time:.4f} segundos")

        return {"reseñas": reviews}
    except HTTPException as e:
        raise e
   
@app.get("/usuarios", response_model=UserResponse)
async def get_usuarios(
    page: int = Query(1, ge=1, description="Número de página (1 en adelante)"),
    page_size: int = Query(21, ge=1, le=100, description="Cantidad de elementos por página (máximo 100)"),
    search: Optional[str] = Query(None, description="Término para buscar usuarios por nombre")
):
   
    start_time = time.perf_counter()

    usuarios, total = await obtener_usuarios(page=page, page_size=page_size, search=search)

    end_time = time.perf_counter()
    print(f"Tiempo de ejecución en busqueda de usuarios: {end_time - start_time:.4f} segundos")

    return UserResponse(total=total, items=usuarios)

@app.get("/amigos/{user_id}", response_model=UserFriends)
async def obtener_amigos(user_id: str):
    user_friends = await amigos_usuarios(user_id,)
    return user_friends

@app.delete("/usuario/{user_id}")
async def eliminar_usuario_route(user_id: str):
    try:
        
        eliminado= await eliminar_usuario(user_id)
       
        return eliminado

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@app.put("/review/{review_id}")
async def incrementarCompliment(review_id: str, actualizacion: int,value: str = Query(..., alias="value")):
    try:
        return await actualizarReviewValue(review_id, value, actualizacion)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

@app.get("/query1")
async def query1(
    min_stars: float = Query(4.0, alias="minStars"), 
    min_review: int = Query(1000, alias="minReview"),  
    sort_order: str = Query("desc", alias="sortOrder"),  
    limit_results: int = Query(10, alias="limitResults")  
):
 
    query = {
        "stars": {"$gt": min_stars},
        "review_count": {"$gt": min_review}
    }
    projection = {
        "name": 1,
        "review_count": 1,
        "stars": 1,
        "_id": 0
    }
    sort_order_value = -1 if sort_order == "desc" else 1

    try:
        cursor = db.business.find(query, projection).sort("review_count", sort_order_value).limit(limit_results)
        results = await cursor.to_list(length=limit_results)
        return {"status": "success", "data": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

#-----------------------------------INDICES DE TEXTO-------------------------------------------#

@app.on_event("startup")
async def startup():

    existing_indexes_user = await db.user.list_indexes().to_list(None)
    existing_indexes_business = await db.business.list_indexes().to_list(None)
    existing_indexes_review = await db.review.list_indexes().to_list(None)

  
    if "name_text" not in [index["name"] for index in existing_indexes_user]:
        await db.user.create_index([("name", "text")], name="name_text")
        print("Índice de texto creado para 'name' en la colección 'user'.")
    else:
        print("El índice de texto ya existe para 'name' en la colección 'user'.")


    if "user_id_1" not in [index["name"] for index in existing_indexes_user]:
        await db.user.create_index([("user_id", 1)], name="user_id_1")
        print("Índice creado para 'user_id' en la colección 'user'.")
    else:
        print("El índice 'user_id_1' ya existe en la colección 'user'.")

  
    if "name_text" not in [index["name"] for index in existing_indexes_business]:
        await db.business.create_index([("name", "text")], name="name_text")
        print("Índice de texto creado para 'name' en la colección 'business'.")
    else:
        print("El índice de texto ya existe para 'name' en la colección 'business'.")


    if "business_id_1" not in [index["name"] for index in existing_indexes_review]:
        await db.review.create_index([("business_id", 1)], name="business_id_1")
        print("Índice creado para 'business_id' en la colección 'review'.")
    else:
        print("El índice 'business_id_1' ya existe en la colección 'review'.")


    if "friends_index" not in [index["name"] for index in existing_indexes_user]:
        await db.user.create_index("friends", name="friends_index")
        print("Índice 'friends_index' creado para el campo 'friends'.")
    else:
        print("El índice 'friends_index' ya existe, no se crea nuevamente.")

