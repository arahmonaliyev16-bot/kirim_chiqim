import polib
import os

# Til ro'yxati
languages = ['uz', 'ru', 'en']

for lang in languages:
    po_path = os.path.join('../locale', lang, 'LC_MESSAGES', 'django.po')
    mo_path = os.path.join('../locale', lang, 'LC_MESSAGES', 'django.mo')

    if os.path.exists(po_path):
        po = polib.pofile(po_path)
        po.save_as_mofile(mo_path)
        print(f"{lang} .mo fayl yaratildi")
    else:
        print(f"{lang} uchun .po fayl topilmadi: {po_path}")
