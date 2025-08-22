from fastapi import APIRouter,Depends,HTTPException,status

router=APIRouter()

@router.post("/signup")
async def signup():
    return


@router.post("/login")
async def login():
    return
