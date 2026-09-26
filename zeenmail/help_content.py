from __future__ import annotations

from .models import IMAP_BY_DOMAIN, imap_candidates


HELP_TOPICS = {
    "start": {
        "title": {"en": "Getting started", "ar": "البدء السريع"},
        "summary": {"en": "Add, connect, search and read mail", "ar": "إضافة الحساب والاتصال وقراءة الرسائل"},
        "url": "",
        "body": {
            "en": """QUICK START

1. Select Add account.
2. Enter the full email address. The display name is optional.
3. In Password, use the provider's app password when required. Do not paste a temporary two-step verification code.
4. Leave Custom IMAP server empty. Zmail recognizes many providers and also tries imap.your-domain and mail.your-domain for company domains.
5. Keep port 993 unless your provider explicitly documents another SSL/TLS port.
6. Save, select the account, then select Connect selected account.
7. Choose a folder, search locally, or use Load more to fetch the next page.

Double-click a message to open its sanitized HTML view. Remote tracking images, scripts and forms are blocked. F5 refreshes the inbox, Ctrl+F focuses search, and Ctrl+N opens Add account.

Your credentials are encrypted with Windows DPAPI and can only be decrypted by the same Windows user account.""",
            "ar": """البدء السريع

1. اضغط إضافة حساب.
2. اكتب عنوان البريد كاملًا. اسم العرض اختياري.
3. في خانة كلمة المرور استخدم كلمة مرور التطبيق إذا كان مزود البريد يطلبها. لا تستخدم كود التحقق المؤقت.
4. اترك خادم IMAP المخصص فارغًا. يتعرف Zmail على عدد كبير من المزودين، ويجرب أيضًا imap.domain و mail.domain لدومينات الشركات.
5. اترك المنفذ 993 إلا إذا ذكر مزود البريد منفذ SSL/TLS مختلفًا.
6. احفظ الحساب، حدده، ثم اضغط الاتصال بالحساب المحدد.
7. اختر المجلد، وابحث، أو استخدم تحميل المزيد لجلب الصفحة التالية.

انقر مرتين على أي رسالة لفتح نسخة HTML آمنة. يتم حجب صور التتبع الخارجية والسكربتات والنماذج. زر F5 للتحديث، وCtrl+F للبحث، وCtrl+N لإضافة حساب.

بيانات الدخول مشفّرة بواسطة Windows DPAPI ولا يستطيع فكها إلا نفس مستخدم Windows.""",
        },
    },
    "features": {
        "title": {"en": "Features", "ar": "مميزات Zmail"},
        "summary": {"en": "What Zmail can do", "ar": "كل ما يقدمه البرنامج"},
        "url": "",
        "body": {
            "en": """MAIN FEATURES

• Manage many mailboxes from one workspace.
• Import accounts in bulk using email:password or name,email,password.
• Fast header-only inbox loading; full bodies are fetched only when opened.
• True paged loading, debounced search and a 40-message fast cache.
• Folder selection, unread highlighting and readable message preview.
• Safe HTML export/opening with active content and remote trackers removed.
• English and Arabic interface with email addresses kept left-to-right.
• Automatic IMAP settings for many global and regional providers.
• Automatic fallback for custom domains, plus manual server override.
• Passwords encrypted locally with Windows DPAPI and atomic data files.

Zmail currently reads mail over IMAP in read-only mode. It does not send, delete or move messages on the server.""",
            "ar": """المميزات الرئيسية

• إدارة عدد كبير من صناديق البريد من مساحة واحدة.
• استيراد جماعي بصيغة email:password أو name,email,password.
• تحميل سريع لعناوين الرسائل فقط، ولا يتم جلب المحتوى الكامل إلا عند فتح الرسالة.
• صفحات تحميل حقيقية، وبحث سريع، وذاكرة مؤقتة لآخر 40 رسالة.
• اختيار المجلد وإظهار غير المقروء ومعاينة واضحة للرسائل.
• فتح وحفظ HTML بعد إزالة السكربتات وصور التتبع الخارجية.
• واجهة عربية وإنجليزية مع تثبيت اتجاه البريد من اليسار لليمين.
• إعدادات IMAP تلقائية لعشرات المزودين العالميين والمحليين.
• اكتشاف تلقائي لدومينات الشركات مع إمكانية كتابة الخادم يدويًا.
• تشفير كلمات المرور محليًا بواسطة Windows DPAPI وحفظ آمن للملفات.

Zmail يقرأ البريد حاليًا عبر IMAP بوضع القراءة فقط، ولا يرسل أو يحذف أو ينقل الرسائل على الخادم.""",
        },
    },
    "google": {
        "title": {"en": "Google / Gmail", "ar": "Google / Gmail"},
        "summary": {"en": "Requires a 16-digit app password", "ar": "يحتاج كلمة مرور تطبيق من 16 رمزًا"},
        "domains": ("gmail.com", "googlemail.com"),
        "url": "https://support.google.com/accounts/answer/185833",
        "body": {
            "en": """GMAIL SETUP

Server: imap.gmail.com   •   Port: 993   •   SSL/TLS: Yes

1. Open your Google Account and enable 2-Step Verification.
2. Open App passwords in Google Account security.
3. Create a password for an app named Zmail.
4. Google shows a 16-character password once. Paste that value into Zmail's Password field; spaces may be removed.
5. Save the account and connect.

Do not use your normal Google password or a six-digit verification code. Google says App passwords are available only after 2-Step Verification. The option may be unavailable for Advanced Protection, security-key-only 2SV, or some work/school accounts. Changing the main Google password revokes existing app passwords.""",
            "ar": """إعداد Gmail

الخادم: imap.gmail.com   •   المنفذ: 993   •   التشفير: SSL/TLS

1. افتح حساب Google وفعّل التحقق بخطوتين.
2. افتح كلمات مرور التطبيقات من إعدادات أمان حساب Google.
3. أنشئ كلمة مرور لتطبيق باسم Zmail.
4. سيظهر رمز مكوّن من 16 حرفًا مرة واحدة. انسخه في خانة كلمة المرور داخل Zmail، ويمكن حذف المسافات.
5. احفظ الحساب ثم اتصل به.

لا تستخدم كلمة مرور Google العادية ولا كود التحقق المكوّن من 6 أرقام. تذكر Google أن كلمات مرور التطبيقات تظهر بعد تفعيل التحقق بخطوتين، وقد لا تظهر للحماية المتقدمة أو للحسابات المؤسسية أو عند استخدام مفتاح أمان فقط. تغيير كلمة مرور Google يلغي كلمات مرور التطبيقات القديمة.""",
        },
    },
    "yahoo": {
        "title": {"en": "Yahoo Mail", "ar": "Yahoo Mail"},
        "summary": {"en": "Generate a third-party app password", "ar": "أنشئ كلمة مرور لتطبيق خارجي"},
        "domains": ("yahoo.com", "yahoo.co.uk", "yahoo.ca", "yahoo.com.au", "yahoo.co.in", "yahoo.in", "yahoo.fr", "yahoo.de", "yahoo.es", "yahoo.it", "yahoo.co.jp", "ymail.com", "rocketmail.com"),
        "url": "https://help.yahoo.com/kb/account/generate-manage-third-party-passwords-sln15241.html",
        "body": {
            "en": """YAHOO SETUP

Server: imap.mail.yahoo.com   •   Port: 993   •   SSL/TLS: Yes

1. Sign in to Yahoo Account Security in a normal browser window.
2. Under External connections, select Create app password.
3. Name it Zmail, generate the password and copy it.
4. Paste the generated value into Zmail instead of your normal Yahoo password.

Yahoo may restrict app-password creation for a new browser or account. Its official help recommends using a browser you have used to sign in for several days and avoiding Incognito mode. An app password remains active until you delete it.""",
            "ar": """إعداد Yahoo

الخادم: imap.mail.yahoo.com   •   المنفذ: 993   •   التشفير: SSL/TLS

1. سجّل الدخول إلى صفحة أمان حساب Yahoo من نافذة متصفح عادية.
2. من External connections اختر Create app password.
3. اكتب اسم Zmail ثم أنشئ كلمة المرور وانسخها.
4. الصق القيمة التي أنشأها Yahoo داخل Zmail بدل كلمة مرور الحساب العادية.

قد يمنع Yahoo إنشاء كلمة مرور التطبيق من متصفح أو حساب جديد. توصي صفحة المساعدة الرسمية باستخدام متصفح استعملته لتسجيل الدخول عدة أيام وتجنب وضع التصفح الخفي. تظل كلمة مرور التطبيق فعالة إلى أن تحذفها.""",
        },
    },
    "aol": {
        "title": {"en": "AOL / Verizon", "ar": "AOL / Verizon"},
        "summary": {"en": "Use an AOL app password", "ar": "استخدم كلمة مرور تطبيق AOL"},
        "domains": ("aol.com", "aim.com", "verizon.net"),
        "url": "https://help.aol.com/",
        "body": {
            "en": """AOL SETUP

Server: imap.aol.com   •   Port: 993   •   SSL/TLS: Yes

Open AOL Account Security, find the option to generate/manage app passwords, create one named Zmail and use the generated password in Zmail. Verizon mailboxes that were migrated to AOL use the same AOL IMAP server.

If the app-password option is unavailable, confirm the account recovery phone/email and use AOL's official sign-in troubleshooting. Never paste a temporary verification code into the Password field.""",
            "ar": """إعداد AOL

الخادم: imap.aol.com   •   المنفذ: 993   •   التشفير: SSL/TLS

افتح صفحة أمان حساب AOL وابحث عن إنشاء أو إدارة كلمات مرور التطبيقات، ثم أنشئ كلمة باسم Zmail واستخدمها داخل البرنامج. حسابات Verizon التي تم نقلها إلى AOL تستخدم نفس خادم AOL.

إذا لم يظهر الاختيار، تأكد من رقم الهاتف وبريد الاسترداد واستخدم خطوات حل تسجيل الدخول الرسمية من AOL. لا تضع كود التحقق المؤقت في خانة كلمة المرور.""",
        },
    },
    "apple": {
        "title": {"en": "Apple iCloud Mail", "ar": "Apple iCloud Mail"},
        "summary": {"en": "Requires an app-specific password", "ar": "يحتاج كلمة مرور خاصة بالتطبيق"},
        "domains": ("icloud.com", "me.com", "mac.com"),
        "url": "https://support.apple.com/102654",
        "body": {
            "en": """ICLOUD SETUP

Server: imap.mail.me.com   •   Port: 993   •   SSL/TLS: Yes

1. Make sure two-factor authentication is enabled for your Apple Account.
2. Sign in at account.apple.com.
3. Open Sign-In and Security, then App-Specific Passwords.
4. Generate a password named Zmail and paste it into Zmail.

Apple allows multiple active app-specific passwords. Resetting or changing the main Apple Account password revokes all of them, so generate a new one afterward.""",
            "ar": """إعداد iCloud

الخادم: imap.mail.me.com   •   المنفذ: 993   •   التشفير: SSL/TLS

1. تأكد من تفعيل المصادقة الثنائية لحساب Apple.
2. سجّل الدخول إلى account.apple.com.
3. افتح Sign-In and Security ثم App-Specific Passwords.
4. أنشئ كلمة مرور باسم Zmail والصقها داخل البرنامج.

تسمح Apple بعدة كلمات مرور خاصة بالتطبيقات. تغيير أو إعادة تعيين كلمة مرور حساب Apple الرئيسية يلغيها كلها، وستحتاج لإنشاء واحدة جديدة.""",
        },
    },
    "microsoft": {
        "title": {"en": "Microsoft mail", "ar": "بريد Microsoft"},
        "summary": {"en": "Outlook, Hotmail, Live and MSN", "ar": "Outlook وHotmail وLive وMSN"},
        "domains": ("outlook.com", "hotmail.com", "live.com", "msn.com"),
        "url": "https://support.microsoft.com/en-us/accounts-billing/manage/how-to-get-and-use-app-passwords",
        "body": {
            "en": """MICROSOFT SETUP

Server: outlook.office365.com   •   Port: 993   •   SSL/TLS: Yes

Microsoft's current Outlook.com documentation requires OAuth2 / Modern Authentication for IMAP. Zmail's current password-based connector may therefore be rejected even when the password is correct.

For a personal Microsoft account with two-step verification, Advanced security options may offer App passwords. Create one and try it in Zmail. Work/school accounts expose app passwords only when the administrator allows them.

If Microsoft still reports an authentication failure, the account requires OAuth2 and cannot be connected by this Zmail release. Do not repeatedly retry, because that can trigger a temporary account lock.""",
            "ar": """إعداد Microsoft

الخادم: outlook.office365.com   •   المنفذ: 993   •   التشفير: SSL/TLS

وثائق Outlook.com الحالية من Microsoft تشترط OAuth2 أو Modern Authentication لاتصال IMAP. لذلك قد يرفض Microsoft اتصال Zmail الحالي المعتمد على كلمة المرور حتى لو كانت صحيحة.

في الحساب الشخصي مع التحقق بخطوتين قد تجد App passwords داخل Advanced security options. أنشئ واحدة وجرّبها في Zmail. حسابات العمل أو الدراسة تعرض كلمات مرور التطبيقات فقط إذا سمح مسؤول المؤسسة بذلك.

إذا استمر خطأ المصادقة فالحساب يحتاج OAuth2 ولن يتصل بهذه النسخة من Zmail. لا تكرر المحاولة كثيرًا حتى لا يحدث قفل مؤقت للحساب.""",
        },
    },
    "gmx": {
        "title": {"en": "GMX / WEB.DE / mail.com", "ar": "GMX / WEB.DE / mail.com"},
        "summary": {"en": "Enable IMAP and create an app password", "ar": "فعّل IMAP وأنشئ كلمة مرور تطبيق"},
        "domains": ("gmx.com", "gmx.net", "gmx.de", "gmx.at", "gmx.ch", "web.de", "mail.com"),
        "url": "https://support.gmx.com/security/2fa/application-specific-passwords.html",
        "body": {
            "en": """GMX FAMILY SETUP

GMX.com: imap.gmx.com   •   GMX Europe: imap.gmx.net
WEB.DE: imap.web.de     •   mail.com: imap.mail.com
Port: 993               •   SSL/TLS: Yes

First enable POP3/IMAP access in the mailbox settings. If two-factor authentication is enabled, open Profile → Security Options → Manage application-specific passwords → Create new application-specific password. Name it Zmail and copy it immediately; GMX displays it only once.

Some mail.com plans do not include IMAP. If the setting is missing, check the features of the account's plan on the official site.""",
            "ar": """إعداد عائلة GMX

GMX.com: imap.gmx.com   •   GMX الأوروبي: imap.gmx.net
WEB.DE: imap.web.de     •   mail.com: imap.mail.com
المنفذ: 993             •   التشفير: SSL/TLS

فعّل الوصول عبر POP3/IMAP من إعدادات صندوق البريد أولًا. إذا كانت المصادقة الثنائية مفعلة، افتح Profile ثم Security Options ثم Manage application-specific passwords وأنشئ كلمة جديدة باسم Zmail. انسخها فورًا لأن GMX يعرضها مرة واحدة فقط.

بعض خطط mail.com لا توفر IMAP. إذا لم تجد الاختيار فتحقق من مميزات خطة الحساب على الموقع الرسمي.""",
        },
    },
    "domains": {
        "title": {"en": "More supported domains", "ar": "دومينات إضافية مدعومة"},
        "summary": {"en": "Global and regional automatic settings", "ar": "إعدادات تلقائية عالمية ومحلية"},
        "url": "",
        "body": {
            "en": """AUTOMATIC DOMAIN SUPPORT

Zmail includes automatic settings for more than 100 domains, including:

• Zoho: zoho.com, zohomail.com, zoho.eu
• Yandex: yandex.com, yandex.ru, ya.ru
• Fastmail: fastmail.com, fastmail.fm, sent.com
• Mail.ru: mail.ru, inbox.ru, list.ru, bk.ru, internet.ru
• Rambler: rambler.ru, lenta.ru, autorambler.ru, myrambler.ru, ro.ru
• Poland: onet.pl, op.pl, wp.pl, interia.pl, poczta.fm, gazeta.pl, o2.pl, tlen.pl
• France/Germany: orange.fr, wanadoo.fr, free.fr, laposte.net, sfr.fr, t-online.de
• US/UK/Australia: Comcast, AT&T, SBCGlobal, BellSouth, BT, Virgin Media, Telstra/BigPond
• Asia: Naver, Daum, Hanmail, QQ, 163, 126, Yeah.net, Sina
• Europe: Seznam, Email.cz, Centrum, Libero, Virgilio, Tiscali, Aruba, ABV, Ukr.net, i.ua, Inbox.lv, KPN and Ziggo
• Firstmail: firstmail.ltd

For providers that offer two-factor authentication, use an app-specific password when available. Otherwise use the mailbox password. You may need to enable IMAP in the provider's web settings.

Unknown company or hosting domains are accepted. Zmail tries imap.domain and then mail.domain only when the first host cannot be reached. You can override this from Edit → Custom IMAP server.

Proton Mail needs Proton Mail Bridge and Tuta does not provide standard IMAP; they cannot connect directly with a normal password.""",
            "ar": """دعم الدومينات التلقائي

يحتوي Zmail على إعدادات تلقائية لأكثر من 100 دومين، منها:

• Zoho: zoho.com وzohomail.com وzoho.eu
• Yandex: yandex.com وyandex.ru وya.ru
• Fastmail: fastmail.com وfastmail.fm وsent.com
• Mail.ru: mail.ru وinbox.ru وlist.ru وbk.ru وinternet.ru
• Rambler: rambler.ru وlenta.ru وautorambler.ru وmyrambler.ru وro.ru
• بولندا: onet.pl وop.pl وwp.pl وinteria.pl وpoczta.fm وgazeta.pl وo2.pl وtlen.pl
• فرنسا وألمانيا: orange.fr وwanadoo.fr وfree.fr وlaposte.net وsfr.fr وt-online.de
• أمريكا وبريطانيا وأستراليا: Comcast وAT&T وSBCGlobal وBellSouth وBT وVirgin Media وTelstra/BigPond
• آسيا: Naver وDaum وHanmail وQQ و163 و126 وYeah.net وSina
• أوروبا: Seznam وEmail.cz وCentrum وLibero وVirgilio وTiscali وAruba وABV وUkr.net وi.ua وInbox.lv وKPN وZiggo
• Firstmail: firstmail.ltd

إذا كان المزود يدعم المصادقة الثنائية فاستخدم كلمة مرور خاصة بالتطبيق عندما تكون متاحة، وإلا فاستخدم كلمة مرور صندوق البريد. قد تحتاج لتفعيل IMAP من إعدادات موقع المزود.

دومينات الشركات والاستضافات غير المسجلة مقبولة أيضًا. يجرب Zmail الخادم imap.domain ثم mail.domain فقط إذا تعذر الوصول للأول. ويمكنك كتابة الخادم الصحيح من تعديل الحساب ← خادم IMAP مخصص.

Proton Mail يحتاج برنامج Proton Mail Bridge، وTuta لا يوفر IMAP قياسيًا؛ لذلك لا يتصلان مباشرة بكلمة المرور العادية.""",
        },
    },
    "troubleshoot": {
        "title": {"en": "Connection troubleshooting", "ar": "حل مشاكل الاتصال"},
        "summary": {"en": "Fix login and IMAP errors", "ar": "حل أخطاء الدخول وIMAP"},
        "url": "",
        "body": {
            "en": """IF CONNECTION FAILS

1. Confirm that webmail login works with the same full email address.
2. Check whether the provider requires IMAP to be enabled in web settings.
3. If 2FA is enabled, generate an app password; never use the temporary OTP.
4. Create a fresh app password if the main account password was recently changed.
5. Confirm port 993 and SSL/TLS.
6. For a company domain, ask its administrator for the exact IMAP hostname and enter it in Edit account.
7. Microsoft/Exchange accounts may require OAuth2 and reject password-only IMAP.
8. Avoid repeated failed attempts; providers may temporarily lock the mailbox.

SECURITY

Use a unique app password when possible. Revoke it from the provider's security page if a device is lost or Zmail is no longer used. Zmail never needs the one-time verification code sent by SMS or an authenticator.""",
            "ar": """إذا فشل الاتصال

1. تأكد أن تسجيل الدخول من موقع البريد يعمل بنفس عنوان البريد الكامل.
2. تحقق هل يحتاج المزود لتفعيل IMAP من إعدادات الموقع.
3. إذا كانت المصادقة الثنائية مفعلة فأنشئ كلمة مرور تطبيق، ولا تستخدم كود OTP المؤقت.
4. أنشئ كلمة مرور تطبيق جديدة إذا غيرت كلمة مرور الحساب الرئيسية مؤخرًا.
5. تأكد من المنفذ 993 واتصال SSL/TLS.
6. في دومين شركة، اطلب اسم خادم IMAP الصحيح من المسؤول واكتبه في تعديل الحساب.
7. حسابات Microsoft وExchange قد تحتاج OAuth2 وترفض الاتصال بكلمة مرور فقط.
8. تجنب تكرار المحاولات الفاشلة حتى لا يقفل المزود الصندوق مؤقتًا.

الأمان

استخدم كلمة مرور تطبيق مستقلة كلما أمكن. ألغها من صفحة أمان المزود إذا فقدت الجهاز أو توقفت عن استخدام Zmail. البرنامج لا يحتاج أبدًا لكود التحقق المؤقت المرسل عبر SMS أو تطبيق المصادقة.""",
        },
    },
}


TOPIC_ORDER = ("start", "features", "google", "yahoo", "aol", "apple", "microsoft", "gmx", "domains", "troubleshoot")


def topic_for_email(email: str) -> tuple[str, str, bool]:
    """Return topic key, detected server and whether it is a registered domain."""
    domain = email.rsplit("@", 1)[-1].strip().lower() if "@" in email else ""
    if not domain:
        return "start", "", False
    for key, topic in HELP_TOPICS.items():
        if domain in topic.get("domains", ()):
            return key, IMAP_BY_DOMAIN.get(domain, ""), True
    candidates = imap_candidates(email)
    return "domains", candidates[0] if candidates else "", domain in IMAP_BY_DOMAIN
