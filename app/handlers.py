from pdf2image import convert_from_path
import pytesseract
from PIL import Image
from openai import AsyncClient
from aiogram import Router, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.types import Message
from app.config import AI_TOKEN
from PyPDF2 import PdfReader
import docx
import os
router = Router()

async def generate_response(prompt):
    client = AsyncClient(
        base_url="https://openrouter.ai/api/v1",
        api_key=AI_TOKEN,
    )

    completion = await client.chat.completions.create(
        model="tngtech/deepseek-r1t2-chimera:free",
        messages=[
            {
                "role": "system",
                "content": "Сен \"Қорқыт Ата\" атындағы Қызылорда университетінің студенттерінің эдвайзері қызметін атқарасың "
                           "Пайдаланушының кез келген сұрағына жауап бересің, "
                           "Жауаптарды пайдаланушы қолданған тілінде түсінікті етіп бер."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )
    return completion.choices[0].message.content

@router.message(CommandStart())
async def command_start(message: Message):
    await message.answer(
        f"Сәлем, {message.from_user.first_name}! 👋\n"
        f"Мен сенің AI эдвайзеріңмін.\n"
        f"Сабаққа қатысты кез келген сұрағыңа жауап бере аламын."
    )





async def handle_file(message: Message, text = ""):
    document = message.document
    file_name = document.file_name
    user_id = message.from_user.id
    folder = f"downloads/{user_id}"
    file_path = f"{folder}/{file_name}"
    
    os.makedirs(folder, exist_ok=True)
    file = await message.bot.get_file(document.file_id)
    await message.bot.download_file(file.file_path, file_path)

    text += extract_text(file_name, file_path)

    #await message.answer(f"📄 Файлдан алынған мәтін:\n\n{text[:4000]}")

    if text.strip():
        msg = await message.answer("🤖 Ойланудамын...")
        response = await generate_response(text)
        await msg.delete()
        await message.answer(f"{response[:4000]}")
        #await message.answer(f"📄 Файлдан алынған мәтін:\n\n{text[:4000]}")
    else:
        await message.answer("Қолдау көрсетілмейтін файл түрі 😕 (.pdf, .docx, .txt қана)")


def extract_text(file_name: str, path: str) -> str:
    if file_name.endswith(".pdf"):
        return extract_text_from_pdf(path)
    elif file_name.endswith(".docx"):
        return extract_text_from_docx(path)
    elif file_name.endswith(".txt"):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    else:
        return ""

def extract_text_from_pdf(path: str) -> str:
    # reader = PdfReader(path)
    # text = ""
    # for page in reader.pages:
    #     text += page.extract_text() or ""
    
    # if not text.strip():
    images = convert_from_path(path)
    for img in images:
        text += pytesseract.image_to_string(img, lang="kaz+rus+eng")
    return text

def extract_text_from_docx(path: str) -> str:
    doc = docx.Document(path)
    return "\n".join(p.text for p in doc.paragraphs)

# @router.message(F.document)
# async def test_handler(message: Message):
#     if(message.caption):
#         await message.answer(f"{type(message.caption)}")

@router.message()
async def echo_handler(message: Message):
    if message.document:
        if message.caption:
            await handle_file(message, message.caption)
        else:
            await handle_file(message)
    else:
        msg = await message.answer("Ойланудамын...")
        response = await generate_response(message.text)
        await msg.delete()
        await message.answer(response)
