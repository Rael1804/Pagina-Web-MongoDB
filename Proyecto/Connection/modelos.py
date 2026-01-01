# modelos.py

from pydantic import BaseModel
from typing import List, Optional

class Business(BaseModel):
    business_id: str
    name: str
    address: str
    city: str
    state: str
    postal_code: str
    latitude: float
    longitude: float
    stars: float
    review_count: int
    is_open: int
    attributes: Optional[dict] 
    categories: Optional[List[str]] = [] 
    hours: Optional[dict]  

class Review(BaseModel):
    review_id: str
    user_id: str
    business_id: str
    stars: int
    useful: int
    funny: int
    cool: int
    text: str
    date: str
    user_name: str 

class Checkin(BaseModel):
    business_id: str
    date: str

class Tip(BaseModel):
    user_id: str
    business_id: str
    text: str
    date: str
    compliment_count: int
    user_name: str

class User(BaseModel):
    id: str
    name: str
    friends_count: int
    review_count: int
    fans: int
    cool: int
    funny: int
    useful: int
    average_stars: float
    elite: List[str]
    compliment_hot: Optional[int] = 0
    compliment_more: Optional[int] = 0
    compliment_profile: Optional[int] = 0
    compliment_cute: Optional[int] = 0
    compliment_list: Optional[int] = 0
    compliment_note: Optional[int] = 0
    compliment_plain: Optional[int] = 0
    compliment_cool: Optional[int] = 0
    compliment_funny: Optional[int] = 0
    compliment_writer: Optional[int] = 0
    compliment_photos: Optional[int] = 0


#-------------------------------------VARIACIONES----------------------#

class BusinessSimple(BaseModel):
    business_id: str
    name: str

class BusinessResponse(BaseModel):
    total: int
    items: List[BusinessSimple]

class TopUsers(BaseModel):
    user_id: str
    name: str
    friends_count: int

class UserSimple(BaseModel):
    user_id: str
    name: str
    average_stars: float

class UserResponse(BaseModel):
    total: int
    items: List[UserSimple]

class UserFriends(BaseModel):
    total: int
    user_id: str
    name: str
    items: List[UserSimple]
