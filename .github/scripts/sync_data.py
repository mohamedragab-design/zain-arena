import json,urllib.request,datetime,os,time,re
H='https://2.31.182.159/api/v1'
TZ='Africa/Cairo'
os.environ['TZ']=TZ
time.tzset()
def get(u):
    r=urllib.request.Request(u,headers={'User-Agent':'zainarena-site-sync'})
    return json.load(urllib.request.urlopen(r,timeout=30))
today=datetime.date.today().isoformat()
tom=(datetime.date.today()+datetime.timedelta(days=1)).isoformat()
TEAMS_AR={
    'AC Milan': 'ميلان', 'Inter': 'إنتر ميلان', 'Inter Milan': 'إنتر ميلان', 'Juventus': 'يوفنتوس',
    'Napoli': 'نابولي', 'Roma': 'روما', 'Lazio': 'لاتسيو', 'Fiorentina': 'فيورنتينا',
    'Atalanta': 'أتالانتا', 'Bologna': 'بولونيا', 'Torino': 'تورينو', 'Udinese': 'أودينيزي',
    'Genoa': 'جنوى', 'Como': 'كومو', 'Real Madrid': 'ريال مدريد', 'Barcelona': 'برشلونة',
    'Atletico Madrid': 'أتلتيكو مدريد', 'Sevilla': 'إشبيلية', 'Real Betis': 'ريال بيتيس', 'Valencia': 'فالنسيا',
    'Villarreal': 'فياريال', 'Athletic Club': 'أتلتيك بلباو', 'Athletic Bilbao': 'أتلتيك بلباو', 'Real Sociedad': 'ريال سوسيداد',
    'Celta Vigo': 'سيلتا فيغو', 'Getafe': 'خيتافي', 'Osasuna': 'أوساسونا', 'Elche': 'إلتشي',
    'Rayo Vallecano': 'رايو فايكانو', 'Espanyol': 'إسبانيول', 'Mallorca': 'مايوركا', 'Girona': 'جيرونا',
    'Alaves': 'ألافيس', 'Levante': 'ليفانتي', 'Malaga': 'مالقة', 'Deportivo La Coruna': 'ديبورتيفو لاكورونيا',
    'Racing Santander': 'راسينج سانتاندير', 'Manchester City': 'مانشستر سيتي', 'Manchester United': 'مانشستر يونايتد', 'Liverpool': 'ليفربول',
    'Arsenal': 'أرسنال', 'Chelsea': 'تشيلسي', 'Tottenham': 'توتنهام', 'Newcastle': 'نيوكاسل',
    'Aston Villa': 'أستون فيلا', 'Brighton': 'برايتون', 'West Ham': 'وست هام', 'Everton': 'إيفرتون',
    'Fulham': 'فولهام', 'Crystal Palace': 'كريستال بالاس', 'Nottingham Forest': 'نوتنغهام فورست', 'Bournemouth': 'بورنموث',
    'Brentford': 'برينتفورد', 'Wolves': 'وولفرهامبتون', 'Wolverhampton': 'وولفرهامبتون', 'Leeds': 'ليدز',
    'Burnley': 'بيرنلي', 'Sunderland': 'سندرلاند', 'Bayern Munich': 'بايرن ميونخ', 'Borussia Dortmund': 'بوروسيا دورتموند',
    'RB Leipzig': 'لايبزيج', 'Bayer Leverkusen': 'باير ليفركوزن', 'Eintracht Frankfurt': 'أينتراخت فرانكفورت', 'Stuttgart': 'شتوتغارت',
    'Werder Bremen': 'فيردر بريمن', 'Wolfsburg': 'فولفسبورج', 'Freiburg': 'فرايبورج', 'Hoffenheim': 'هوفنهايم',
    'Union Berlin': 'يونيون برلين', 'Mainz': 'ماينز', 'Augsburg': 'أوجسبورج', 'Borussia Monchengladbach': 'مونشنغلادباخ',
    'Paris Saint Germain': 'باريس سان جيرمان', 'PSG': 'باريس سان جيرمان', 'Marseille': 'مارسيليا', 'Lyon': 'ليون',
    'Monaco': 'موناكو', 'Lille': 'ليل', 'Nice': 'نيس', 'Lens': 'لانس',
    'Rennes': 'رين', 'Benfica': 'بنفيكا', 'Porto': 'بورتو', 'Sporting CP': 'سبورتينج لشبونة',
    'Ajax': 'أياكس', 'PSV': 'آيندهوفن', 'Feyenoord': 'فينورد', 'Galatasaray': 'غلطة سراي',
    'Fenerbahce': 'فنربخشة', 'Besiktas': 'بشكتاش', 'Trabzonspor': 'طرابزون سبور', 'Olympiakos Piraeus': 'أولمبياكوس',
    'Celtic': 'سيلتيك', 'Rangers': 'رينجرز', 'Al Hilal': 'الهلال', 'Al-Hilal Saudi FC': 'الهلال',
    'Al Nassr': 'النصر', 'Al Ittihad': 'الاتحاد', 'Al Ahli': 'الأهلي', 'Al Shabab': 'الشباب',
    'Al Taawon': 'التعاون', 'Al Ettifaq': 'الاتفاق', 'Al Fateh': 'الفتح', 'Al Fayha': 'الفيحاء',
    'Damac': 'ضمك', 'Abha': 'أبها', 'Al Khaleej': 'الخليج', 'Al Riyadh': 'الرياض',
    'Al Okhdood': 'الأخدود', 'Al Kholood': 'الخلود', 'Al Raed': 'الرائد', 'Al Wehda': 'الوحدة',
    'Al Hazem': 'الحزم', 'Al Qadsiah': 'القادسية', 'Al Orubah': 'العروبة', 'Al Tai': 'الطائي',
    'Pyramids': 'بيراميدز', 'Pyramids FC': 'بيراميدز', 'Zamalek': 'الزمالك', 'Al Ahly': 'الأهلي',
    'Ismaily': 'الإسماعيلي', 'ENPPI': 'إنبي', 'Ceramica Cleopatra': 'سيراميكا كليوباترا', 'Al Masry': 'المصري',
    'Future FC': 'فيوتشر', 'Modern Future': 'مودرن فيوتشر', 'Smouha': 'سموحة', 'El Gouna': 'الجونة',
    'Pharco': 'فاركو', 'ZED': 'زد', 'Talaea El Gaish': 'طلائع الجيش', 'Baladeyet El Mahalla': 'بلدية المحلة',
    'Ghazl El Mahalla': 'غزل المحلة', 'Petrojet': 'بتروجت', 'Al Mokawloon': 'المقاولون العرب', 'Aswan': 'أسوان',
    'Ittihad Alexandria': 'الاتحاد السكندري', 'Al Ittihad Alexandria': 'الاتحاد السكندري', 'Parma': 'بارما', 'Cagliari': 'كالياري',
    'Sassuolo': 'ساسولو', 'Venezia': 'فينيسيا', 'Lecce': 'ليتشي', 'Hellas Verona': 'فيرونا',
    'Verona': 'فيرونا', 'Empoli': 'إمبولي', 'Pisa': 'بيزا', 'Cremonese': 'كريمونيزي',
    'Monza': 'مونزا', 'Sampdoria': 'سامبدوريا', 'Palermo': 'باليرمو', 'Salernitana': 'ساليرنيتانا',
    'Bari': 'باري', 'Spezia': 'سبيزيا', 'Las Palmas': 'لاس بالماس', 'Real Valladolid': 'بلد الوليد',
    'Valladolid': 'بلد الوليد', 'Almeria': 'ألميريا', 'Cadiz': 'قادش', 'Leganes': 'ليجانيس',
    'Real Oviedo': 'ريال أوفييدو', 'Real Zaragoza': 'ريال سرقسطة', 'Sporting Gijon': 'سبورتينج خيخون', 'Eibar': 'إيبار',
    'Huesca': 'أويسكا', 'Mirandes': 'ميرانديس', 'Tenerife': 'تينيريفي', 'Albacete': 'ألباسيتي',
    'Kasımpaşa': 'قاسم باشا', 'Göztepe': 'جوزتبه', 'Konyaspor': 'قونية سبور', 'Antalyaspor': 'أنطاليا سبور',
    'Alanyaspor': 'ألانيا سبور', 'Kayserispor': 'قيصري سبور', 'Sivasspor': 'سيواس سبور', 'Rizespor': 'ريزا سبور',
    'Samsunspor': 'سامسون سبور', 'PAOK': 'باوك', 'AEK Athens': 'أيك أثينا', 'Panathinaikos': 'باناثينايكوس',
    'Club Brugge': 'كلوب بروج', 'Anderlecht': 'أندرلخت', 'AZ Alkmaar': 'أز ألكمار', 'Twente': 'توينتي',
    'Utrecht': 'أوترخت', 'Braga': 'براغا', 'Vitoria Guimaraes': 'فيتوريا غيماريش', 'Strasbourg': 'ستراسبورج',
    'Nantes': 'نانت', 'Montpellier': 'مونبلييه', 'Toulouse': 'تولوز', 'Brest': 'بريست',
    'Reims': 'ريمس', 'Auxerre': 'أوكسير', 'Angers': 'أنجيه', 'Le Havre': 'لوهافر',
    'Saint-Etienne': 'سانت إتيان', 'Metz': 'ميتز', 'Lorient': 'لوريان', 'Hamburger SV': 'هامبورج',
    'St Pauli': 'سان باولي', 'Heidenheim': 'هايدنهايم', 'Bochum': 'بوخوم', 'Holstein Kiel': 'هولشتاين كيل',
    'Ipswich': 'إبسويتش', 'Sheffield United': 'شيفيلد يونايتد', 'Norwich': 'نوريتش', 'Watford': 'واتفورد',
    'Middlesbrough': 'ميدلسبره', 'West Brom': 'وست بروميتش', 'Coventry': 'كوفنتري', 'Millwall': 'ميلوول',
    'Preston': 'بريستون', 'QPR': 'كوينز بارك رينجرز', 'Stoke': 'ستوك سيتي', 'Swansea': 'سوانزي',
    'Cardiff': 'كارديف', 'Hull': 'هال سيتي', 'Blackburn': 'بلاكبيرن', 'Bristol City': 'بريستول سيتي',
    'Derby': 'ديربي', 'Portsmouth': 'بورتسموث', 'Plymouth': 'بليموث', 'Luton': 'لوتون',
    'Sheffield Wednesday': 'شيفيلد وينزداي', 'Viking': 'فيكينج', 'Sabah FA': 'صباح', 'AEK Athens FC': 'أيك أثينا',
    'Enppi': 'إنبي', 'Stade Brestois 29': 'بريستوا', 'SV Elversberg': 'إلفرسبيرج', 'VfB Stuttgart': 'شتوتغارت',
    'Gençlerbirliği S.K.': 'جنتشلربيرليجي', 'Eyüpspor': 'أيوب سبور', 'Club Brugge KV': 'كلوب بروج', 'Slavia Praha': 'سلافيا براغ',
    'AS Roma': 'روما', 'Bayern München': 'بايرن ميونخ', 'Stade Rennais': 'رين',
    # 9 Dec top-up: clubs/venues still showing in Latin inside Arabic headlines
    'Bodø/Glimt': 'بودو جليمت', 'Bodo/Glimt': 'بودو جليمت', 'Fenerbahçe': 'فنربخشة',
    'Lask Linz': 'لاسك لينتس', 'Shakhtar Donetsk': 'شاختار دونيتسك', 'Slovan Bratislava': 'سلوفان براتيسلافا',
    'Eindhoven': '', 'MHP Arena': 'إم إتش بي', 'Philips Stadion': 'فيليبس',
    'Raiffeisen Arena': 'رايفايزن', 'Stade Bollaert-Delelis': 'بوليرت ديليليس',
    'Tehelne Pole Stadion': 'تيهلني بولي', 'Estadio de la Cartuja': 'لا كارتوجا',
    'Estadio de Vallecas': 'فاييكاس', 'Reale Arena': 'ريالي', 'Mestalla': 'ميستايا',
    'Black Bulls Maputo': 'بلاك بولز مابوتو', 'USM Alger': 'اتحاد الجزائر', 'Estac Troyes': 'إستاك تروا',
    'Eryaman Stadyumu': 'إريامان', 'Estadio Ramón Sánchez-Pizjuán': 'رامون سانشيز بيزخوان',
    'Estadio Ramón Sánchez-Pizjuán, Sevilla': 'رامون سانشيز بيزخوان بإشبيلية',
    'Roazhon Park': 'روازون بارك', "Stade de l'Aube": 'ستاد دي لوب',
    'Stadio Artemio Franchi': 'أرتيميو فرانكي', 'Stadio Pier Luigi Penzo': 'بيير لويجي بينزو',
    'Ursapharm-Arena an der Kaiserslautern': 'أورسافارم أرينا',
    'Prince Sultan bin Abdulaziz Sports City Stadium': 'مدينة الأمير سلطان بن عبدالعزيز الرياضية',
    # stadiums/venues that show up inside Arabic headlines (localised like club names)
    'Old Trafford': 'أولد ترافورد', 'Allianz Arena': 'أليانز أرينا', 'Allwyn Arena': 'ألوين أرينا',
    'Spotify Camp Nou': 'كامب نو', 'Stadio Olimpico': 'الملعب الأولمبي', 'Villa Park': 'فيلا بارك',
    'Estadio de la Cerámica': 'لا سيراميكا', 'SR-Bank Arena': 'إس آر بنك',
    'Alexandria Stadium': 'الإسكندرية', 'San Siro': 'سان سيرو', 'Giuseppe Meazza': 'جوزيبي مياتزا',
    'Santiago Bernabéu': 'سانتياجو برنابيو', 'Cívitas Metropolitano': 'متروبوليتانو',
    'Emirates Stadium': 'الإمارات', 'Etihad Stadium': 'الاتحاد', 'Anfield': 'أنفيلد',
    'Stamford Bridge': 'ستامفورد بريدج', 'Tottenham Hotspur Stadium': 'توتنهام',
    'Signal Iduna Park': 'سيجنال إيدونا بارك', 'Allianz Stadium': 'أليانز ستاديوم',
    'Parc des Princes': 'حديقة الأمراء', 'Stade de France': 'فرنسا',
    'Cairo International Stadium': 'القاهرة الدولي', 'Borg El Arab Stadium': 'برج العرب',
    # 10 Dec top-up: Europa/Conference + national teams still Latin in Arabic headlines
    '1899 Hoffenheim': 'هوفنهايم', 'FC Schalke 04': 'شالكه 04', 'Viktoria Plzen': 'فيكتوريا بلزن',
    'Plzen': 'بلزن', 'Jagiellonia': 'ياجيلونيا', 'Lech Poznan': 'لخ بوزنان', 'Celje': 'تسيليه',
    'Sturm Graz': 'شتورم غراتس', 'Red Bull Salzburg': 'ريد بُل سالزبورغ', 'Dinamo Zagreb': 'دينامو زغرب',
    'Sparta Praha': 'سبارتا براغ', 'Ferencvarosi TC': 'فرينتسفاروش', 'Ferencváros': 'فرينتسفاروش',
    'Levski Sofia': 'ليفسكي صوفيا', 'Omonia Nicosia': 'أومونيا نيقوسيا', 'Ararat-Armenia': 'أرارات أرمينيا',
    'Union St. Gilloise': 'يونيون سان جيلواز', 'Lillestrom': 'ليلستروم', 'Torreense': 'تورينسي',
    'Frosinone': 'فروزينوني', 'NEC Nijmegen': 'نيميغن', 'NEC': 'نيميغن', 'OFI': 'أوفي كريت',
    'Beşiktaş': 'بشكتاش', 'Amed': 'أميد', 'Çorum FK': 'جوروم', 'Al-Qadisiyah FC': 'القادسية',
    'Al Diriyah': 'الدرعية', 'Al Khaleej Saihat': 'الخليج سيهات', 'Abu Qair Semad': 'أبو قير للأسمدة',
    'Panama': 'بنما', 'Peru': 'بيرو',
    # 11 Dec top-up: stadiums + one Saudi team name still Latin inside Arabic headlines
    'Corum City Stadium': 'جوروم', 'Stade de l\'Abbé-Deschamps': 'لابي ديشامب',
    'Volksparkstadion': 'فولكسبارك', 'Bluenergy Stadium': 'بلو إنيرجي',
    'Estadio Manuel Martínez Valero': 'مانويل مارتينيز فاليرو', 'Alinma Stadium': 'الإنما',
    'Al Hazm Club Stadium': 'الحزم', 'Prince Saud bin Jalawi Stadium': 'الأمير سعود بن جلوي',
    'Stadion Miejski': 'الملعب البلدي', 'الهلال Saudi FC': 'الهلال',
    # 12 Dec top-up: weekend fixtures (Bundesliga/Ligue 1/CAF) + 5 stadiums
    '1. FC Köln': 'كولن', 'Al-Hazm': 'الحزم', 'Başakşehir': 'باشاك شهير',
    'Borussia Mönchengladbach': 'بوروسيا مونشنغلادباخ', 'Erzurumspor FK': 'أرضروم سبور',
    'FC Augsburg': 'أوغسبورغ', 'FSV Mainz 05': 'ماينز 05', 'Jamaica': 'جامايكا',
    'Kocaelispor': 'كوجالي سبور', 'Le Mans': 'لومان', 'Mamelodi Sundowns': 'ماميلودي صنداونز',
    'Palmeiras': 'بالميراس', 'Paris FC': 'باريس إف سي', 'Red Arrows': 'ريد أروز',
    'SC Freiburg': 'فرايبورغ', 'SC Paderborn 07': 'بادربورن 07', 'USA': 'أمريكا',
    'Unipol Domus': 'يونيبول دوموس', 'La Rosaleda': 'لا روساليدا',
    'Estadio Ciudad de Valencia': 'مدينة فالنسيا', 'Portman Road Stadium': 'بورتمان رود',
    'Craven Cottage': 'كرافن كوتيج',
    # 13 Dec top-up: stadiums still Latin inside Arabic headlines
    'Ennio Tardini': 'إنيو تارديني', 'Anoeta Stadium': 'أنويتا', 'Anoeta': 'أنويتا',
    'Estadio de Riazor': 'ريازور', 'Riyadh Air Metropolitano': 'متروبوليتانو',
    'Selhurst Park': 'سلهيرست بارك', 'Coventry Building Society Arena': 'كوفنتري',
    'Stadium of Light': 'ستاديوم أوف لايت', 'Santiago Bernabéu Stadium': 'سانتياجو برنابيو',
    # 14 Dec top-up: Turkish/English clubs and 6 stadiums still Latin
    'Gaziantep FK': 'غازي عنتاب', 'Gaziantep': 'غازي عنتاب', 'Hull City': 'هال سيتي',
    'New Balance Arena': 'نيو بالانس أرينا', 'New Balance': 'نيو بالانس',
    'RCDE Stadium': 'آر سي دي إي', 'RCDE': 'آر سي دي إي',
    'MKM Stadium': 'إم كي إم', 'MKM': 'إم كي إم', 'MEWA Arena': 'ميفا أرينا', 'MEWA': 'ميفا',
    'AL Masry': 'المصري البورسعيدي', 'Abu Qair Semad': 'أبو قير للأسمدة', 'Al Kholood': 'الخلود',
    'Al Shabab': 'الشباب', 'Al-Hazm': 'الحزم', 'Al-Qadisiyah FC': 'القادسية', 'Enppi': 'إنبي',
    'Mamelodi Sundowns': 'ماميلودي صنداونز', 'Paris Saint Germain': 'باريس سان جيرمان',
    'Al Hilal Omdurman': 'الهلال السوداني', 'Maniema Union': 'مانييما يونيون', 'ES Tunis': 'الترجي التونسي',
    'Petro de Luanda': 'بترو أتلتيكو لواندا',
    '1º de Agosto': 'أول أغوستو', 'ASC Kara': 'أسيك كارا', 'Al Ahli Tripoli': 'الأهلي طرابلس',
    'Azam': 'أزام', 'Club Africain': 'النادي الإفريقي', 'Durban City': 'ديربان سيتي',
    'FAR Rabat': 'الجيش الملكي', 'Horoya': 'هورويا', 'Maghreb Fès': 'المغرب الفاسي',
    'Renaissance Berkane': 'نهضة بركان', 'Simba': 'سيمبا', 'Singida Black Stars': 'سينجيدا بلاك ستارز',
    'Young Africans': 'يانج أفريكانز',
    'CS Sfaxien': 'الصفاقسي', 'Colombe': 'كولومبي سبورтив', 'Nouadhibou': 'نواذيبو',
    'Orlando Pirates': 'أورلاندو بايرتس', 'Réal Bamako': 'ريال باماكو', 'Wiliete': 'ويليتي بنغيلا',
    'Egypt': 'مصر',
}
def tar(n): return TEAMS_AR.get(n,n)
_KEYS=sorted(TEAMS_AR, key=len, reverse=True)
_PAT=re.compile(r'(?<![A-Za-z])(' + '|'.join(re.escape(k) for k in _KEYS) + r')(?![A-Za-z])')
def loc(s):
    # replace Latin club/venue names, then tidy the spacing the swap can leave behind
    out=_PAT.sub(lambda m: TEAMS_AR[m.group(1)], s or '')
    out=re.sub(r'\s+(Stadium|Arena)\b','',out)
    return re.sub(r'\s{2,}',' ',out).strip()
def _mins(v):
    # feed sends Arabic-Indic digits with a prime, e.g. "\u0668\u0668\u2032" (88') or "\u0669\u0660+\u0663" (90+3).
    # keep the base minute only: int() understands Arabic-Indic digits once the prime/suffix is stripped.
    base=str(v or '').split('+')[0]
    digits=''.join(ch for ch in base if ch.isdigit())
    try:
        return int(digits) if digits else None
    except Exception:
        return None
STALE_MIN=120      # a live match cannot be past 120' and still be live
STALE_HOURS=4      # or still be 'live' more than 4h after kickoff
def _kickoff(dt,t):
    try:
        return datetime.datetime.strptime(dt+' '+str(t).strip(),'%Y-%m-%d %I:%M %p')
    except Exception:
        return None
def mark_stale(ms,dt):
    # A live match the provider stopped updating is NOT finished.
    # Freeze the minute counter and label the result unconfirmed; 'انتهت' comes only from the provider's finished list.
    now=datetime.datetime.now()
    for m in ms:
        mi=_mins(m.get('minute'))
        ko=_kickoff(dt,m.get('time'))
        late=(ko is not None and (now-ko)>datetime.timedelta(hours=STALE_HOURS))
        if (mi is not None and mi>STALE_MIN) or late:
            m['stale']=True
            m['minute']=None
            m['status_label']='\u0627\u0644\u062a\u062d\u062f\u064a\u062b \u0645\u062a\u0623\u062e\u0631'   # التحديث متأخر
        else:
            m['stale']=False
    return ms
def day(dt):
    d=get(f'{H}/client/matches?date={dt}&tz={TZ}')['data']
    keep=lambda ms:[{'league':m['league']['name_ar'],'lg_logo':m['league']['logo_url'],
      'home':tar(m['home_team']['name_ar']),'home_logo':m['home_team']['logo_url'],
      'away':tar(m['away_team']['name_ar']),'away_logo':m['away_team']['logo_url'],
      'time':m['formatted_time'],'status':m['status'],'status_label':m['status_label'],
      'minute':m.get('live_minute'),'hs':m['home_score'],'as':m['away_score']} for m in ms]
    live=keep(d.get('live_matches') or d.get('live') or [])
    up=keep(d.get('upcoming_matches') or d.get('scheduled') or [])
    fin=keep(d.get('finished_matches') or d.get('finished') or [])
    # never decide 'finished' from elapsed time: the provider's finished list is the only source of truth
    return {'date':dt,'live':mark_stale(live,dt),'upcoming':up,'finished':fin}
now=datetime.datetime.utcnow().isoformat()+'Z'
out={'fetched_at':now,'today':day(today),'tomorrow':day(tom)}
json.dump(out,open('data/matches.json','w'),ensure_ascii=False,indent=1)
h=get(f'{H}/client/home?sport=football')['data']
news=[{'title':loc(n['title']),'snippet':loc(n.get('content') or '')[:220],'time_ago':n.get('time_ago'),
       'image':n.get('cover_url') or n.get('media_url')} for n in h['latest_news'][:12]]
json.dump({'fetched_at':now,'news':news},open('data/news.json','w'),ensure_ascii=False,indent=1)
print('synced', now)

# --- bake static HTML into index.html so first paint needs no JS/fetch ---
import re
def esc(s):
    return (str(s or '')).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').replace('"','&quot;')
def mrow(m,live):
    lg='<div class="lg">'+esc(m['league'])+'</div>'
    ht='<div class="mteam home">'+('<img src="%s" alt="" loading="lazy">'%esc(m['home_logo']) if m.get('home_logo') else '')+'<span>'+esc(m['home'])+'</span></div>'
    at='<div class="mteam away"><span>'+esc(m['away'])+'</span>'+('<img src="%s" alt="" loading="lazy">'%esc(m['away_logo']) if m.get('away_logo') else '')+'</div>'
    if m['status']=='finished':
        hs=m['hs'] if m['hs'] is not None else 0
        as_=m['as'] if m['as'] is not None else 0
        res='<div class="mres">%s - %s<small>%s</small></div>'%(hs,as_,esc('انتهت'))
    else:
        # a match still being played shows only its kickoff time: no live score, no live claim
        label='' if m['status']=='live' else m.get('status_label','')
        res='<div class="mres">%s<small>%s</small></div>'%(esc(m['time']),esc(label))
    return '<div class="mrow">'+lg+'<div class="mteams">'+ht+res+at+'</div></div>'
live_html=''
today_rows=out['today']['upcoming']+out['today']['finished']
mlist=''.join(mrow(m,False) for m in today_rows) or '<p class="mload">مفيش ماتشات في اليوم ده.</p>'
ncards=''
for n in news[:9]:
    img='<img src="%s" alt="" loading="lazy" onerror="this.remove()">'%esc(n['image']) if n.get('image') else ''
    sn=n.get('snippet') or ''
    if len(sn)>140: sn=sn[:140]+'...'
    ncards+='<div class="ncard">'+img+'<h3>'+esc(n['title'])+'</h3>'+('<p>'+esc(sn)+'</p>' if sn else '')+('<span class="ntime">'+esc(n['time_ago'])+'</span>' if n.get('time_ago') else '')+'</div>'
def bake(html,tag,content):
    return re.sub(r'(<!--%s-->).*?(<!--/%s-->)'%(tag,tag), lambda mo: mo.group(1)+content+mo.group(2), html, flags=re.S)
idx=open('index.html').read()
if '<!--MLIST-->' in idx:
    idx=bake(idx,'MLIVE',live_html)
    idx=bake(idx,'MLIST',mlist)
    idx=bake(idx,'NLIST',ncards)
    # add the new SEO hub links to the header nav once (idempotent)
    nav_old = '<a href="articles/" style="color:var(--lime);font-weight:800">\u26bd \u0627\u0644\u0645\u0642\u0627\u0644\u0627\u062a</a>'
    nav_new = ('<a href="matches/" style="color:var(--lime);font-weight:800">\u0645\u0628\u0627\u0631\u064a\u0627\u062a \u0627\u0644\u064a\u0648\u0645</a>'
               '<a href="news/" style="color:var(--lime);font-weight:800">\U0001f4f0 \u0627\u0644\u0623\u062e\u0628\u0627\u0631</a>' + nav_old)
    if nav_old in idx and 'href="matches/"' not in idx:
        idx = idx.replace(nav_old, nav_new, 1)
        print('header nav: added matches/news links')
    open('index.html','w').write(idx)
    print('baked static html into index.html')
else:
    print('bake markers missing in index.html, skipped')
