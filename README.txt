PREMIUM APPS SEARCH BOT
=======================

এই বটটি AI/Gemini API ব্যবহার করে না। শুধু Telegram Bot Token প্রয়োজন।
সার্চের জন্য DuckDuckGo-এর HTML সার্চ পেজ থেকে ফলাফল সংগ্রহ করে।

সেটআপ:
1. Python 3.9 বা তার পরের সংস্করণ ইনস্টল করুন।
2. এই ফোল্ডারে টার্মিনাল/কমান্ড প্রম্পট খুলুন।
3. প্রয়োজনীয় প্যাকেজ ইনস্টল করুন:
   pip install -r requirements.txt
4. main.py ফাইল খুলুন।
5. LINE 12 and 22 -এ PASTE_YOUR_TELEGRAM_BOT_TOKEN_HERE-এর জায়গায়
   BotFather থেকে পাওয়া Telegram Bot Token বসান।
6. বট চালু করুন:
   python main.py

Android/Termux:
1. Termux-এ Python ইনস্টল করুন:
   pkg update && pkg install python
2. ZIP Extract করে ফোল্ডারে প্রবেশ করুন।
3. চালান:
   pip install -r requirements.txt
   python main.py

ব্যবহার:
- Telegram-এ বটের /start চাপুন।
- যে অ্যাপ/সফটওয়্যার/তথ্য খুঁজবেন, সেটি লিখে পাঠান।

গুরুত্বপূর্ণ:
- কোনো Gemini বা অন্য AI API Key লাগবে না।
- Telegram Bot Token অবশ্যই লাগবে।
- এটি সার্চ রেজাল্ট দেখায়; AI-এর মতো নিজে থেকে তথ্য যাচাই বা
  কথোপকথন করে না।
- DuckDuckGo-এর পেজ/নীতিমালা/HTML পরিবর্তন হলে সার্চ কোড আপডেট
  করতে হতে পারে।
- সার্চ ফলাফলের লিংকে যাওয়ার আগে সাইটের নিরাপত্তা যাচাই করুন।
