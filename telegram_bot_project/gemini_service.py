import google.generativeai as genai
from config import GEMINI_API_KEY
import PIL.Image
import io

genai.configure(api_key=GEMINI_API_KEY)

def analyze_product_image(image_bytes):
    """
    Rasm tahlil qilib, mahsulot tafsilotlarini qaytaradi (Synchronous version).
    """
    model = genai.GenerativeModel('gemini-flash-latest')
    
    image = PIL.Image.open(io.BytesIO(image_bytes))
    
    prompt = """
    Ushbu rasmdagi mahsulotni tahlil qiling. 
    Menga quyidagi ma'lumotlarni qisqa va aniq (bullet points) qilib bering:
    - Mahsulot turi (masalan: sumka, poyabzal, kiyim)
    - Asosiy rangi
    - Materiali (agar ko'rinib turgan bo'lsa)
    - O'ziga xos dizayn elementlari
    - Taxminiy brend yoki uslub
    
    O'zbek tilida javob bering.
    """
    
    response = model.generate_content([prompt, image])
    return response.text
