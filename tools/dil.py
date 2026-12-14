# Widget'taki tum yazilar: (Turkce, English)
STR = {
    # ini
    'Title': ('Alışkanlıklarım', 'My Habits'),
    'Settings': ('Ayarlar', 'Settings'),
    'Minimize': ('Küçült', 'Hide'),
    'ModeTip': ('Koyu / açık mod', 'Dark / light mode'),
    'Tooltip': ('Tıkla, bugünü işaretle', 'Click to tick today'),
    'Last7': ('son 7 gün', 'last 7 days'),
    'Streak': ('gün seri', 'day streak'),
    'Back': ('‹ Alışkanlıklara dön', '‹ Back to habits'),
    'MyHabits': ('Alışkanlıkların', 'Your habits'),
    'EditInfo': ("İsme dokun, yaz, Enter'a bas. Sağdaki kutu günlük hedef: 8 kez dersen her dokunuş bir sayar.",
                 'Tap a name, type, press Enter. The box on the right is the daily goal: with 8× each tap counts one.'),
    'Times': ('{n} kez', '{n}×'),
    'GoalTip': ('Günlük hedef', 'Daily goal'),
    'MinusTip': ('Bir azalt', 'One less'),
    'AddNew': ('+ yeni alışkanlık ekle', '+ add a new habit'),
    'DelTip': ('Sil', 'Delete'),
    'Look': ('Görünüm', 'Look'),
    'Colour': ('Renk', 'Colour'),
    'Style': ('Tasarım', 'Style'),
    'Pastel': ('Pastel', 'Pastel'),
    'Sade': ('Sade', 'Minimal'),
    'Mode': ('Mod', 'Mode'),
    'Light': ('Açık', 'Light'),
    'Dark': ('Koyu', 'Dark'),
    'Bob': ('Kenarda sallanma', 'Gentle bobbing'),
    'Language': ('Dil', 'Language'),
    'Size': ('Boyut', 'Size'),
    'LangName': ('Türkçe', 'English'),
    'On': ('Açık', 'On'),
    'Off': ('Kapalı', 'Off'),
    'Tip': ('İpucu: dünü unuttuysan küçük noktasına dokunman yeter.', 'Tip: forgot yesterday? Just tap its little dot.'),
    'TabToday': ('Bugün', 'Today'),
    'Tab21': ('21 gün', '21 days'),
    'ChHead': ('21 gün kuralı', 'The 21-day rule'),
    'ChInfo': ('Her nokta bir gün. Yaptığın günün noktasına dokun, 21 günü doldur!', 'Each dot is a day. Tap the dot of every day you did it, fill all 21!'),
    'ChNew': ('+ 21 günlük yeni hedef başlat (ör. Sigarasız gün)', '+ start a new 21-day goal (e.g. Smoke-free day)'),
    'ChDays': ('gün tamam', 'days done'),
    'ChRestart': ('baştan başla', 'start over'),
    'ChDel': ('sil', 'delete'),
    'ChEarlier': ('Başlangıcı bir gün geri al (önceden başladıysan)', 'Move the start one day back (if you began earlier)'),
    'ChLater': ('Başlangıcı bir gün ileri al', 'Move the start one day forward'),
    'ChSure': ('emin misin?', 'sure?'),
    # lua
    'DateFmt': ('{d} {M}, {W}', '{W}, {M} {d}'),
    'Progress': ('Bugün {n}/{t} tamam', '{n}/{t} done today'),
    'Msg0': ('Haydi, ilk tiki atalım!', "Let's get the first tick!"),
    'Msg1': ('Güzel gidiyorsun!', 'Nice going!'),
    'Msg2': ('Az kaldı, bitir şunu!', 'Almost there!'),
    'Msg3': ('Hepsi tamam, harikasın!', 'All done, you are amazing!'),
    'Empty': ("Henüz alışkanlık yok. Ayarlar'dan ekleyebilirsin.", 'No habits yet. Add some in Settings.'),
    'Best': ('En uzun seri: {b} gün', 'Longest streak: {b} days'),
    'DelArm': ('Sil?', 'Delete?'),
    'DelHint': ('Silmek için × işaretine bir daha bas. Geçmişi de silinir.', 'Tap × again to delete. Its history goes too.'),
    'Full': ('En fazla 6 alışkanlık olabilir.', 'You can have up to 6 habits.'),
    'ChStart': ('{d} {m} başladı', 'started {m} {d}'),
    'ChDay': ('Bugün {d}. gün', 'Today is day {d}'),
    'ChStreak': ('{n} gündür üst üste', '{n} days in a row'),
    'ChDone': ('Tamamlandı, harikasın!', 'Completed, amazing!'),
    'ChOver': ('21 gün bitti, baştan başla?', '21 days are up, start over?'),
    # varsayilan aliskanliklar (ilk acilista)
    'Def1': ('Su iç (bardak)', 'Drink water (glasses)'),
    'Def2': ('Kitap oku', 'Read a book'),
    'Def3': ('Spor yap', 'Exercise'),
    'Def4': ('Erken uyu', 'Sleep early'),
}
MONTHS = (['Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran', 'Temmuz', 'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık'],
          ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'])
# Sunday first (Lua os.date wday)
DAYS = (['Pazar', 'Pazartesi', 'Salı', 'Çarşamba', 'Perşembe', 'Cuma', 'Cumartesi'],
        ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'])
MON_SHORT = (['Oca', 'Şub', 'Mar', 'Nis', 'May', 'Haz', 'Tem', 'Ağu', 'Eyl', 'Eki', 'Kas', 'Ara'],
             ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'])
DAY_MINI = (['Pz', 'Pt', 'Sa', 'Ça', 'Pe', 'Cu', 'Ct'], ['Su', 'Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa'])


def inc(lang):
    i = 0 if lang == 'tr' else 1
    out = ['[Variables]']
    out += [f'T_{k}={v[i]}' for k, v in STR.items()]
    for n, arr in [('M', MONTHS), ('MS', MON_SHORT), ('D', DAYS), ('DM', DAY_MINI)]:
        out += [f'T_{n}{j}={x}' for j, x in enumerate(arr[i], 1)]
    return '\n'.join(out) + '\n'
