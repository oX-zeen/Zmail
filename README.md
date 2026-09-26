# Zmail

<div align="center">

**مساحة بريد احترافية وسريعة وآمنة لنظام Windows**<br>
**A fast, private, bilingual IMAP workspace for Windows**

![Version](https://img.shields.io/badge/version-9.4-E2B23C?style=flat-square&labelColor=111827)
![Platform](https://img.shields.io/badge/platform-Windows-38BDF8?style=flat-square&labelColor=111827)
![Python](https://img.shields.io/badge/Python-3.14-20C997?style=flat-square&labelColor=111827)
![Tests](https://img.shields.io/badge/tests-22%20passing-20C997?style=flat-square&labelColor=111827)

</div>

![Zmail dashboard](docs/images/zmail-dashboard.png)

## العربية

### عن المشروع

**Zmail** هو برنامج سطح مكتب لإدارة عدة حسابات بريد من مكان واحد باستخدام بروتوكول IMAP. صُمم بواجهة داكنة حديثة وهوية كحلية وذهبية، ويدعم العربية والإنجليزية مع الحفاظ على اتجاه عناوين البريد من اليسار إلى اليمين.

يركز المشروع على السرعة والخصوصية: قائمة البريد تحمّل العناوين فقط، محتوى الرسالة يُحمّل عند اختياره، وكلمات المرور تُشفّر محليًا باستخدام Windows DPAPI.

### أهم المميزات

- إدارة عدة حسابات بريد داخل مساحة عمل واحدة.
- تبديل فوري بين العربية والإنجليزية مع حفظ اللغة المختارة.
- اكتشاف تلقائي لإعدادات IMAP لأكثر من 130 دومين عالمي وإقليمي.
- دعم الخوادم والدومينات المخصصة مع إمكانية إدخال خادم IMAP يدويًا.
- اختبار الاتصال الآمن قبل حفظ الحساب وعرض وقت آخر مزامنة.
- تحميل رؤوس الرسائل على دفعات بدون تنزيل محتوى الصندوق كاملًا.
- تحميل صفحات إضافية باستخدام **Load more** بدون إعادة تنزيل الرسائل السابقة.
- بحث محلي سريع وبحث متقدم على خادم البريد بالمرسل والعنوان والنص والتاريخ وحالة القراءة.
- عارض HTML داخلي يحافظ على تنسيق الرسالة مع تعطيل JavaScript والنماذج والمحتوى النشط.
- تحميل الصور الخارجية وصور CID المرفقة داخل الرسالة.
- مدير مرفقات لحفظ ملف واحد أو كل الملفات ومعاينة الأنواع الآمنة.
- ذاكرة LRU للرسائل المفتوحة حديثًا بحد أقصى 40 رسالة و64MB.
- اختصارات النسخ واللصق والبحث تعمل مع تخطيط لوحة المفاتيح العربي والإنجليزي.
- مركز مساعدة ثنائي اللغة يشرح إعداد كلمات مرور التطبيقات لمزودي البريد المختلفين.
- ملف تشغيل Windows مستقل؛ لا يحتاج Python أو مجلد `_internal`.

### التشغيل للمستخدم النهائي

1. افتح صفحة [Releases](../../releases/latest).
2. حمّل `Zmail.exe`.
3. شغّل الملف مباشرة؛ لا يلزم تثبيت Python أو نقل أي ملفات إضافية.
4. اضغط **Add account / إضافة حساب**.
5. أدخل البريد وكلمة المرور المناسبة للمزود، ثم استخدم **Test connection** قبل الحفظ.

> قد يتطلب Google وYahoo وApple وبعض المزودين **App Password** بدل كلمة مرور الحساب الأساسية. افتح مركز المساعدة داخل Zmail لمعرفة الخطوات الخاصة بكل مزود.

### طريقة الاستخدام

1. اختر الحساب من الشريط الجانبي واضغط **Connect selected account**.
2. اختر مجلد البريد المطلوب مثل `INBOX`.
3. استخدم البحث السريع لتصفية الرسائل المحمّلة، أو **Advanced Search** للبحث مباشرة على الخادم.
4. اختر رسالة لمعاينة محتواها النصي.
5. اضغط **Full email view** لفتح رسالة HTML داخل البرنامج.
6. استخدم **Attachments** لمعاينة المرفقات أو حفظها.
7. اضغط **Load more** لتحميل الصفحة التالية فقط.

### اختصارات لوحة المفاتيح

| الاختصار | الوظيفة |
|---|---|
| `F5` | تحديث المجلد الحالي |
| `Ctrl+F` | الانتقال إلى البحث السريع |
| `Ctrl+N` | إضافة حساب جديد |
| `Ctrl+C / V / X / A` | نسخ، لصق، قص، وتحديد الكل بالعربية أو الإنجليزية |
| نقر مزدوج على الرسالة | فتح عارض HTML الداخلي |

### الخصوصية والأمان

- تُحفظ الحسابات في `%USERPROFILE%\.zmail\accounts.json`.
- كلمات المرور محمية بواسطة **Windows DPAPI** ومرتبطة بمستخدم Windows الحالي.
- لا يحتوي المستودع على حسابات أو كلمات مرور أو ملفات إعدادات شخصية.
- يتم فتح مجلدات IMAP للقراءة فقط افتراضيًا.
- عارض HTML يحذف السكربتات والنماذج و`iframe` والمحتوى التنفيذي.
- لا يرسل العارض قيمة Referrer عند تحميل الصور الخارجية.
- تحميل الصور الخارجية قد يكشف عنوان IP لخادم الصورة؛ هذه طبيعة الصور البعيدة داخل البريد.
- عند فشل المصادقة لا يكرر البرنامج كلمة المرور على عدة خوادم لتقليل احتمالات قفل الحساب.

### الأداء

- جلب عناوين البريد في طلبات مجمعة تصل إلى 50 رسالة.
- عدم تنزيل جسم الرسالة أو مرفقاتها داخل جدول الصندوق.
- عامل IMAP واحد متسلسل يمنع تعارض العمليات على الاتصال.
- إلغاء النتائج القديمة حتى لا تستبدل نتائج الحساب أو المجلد الحالي.
- بحث محلي مؤجل قليلًا لتجنب إعادة الفلترة مع كل ضغطة بسرعة.
- سقف مزدوج للذاكرة المؤقتة: عدد الرسائل وإجمالي الحجم.

## التثبيت والتطوير

### المتطلبات

- Windows 10 أو Windows 11.
- Python 3.14 للتطوير فقط.
- حساب بريد يدعم IMAP.

### تشغيل المشروع من المصدر

```powershell
git clone https://github.com/AO-SD/Zmail.git
cd Zmail
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

### تشغيل الاختبارات

```powershell
python -m unittest discover -s tests -v
```

المشروع يحتوي حاليًا على 22 اختبارًا تغطي اكتشاف الخوادم، البحث المتقدم، كفاءة IMAP، تشفير البيانات، المرفقات، أمان HTML، اتجاه البريد، واختصارات لوحة المفاتيح.

### بناء ملف Windows مستقل

```powershell
.\build.ps1
```

الناتج هو:

```text
dist\Zmail.exe
```

وهو ملف مستقل بنظام PyInstaller One-File، ويمكن إرساله بدون مجلد `_internal`.

## بنية المشروع

```text
Zmail/
├── main.py                    # نقطة تشغيل البرنامج
├── build.ps1                 # الاختبارات وبناء ملف Windows
├── Zmail.spec                # إعداد PyInstaller One-File
├── requirements.txt          # المكتبات المطلوبة
├── version_info.txt          # بيانات إصدار Windows
├── tests/
│   └── test_core.py          # اختبارات الوحدة والأمان والأداء
└── zeenmail/
    ├── app.py                # الواجهة والنوافذ والمهام الخلفية
    ├── models.py             # نماذج الحسابات والرسائل والبحث
    ├── imap_client.py        # اتصال IMAP والجلب والبحث
    ├── rendering.py          # تنظيف وعرض HTML والنصوص
    ├── storage.py            # التخزين الذري وتشفير DPAPI
    └── help_content.py       # محتوى المساعدة وإعدادات المزودين
```

## القيود الحالية والخطة القادمة

- البرنامج مخصص لـWindows حاليًا لأن تشفير كلمات المرور يعتمد على DPAPI.
- تسجيل الدخول الحالي يعتمد على كلمة المرور أو App Password؛ دعم OAuth2 لـGoogle وMicrosoft مخطط له بعد تسجيل التطبيق والحصول على Client IDs الرسمية.
- الإرسال عبر SMTP، الإشعارات، والعمل دون اتصال ليست ضمن الإصدار الحالي.

## English summary

Zmail is a Windows-first multi-account IMAP client with a modern dark interface, instant Arabic/English switching, batched header loading, server-side advanced search, a sanitized internal HTML viewer, attachment management, and DPAPI-protected local credentials.

Run `python main.py` for development, `python -m unittest discover -s tests -v` for tests, or `.\build.ps1` to produce a standalone `dist\Zmail.exe`.

## Acknowledgement

**Sponsored by Zeen Community.**

## License

Copyright © 2026 Zmail. All rights reserved. No license is granted unless a separate license file is added to this repository.
