from PIL import Image, ImageDraw, ImageFont

FONT = "Klee_One/KleeOne-Regular.ttf"
font = ImageFont.truetype(FONT, 300)

img = Image.new("RGB", (400, 400), "white")
d = ImageDraw.Draw(img)
d.text((200, 200), "直", font=font, fill="black", anchor="mm")
img.save("test.png")