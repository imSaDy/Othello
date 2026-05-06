from PIL import Image

# باز کردن فایل عکس
img = Image.open('logo.png')

# ذخیره عکس با فرمت استاندارد ico
img.save('logo.ico', format='ICO', sizes=[(256, 256)])

print("فایل آیکون با موفقیت ساخته شد!")
