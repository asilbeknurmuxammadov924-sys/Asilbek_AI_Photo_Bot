# Asilbek AI Photo Bot

## 1. Python o‘rnating
Windows uchun Python 3.11 yoki yangiroq versiyasini python.org saytidan o‘rnating.
O‘rnatishda **Add Python to PATH** katagini belgilang.

## 2. Terminalni shu papkada oching
Papka ichida manzil satriga `cmd` yozib Enter bosing.

## 3. Kutubxonalarni o‘rnating
```bash
py -m pip install -r requirements.txt
```

## 4. Maxfiy kalitlarni kiriting
`.env.example` faylidan nusxa oling va nusxasini `.env` deb nomlang.
`.env` ichidagi ikkita qiymatni o‘zingizning yangi Telegram bot tokeningiz va OpenAI API kalitingiz bilan almashtiring.
Kalitlarni hech kimga yubormang va GitHub'ga joylamang.

## 5. Botni ishga tushiring
```bash
py main.py
```
Terminal ochiq turganida bot ishlaydi. To‘xtatish uchun Ctrl+C bosing.

## Muhim
- OpenAI API ishlashi uchun API billing/credit faol bo‘lishi mumkin; ChatGPT obunasi API kreditini bermaydi.
- Har bir rasm yaratish yoki tahrirlash API xarajatiga olib kelishi mumkin.
- Bot hozircha kompyuteringiz yoqilgan va dastur ishlayotgan paytda ishlaydi.
- Ommaviy foydalanishdan oldin kunlik limit, foydalanuvchi navbati va hosting qo‘shish tavsiya etiladi.
