"""Build a preview of look C (the Atlas map) into _out/preview-c/ without touching site/.
Reads site/index.html and site/data.json; adds the Space Grotesk font, theme_c.css and theme_c.js."""
import os, shutil
os.makedirs("_out/preview-c", exist_ok=True)
s = open("site/index.html").read()
font = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&display=swap">\n'
s = s.replace("<style>", font + "<style>", 1)
s = s.replace("</style>", open("build/theme_c.css").read() + "\n</style>", 1)
s = s.replace("</body>", "<script>\n" + open("build/theme_c.js").read() + "\n</script>\n</body>", 1)
s = s.replace("<title>Thinking Machines Atlas</title>", "<title>Atlas Map Preview</title>")
open("_out/preview-c/index.html", "w").write(s)
shutil.copy("site/data.json", "_out/preview-c/data.json")
print("built _out/preview-c/")
