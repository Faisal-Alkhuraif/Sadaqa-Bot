# بوت دعاء اليوم، صدقة جارية

البوت يشتغل كل يوم الساعة 8 الصبح بتوقيت الرياض على GitHub Actions، ياخذ دعاء بكرة من `duas.txt`، ويجدوله في Buffer بحيث ينزل اليوم الثاني على حساب X بعد صلاة العصر بعشرين دقيقة (حسب تقويم أم القرى للرياض). كل شي مجاني: GitHub Actions مجاني، و Buffer المجاني يسمح بالنشر عن طريق الـ API.

## الملفات
- `duas.txt` الأدعية، كل سطر دعاء. الخاتمة تنضاف تلقائيا.
- `post.py` السكربت.
- `.github/workflows/daily-dua.yml` الجدولة اليومية.

## الخطوات

### 1. مفتاح Buffer
1. ادخل buffer.com وتأكد ان حساب X مربوط عندك.
2. من إعدادات الحساب افتح قسم API وسو مفتاح جديد (API key).
3. انسخ المفتاح وخله عندك، لا ترسله لأحد ولا تحطه في أي ملف.

### 2. مستودع GitHub
1. ادخل github.com وسو حساب لو ما عندك.
2. فوق يمين اضغط + ثم New repository.
3. الاسم مثلا `sadaqa-bot`، واختر **Private**، ثم Create repository.
4. اضغط "uploading an existing file" وارفع `post.py` و `duas.txt`، ثم Commit changes.
5. اضغط Add file ثم Create new file، واكتب في خانة الاسم بالضبط:
   `.github/workflows/daily-dua.yml`
   والصق محتوى ملف `daily-dua.yml` (نسخة منه موجودة جنب الملفات)، ثم Commit changes.

### 3. حفظ المفتاح كسر
1. في المستودع: Settings ثم Secrets and variables ثم Actions.
2. New repository secret.
3. Name: `BUFFER_API_KEY`، و Secret: الصق مفتاح Buffer هنا فقط.
4. Add secret.

### 4. التجربة
1. افتح تبويب Actions، واختر "دعاء اليوم"، ثم Run workflow وخل "تجربة بدون نشر" مفعل، ثم Run.
2. افتح التشغيل وشوف السجل: يطلع لك نص التغريدة ووقتها.
3. شغله مرة ثانية بدون علامة التجربة، وتأكد في Buffer ان التغريدة صارت مجدولة.

بعدها يشتغل لحاله كل يوم.

## تعديلات
- لتغيير الصلاة: في ملف الـ workflow غير `PRAYER: Asr` الى Fajr او Dhuhr او Maghrib او Isha.
- لتغيير المدينة: غير `CITY` و `COUNTRY`.
- لإضافة أدعية: أضف أسطر جديدة في `duas.txt`.
