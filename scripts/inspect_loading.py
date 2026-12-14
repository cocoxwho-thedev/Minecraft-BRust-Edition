import zipfile, io
from PIL import Image

z = zipfile.ZipFile(r"C:\Users\cocodev\Documents\minecraft-26-70.apk")
for n in ["res/drawable-xxhdpi/splash_screen_logo.png",
          "res/drawable/splash_screen.xml",
          "res/drawable/compat_splash_screen.xml",
          "res/layout/splash_screen_view.xml"]:
    d = z.read(n)
    out = r"C:\Users\cocodev\REA_BRust\extracted" + "\\" + n.rsplit("/", 1)[-1]
    open(out, "wb").write(d)
    print(n, len(d))
    if n.endswith(".xml"):
        print(d.decode("utf-8", "ignore")[:2500])
        print("---")

im = Image.open(io.BytesIO(z.read("res/drawable-xxhdpi/splash_screen_logo.png")))
print("splash_screen_logo:", im.size, im.mode)

# launcher icon too (for context - Android 12 splash uses icon by default)
for n in z.namelist():
    if n.startswith("res/drawable") and ("icon" in n or "splash" in n):
        i = z.getinfo(n)
        print("res asset:", n, i.file_size)
