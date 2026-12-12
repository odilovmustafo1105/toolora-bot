# 🤖 Toolora bot (salom xabari + rasm)

Bot `/start` bosilganda logo (`logo.png`) va salom matni bilan xabar yuboradi,
`🧰 Toolora ni ochish` tugmasi saytni (WebApp) ochadi. Faqat Python stdlib — kutubxona kerak emas.

## Mahalliy ishga tushirish
```powershell
cd "D:\My folder\toolora-bot"
$env:BOT_TOKEN = "BOTFATHER_TOKENINGIZ"
$env:SITE_URL  = "https://sizning-manzil.netlify.app"
python bot.py
```
Keyin botda **START** bosing — rasmli salom chiqishi kerak.

## 24/7 ishlashi uchun (Render — bepul)
1. **github.com** da yangi repo yarating (masalan `toolora-bot`), shu papkadagi
   fayllarni yuklang: `bot.py`, `logo.png`, `requirements.txt`, `README.md`
   (⚠️ `run-bot.bat` shart emas — token u yerda yo‘q, lekin yuklamasangiz ham bo‘ladi)
2. **render.com** → New → Web Service → shu GitHub repo’ni tanlang
3. **Environment**: `BOT_TOKEN` = BotFather tokeni, `SITE_URL` = Netlify manzilingiz
4. Build Command: `pip install -r requirements.txt` • Start Command: `python bot.py`
5. Deploy — tugagach xizmat manzili tayyor bo‘ladi (bot.py PORT da health-server ham ochadi)

> Render bepul rejimda 15 daqiqa harakatsiz qolsa uxlaydi — shuning uchun
> **cron-job.org** (bepul)da har 10 daqiqada shu manzilga ping qo‘yib turing, uxlamaydi.
> Kompyuteringizda ham ishlayveradi — lekin kompyuter o‘chirilsa bot javob bermay qoladi
> (saytning o‘zi Netlifyda bo‘lgani uchun WebApp tugmasi baribir ishlaydi)

## Logo
- Hozirgi vaqtinchalik logo: `logo.png` (icon-512.png nusxasi)
- Google Flow bilan yangisini yasab shu fayl nomini almashtiring, bot uni qayta yubora boshlaydi
