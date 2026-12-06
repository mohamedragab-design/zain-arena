#!/usr/bin/env python3
# Generator for ZAIN ARENA rule articles. Template = latest live article.
# Usage: python3 gen.py  (edits ARTICLE dict below, writes out/ files)
import re,sys,urllib.request
BASE='https://zainarena.site/'
def get(p): return urllib.request.urlopen(BASE+p,timeout=30).read().decode('utf-8')
ARTICLE=dict(
 slug='players-and-goalkeeper-change',
 date='2026-12-06',
 title='عدد اللاعبين وتغيير الحارس: أقل عدد يكمل بيه الماتش كام؟',
 desc='شرح القانون 3 في كرة القدم بالمصري: أقصى عدد لاعبين، أقل عدد يكمل بيه الماتش، وإمتى اللاعب يبدّل مكانه مع الحارس. من ZAIN ARENA.',
 intro='كل فريق جوه الملعب فيه حدود واضحة للعدد، وتغيير الحارس ليه شرط. ده شرح القانون 3 من قوانين اللعبة الرسمية.',
 body='''<h2>أقصى عدد وأقل عدد</h2>
<p>الماتش بيتلعب بين فريقين، كل فريق فيه أقصى حاجة ١١ لاعب، ولازم واحد منهم يكون الحارس.</p>
<p>الماتش مينفعش يبدأ ولا يكمل لو أي فريق عدده أقل من ٧ لاعبين. التوقف المؤقت أو الدقيقة اللي اللاعب بيقضيها بره الملعب في بروتوكول الاستبدال المحدد بوقت أو بروتوكول الكشف الطبي بره الملعب مش بتتحسب نقص.</p>
<h2>لو الفريق نزل عن ٧ لاعبين</h2>
<p>لو فريق هو السبب إن الماتش مكملش أو اتلغى لأن عدده بقى أقل من ٧، الأصل إنه بيخسر الماتش، بس ده بيتوقف على لوائح البطولة.</p>
<h2>لو لاعب خرج بره الملعب عن قصد</h2>
<p>لو الفريق بقى أقل من ٧ لأن لاعب أو أكتر سابوا الملعب عن قصد، الحكم مش مضطر يوقف اللعب وممكن يطبق الأفضلية. بس الماتش مينفعش يرجع بعد ما الكورة تخرج لو الفريق مش مكمّل ٧ لاعبين.</p>
<h2>لو الفريق بدأ بأقل من ١١</h2>
<p>لو لوائح البطولة بتقول إن كل اللاعبين والبدلاء لازم يتسجلوا قبل البداية، وفريق بدأ بأقل من ١١ لاعب، يبقى اللاعبين والبدلاء المكتوبين في ورقة الفريق بس هما اللي يشاركوا لما يوصلوا.</p>
<h2>تغيير الحارس</h2>
<p>أي لاعب في الفريق ممكن يبدّل مكانه مع الحارس، بشرطين:</p>
<p>الحكم يتعرف قبل ما التبديل يحصل.</p>
<p>التبديل يحصل وقت توقف اللعب.</p>
<h2>لو التبديل حصل من غير إذن الحكم</h2>
<p>الحكم بيسيب اللعب يكمل. ولما الكورة تخرج بره الملعب بيدي إنذار (كارت أصفر) للاتنين. الاستثناء: لو التبديل حصل في استراحة ما بين الشوطين، أو بين نهاية الماتش وبداية الوقت الإضافي أو ركلات الترجيح، مفيش إنذار.</p>
<h2>لو بدل نزل بدل لاعب من غير ما الحكم يعرف</h2>
<p>لو بدل مسجّل بدأ الماتش بدل لاعب مسجّل والحكم متعرفش بالتغيير: الحكم بيسيبه يكمل لعب، مفيش عقوبة انضباطية عليه، واللاعب اللي كان مسجّل بيبقى بديل مسجّل، وعدد التبديلات مبيقلش. الحكم بيبلّغ الجهات المختصة بالواقعة.</p>''',
 src_url='https://www.theifab.com/laws/latest/the-players/',
 src_name='Law 3 - The Players',
 related=[('added-time-rule.html','الوقت بدل الضائع: إزاي الحكم بيحسب الدقايق الزيادة؟'),('substitutions-rule.html','قانون التبديلات: كام تبديل وإزاي بتتم؟')],
)
def build(A):
    t=get('articles/added-time-rule.html')
    old=dict(slug='added-time-rule',title='الوقت بدل الضائع: إزاي الحكم بيحسب الدقايق الزيادة؟')
    head,_=t.split('<body><main>',1)
    m=re.search(r'<meta name="description" content="([^"]*)"',head); olddesc=m.group(1)
    head=head.replace(olddesc,A['desc']).replace(old['title'],A['title']).replace(old['slug'],A['slug'])
    head=re.sub(r'"datePublished":"[^"]*","dateModified":"[^"]*"','"datePublished":"%s","dateModified":"%s"'%(A['date'],A['date']),head)
    cta='<a class="cta" href="https://play.google.com/store/apps/details?id=com.zainarena.sports" rel="noopener">حمّل ZAIN ARENA من جوجل بلاي</a>'
    rel=''.join('<li><a href="%s">%s</a></li>'%r for r in A['related'])
    body='<body><main>\n<p class="brand"><a href="../" style="text-decoration:none">ZAIN ARENA</a></p>\n<h1>%s</h1>\n<p>%s</p>\n%s\n%s\n<p style="font-size:15px;opacity:.85">المصدر: نص قوانين اللعبة الرسمي من IFAB، <a href="%s" rel="noopener">%s</a>.</p>\n<p>تابع نتايج الماتشات لايف مع ZAIN ARENA.</p>\n%s\n<h2>اقرأ كمان</h2><ul class="rel">%s</ul>\n<p style="margin-top:30px"><a href="index.html">كل المقالات</a> · <a href="../">الرجوع للموقع الرئيسي</a></p>\n</main>\n<div class="dlbar"><span>تابع النتايج لايف</span><a href="https://play.google.com/store/apps/details?id=com.zainarena.sports" rel="noopener">حمّل التطبيق مجانًا</a></div></body></html>\n'%(A['title'],A['intro'],cta,A['body'],A['src_url'],A['src_name'],cta,rel)
    open('out/%s.html'%A['slug'],'w',encoding='utf-8').write(head+body)
    hub=get('articles/index.html')
    assert A['slug'] not in hub
    hub=hub.replace('</ul>','<li><a href="%s.html">%s</a></li></ul>'%(A['slug'],A['title']),1) if hub.count('</ul>')==1 else None
    if hub is None: sys.exit('hub has several lists, handle manually')
    open('out/index.html','w',encoding='utf-8').write(hub)
    sm=get('sitemap.xml')
    sm=re.sub(r'(<loc>https://zainarena.site/articles/</loc><lastmod>)[^<]*',r'\g<1>'+A['date'],sm)
    sm=sm.replace('</urlset>','<url><loc>%sarticles/%s.html</loc><lastmod>%s</lastmod><changefreq>monthly</changefreq><priority>0.6</priority></url></urlset>'%(BASE,A['slug'],A['date']))
    open('out/sitemap.xml','w',encoding='utf-8').write(sm)
    print('loc count',sm.count('<loc>'))
if __name__=='__main__': build(ARTICLE)
