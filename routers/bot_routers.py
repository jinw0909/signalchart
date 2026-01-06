from fastapi import FastAPI, APIRouter, HTTPException, UploadFile, File
from starlette.responses import JSONResponse
from fastapi import APIRouter
from utils import bot_data

router= APIRouter()



@router.get('/list', summary='BOT LIST', tags=['BOT API'])
async def bot_list():
    """
    Bot 사용자 목록
    """
    try:    
        client = bot_data.BotFunc()
        client.bot_list_func()
    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)



@router.get('/main-dash', summary='BOT DASH', tags=['BOT API'])
async def bot_dash( user=None):
    """
    Bot 대쉬보드
    """
    try:    
        client = bot_data.BotFunc()
        client.main_dash(user)
        print('동작')
    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/position-list', summary='BOT POSITION LIST', tags=['BOT API'])
async def bot_position(user: str):
    """
    Bot 사용자 포지션 목록
    """
    try:    
        client = bot_data.BotFunc()
        client.bot_position_func(user)
    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)

@router.get('/position-history', summary='BOT POSITION History LIST', tags=['BOT API'])
async def bot_history(user: str, date: str = '2025-07-25'):
    """
    Bot 사용자 포지션 히스토리
    """
    try:    
        client = bot_data.BotFunc()
        client.bot_history_func(user, date)
    except Exception as e:
        print(e)

    return JSONResponse(client.return_dict_data, status_code=client.status_code)