# رفع التطبيق على GitHub ونشره

يشرح هذا الدليل إنشاء المستودع `infosec-fundamentals` ورفعه من VS Code ونشره على GitHub Pages، ثم رفع التحديثات بعدها.

## أولاً: إنشاء المستودع
1. ادخل إلى GitHub، ثم **New repository**.
2. الاسم: `infosec-fundamentals`. والظهور: **Public**، لأن GitHub Pages في الحساب المجاني تعمل مع المستودعات العامة.
3. لا تُضف ملف README ولا `.gitignore` ولا رخصة، فهي في المجلد.
4. **Create repository**.

> إن اخترت اسماً آخر للمستودع، فعدّل `repo` و`site` في `content/config.json` وأعد البناء (`python3 tools/build.py`) قبل الرفع، لأن رموز QR والروابط القصيرة تُبنى على عنوان الموقع.

## ثانياً: الرفع من VS Code
افتح المجلد في VS Code (File ثم Open Folder)، ثم افتح الطرفية (Terminal ثم New Terminal) ونفّذ:

```
git init
git add .
git commit -m "الإصدار 1.0.0"
git branch -M main
git remote add origin https://github.com/aabdalaal/infosec-fundamentals.git
git push -u origin main
```

أو من واجهة VS Code: لوحة **Source Control**، ثم **Initialize Repository**، ثم اكتب رسالة الإيداع واضغط **Commit**، ثم **Publish Branch** واختر المستودع العام.

> الملف `.gitignore` يستبعد المجلدين `book/` (نص الفصول الكامل المصدَّر من الكتاب) و`content/ar/` (ما يُستخرج منه)، فلا يُرفعان إلى المستودع العام. وما يصل إلى المستودع من نص الكتاب هو ما يعرضه التطبيق للطالب في `index.html`، وترجمته الإنجليزية في `content/en/`.

## ثالثاً: تفعيل GitHub Pages
1. في المستودع: **Settings**، ثم **Pages**.
2. **Source:** Deploy from a branch. **Branch:** `main`، والمجلد `/ (root)`، ثم **Save**.
3. بعد دقيقة أو دقيقتين يعمل الموقع على:
   https://aabdalaal.github.io/infosec-fundamentals/

## رابعاً: التحقق بعد النشر
- افتح الرابط وتنقّل بين الفصول، وبدّل اللغة من «حسابي».
- افتح معمل فصل، وامسح رمز QR في بطاقته من الشاشة بهاتف: يجب أن يفتح صفحة معمل الفصل نفسه.
- جرّب رابطاً قصيراً مباشرة، مثل: https://aabdalaal.github.io/infosec-fundamentals/l/06/
- ثبّت التطبيق على الهاتف، ثم افتحه في وضع الطيران: يجب أن يعمل كاملاً، ومعه الروابط القصيرة.

## خامساً: رفع تحديث
بعد كل بناء جديد (انظر `docs/تحديث-المحتوى-بعد-مراجعة-الكتاب.md`):

```
git add .
git commit -m "الإصدار 1.0.1: تصحيحات الفصل الثالث"
git push
```

يتغيّر اسم ذاكرة عامل الخدمة مع كل بناء، فيصل التحديث إلى الطلبة عند أول فتح متصل، ويظهر عند الفتح الذي يليه. ويستطيع الطالب فرضه من «حسابي» بزر «سحب آخر نسخة من GitHub».
