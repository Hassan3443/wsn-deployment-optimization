import io
from weasyprint import HTML

CSS = """
@page { size: A4; margin: 1.5cm 1.4cm; }
* { box-sizing: border-box; }
body { font-family: "Noto Sans Arabic", "DejaVu Sans", sans-serif; direction: rtl;
       text-align: right; font-size: 10.2pt; line-height: 1.52; color: #1a1a1a; }
h1 { color: #17365D; font-size: 21pt; font-weight: bold; text-align: center;
     margin: 0 0 0.5cm; line-height: 1.3; }
.card { background: #EAF1FB; border: 1.1pt solid #BFD3EE; border-radius: 10pt;
        padding: 8pt 11pt 9pt; margin: 0 0 0.5cm; }
.card h2 { color: #17365D; font-size: 11.6pt; margin: 0 0 5pt; }
h2.person { color: #1F4E79; font-size: 14.4pt; font-weight: bold; margin: 0.42cm 0 0;
            padding-top: 6pt; border-top: 1.6pt solid #2E5C8A; line-height: 1.35; }
.file { background: #E8F0FE; border: 0.9pt solid #BFD3EE; border-radius: 6pt;
        padding: 3pt 8pt; margin: 5pt 0 6pt; color: #1F4E79; font-weight: bold;
        font-family: "DejaVu Sans Mono", "Noto Sans Arabic", monospace; font-size: 9.4pt;
        direction: ltr; text-align: left; }
ul { margin: 0; padding-right: 15pt; padding-left: 0; }
li { margin: 0 0 2.6pt; }
code, .m { font-family: "DejaVu Sans Mono", monospace; font-size: 9.4pt; direction: ltr;
           unicode-bidi: embed; }
.card li { margin-bottom: 3pt; }
.last { background: #F3F7FD; border: 1.1pt solid #BFD3EE; border-radius: 10pt;
        padding: 9pt 12pt; margin-top: 0.4cm; }
.last h2 { color: #17365D; font-size: 12pt; margin: 0 0 5pt; }
.keep { break-inside: avoid; }
"""

HTML_DOC = """<!DOCTYPE html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8">
<title>WSN Deployment: مين يذاكر إيه</title><style>/*CSSHERE*/</style></head><body>

<h1>WSN Deployment: مين يذاكر إيه</h1>

<div class="card keep">
  <h2>الكل لازم يعرف (دقيقتين كل واحد):</h2>
  <ul>
    <li>المشكلة: نحط أقل عدد سنسورات في <span class="m">100 x 100</span> terrain فيها عوائق، بحيث كل خلية فاضية تتغطى (مدى الاستشعار <span class="m">rs = 10</span>) وكل سنسور يوصل للـ <span class="m">base station</span> (مدى الاتصال <span class="m">rc = 15</span>). العوائق بتمنع الاستشعار والاتصال (<span class="m">line of sight</span>).</li>
    <li>الـ <span class="m">fitness</span>: <span class="m">2 x</span> (خلايا متغطية من سنسورات متوصلة بالـ <span class="m">base</span>) <span class="m">-</span> (عدد السنسورات) <span class="m">- 3 x</span> (سنسورات مش واصلة للـ <span class="m">base</span>). الحل <span class="m">feasible</span> لو تغطية <span class="m">100%</span> وكل السنسورات متوصلة.</li>
    <li>الـ <span class="m">GA</span> بيطور إحداثيات السنسورات (<span class="m">pool</span> من <span class="m">80</span> سنسور بـ <span class="m">active flag</span>). الـ <span class="m">MA</span> هو نفس الـ <span class="m">GA</span> بس بيضيف <span class="m">local search</span> (إصلاح فجوات التغطية وفصل الشبكة). الميزانية <span class="m">40,000 evaluation</span> لكل <span class="m">run</span> ولكل الخوارزميات (الـ <span class="m">greedy</span> مالوش ميزانية).</li>
    <li>النتيجة الرئيسية (<span class="m">terrain A</span>): الـ <span class="m">MA</span> وصل لـ <span class="m">feasible</span> في <span class="m">20</span> من <span class="m">20</span> (سنسورات <span class="m">67.7 +/- 1.9</span>)، الـ <span class="m">GA</span> صفر من <span class="m">20</span> (تغطية <span class="m">99.71%</span>). الـ <span class="m">MA</span> أحسن من الـ <span class="m">GA</span> بـ <span class="m">+51 fitness</span> (paired Wilcoxon <span class="m">p = 8.8e-5</span>، <span class="m">CI [+34.45, +72.00]</span>، <span class="m">Cliff's delta = +1.00</span>). لكن الـ <span class="m">greedy</span> بعد الـ <span class="m">pruning</span> أحسن في عدد السنسورات: <span class="m">61</span> مقابل <span class="m">63</span>.</li>
    <li>جديد: <span class="m">section 3.8</span> فيها <span class="m">exact search</span> بالـ <span class="m">backtracking</span> لتقليل عدد الـ <span class="m">relays</span> لما السنسورات ثابتة. دي <span class="m">3</span> درجات من <span class="m">35</span>، ومظبوطة على الأمثلة الصغيرة (اتقارنت بـ <span class="m">brute force</span>)، وبطّلت تخلص على الـ <span class="m">deployment</span> الحقيقي (<span class="m">44,276 node</span> من غير <span class="m">proof</span>) — عشان كده مستخدمة على الـ <span class="m">subproblem</span> بس.</li>
  <li>وعلى نسخة مصغرة <span class="m">10 x 10</span>، الحل الأمثل المثبت <span class="m">12</span> سنسور، والـ <span class="m">greedy</span> والـ <span class="m">GA</span> والـ <span class="m">MA</span> أعلى منه بحوالي <span class="m">27%</span>.</li>
    <li>الزم نقول بصراحة: الـ <span class="m">greedy</span> بيكسب الـ <span class="m">MA</span> في عدد السنسورات، والـ <span class="m">GA</span> على <span class="m">terrain A</span> أقل من <span class="m">random search</span> (<span class="m">p = 0.0088</span>)، والـ <span class="m">MA</span> بيكلف سنسورات أكتر على <span class="m">B</span> و <span class="m">C</span>، و <span class="m">B</span> و <span class="m">C</span> بـ <span class="m">5 seeds</span> فـ أقل <span class="m">p</span> ممكن هو <span class="m">0.0625</span>.</li>
    <li>التقرير دلوقتي <span class="m">48</span> صفحة، <span class="m">13 figure</span>، <span class="m">5 tables</span>، <span class="m">6 references</span> (مش <span class="m">8</span>).</li>
  </ul>
</div>

<h2 class="person">Person 1 - باسم هشام عصام الدين مصطفى: الـ terrain والـ LoS والإعدادات</h2>
<div class="file">File: wsn/terrain.py + wsn/config.py</div>
<ul>
  <li>الشبكة <span class="m">100 x 100</span> والأصل تحت شمال، <span class="m">4</span> عوائق في <span class="m">terrain A</span> (<span class="m">8,904</span> خلية فاضية) و <span class="m">base</span> عند <span class="m">(5, 5)</span>، و <span class="m">B</span> (ممرات) و <span class="m">C</span> (مبعثرة) في نفس الملف.</li>
  <li>الـ <span class="m">LoS</span>: الخط بين نقطتين بيتاخد منه <span class="m">4</span> عينات لكل خلية، ولو عينة وقعت في عائق يبقى محجوب. النقطتين بيترتبوا الأول فـ <span class="m">los(p,q) = los(q,p)</span> متختبر.</li>
  <li><span class="m">precompute_coverage</span>: قائمة الخلايا اللي كل خلية بتغطيها (مدى <span class="m">10</span> مع <span class="m">LoS</span>) بتتحسب مرة واحدة. كل خلية فاضية بتغطي نفسها فالتغطية <span class="m">100%</span> ممكنة نظريا.</li>
  <li><span class="m">config.py</span> فيه كل الأرقام: <span class="m">RS=10, RC=15, N_MAX=80, POP=30, BUDGET=40000, N_START=45, TOURNAMENT=3, CX_RATE=0.9, MUT_POS=0.15, MUT_TOGGLE=0.03, ELITE=2, LS_EVERY=5, LS_ROUNDS=8, W_COV=2, W_DISC=3</span>.</li>
</ul>

<h2 class="person">Person 2 - يوسف محمد عبد العليم: الموديل والـ fitness</h2>
<div class="file">File: wsn/model.py</div>
<ul>
  <li>الـ <span class="m">Individual</span>: مصفوفة إحداثيات (<span class="m">80 x 2</span>) و <span class="m">flags</span> للتفعيل. <span class="m">random_individual</span> بتدي عدد محدد من السنسورات الشغالة.</li>
  <li><span class="m">_graph</span> و <span class="m">reachable</span>: <span class="m">BFS</span> من الـ <span class="m">base</span> على جراف السنسورات (رابط لو المسافة أقل من أو تساوي <span class="m">rc</span> ومعاه <span class="m">LoS</span>). السنسور اللي مش واصل مبياخدش <span class="m">credit</span> تغطية.</li>
  <li><span class="m">coverage</span> بتعد الخلايا من السنسورات المتوصلة بس. <span class="m">connectivity</span> نسبة السنسورات الواصلة. <span class="m">components</span> بتدي المكونات المفصولة للـ <span class="m">MA</span>.</li>
  <li>مثال حساب: سنسور مفصول بيكلف <span class="m">-1 - 3 = -4</span>، وسنسور متوصل بيغطي خلية جديدة واحدة بيكسب <span class="m">+2 - 1 = +1</span>. اتختبر في <span class="m">test</span> الـ <span class="m">fitness</span>.</li>
</ul>

<h2 class="person">Person 3 - عمرو احمد محمد: الـ Genetic Algorithm</h2>
<div class="file">File: wsn/ga.py</div>
<ul>
  <li>التمثيل: <span class="m">pool</span> ثابت من <span class="m">80 slot</span> (إحداثيات <span class="m">+ active</span>). عمليات: <span class="m">tournament</span> حجم <span class="m">3</span>، <span class="m">uniform crossover</span> لكل <span class="m">slot</span> باحتمال <span class="m">0.9</span>، <span class="m">mutation</span> (<span class="m">jitter</span> حتى <span class="m">3</span> خلايا باحتمال <span class="m">0.15</span>، قلب <span class="m">active</span> باحتمال <span class="m">0.03</span>)، <span class="m">elitism 2</span>، و <span class="m">repair</span> بيطلع السنسور من العائق لأقرب خلية فاضية.</li>
  <li>البداية: بالظبط <span class="m">45</span> سنسور على شبكة <span class="m">7 x 7</span> <span class="m">jittered</span> (والزيادة بتتشال عشوائي)، وفيه <span class="m">test</span> إن العدد بالظبط <span class="m">45</span>.</li>
  <li>الميزانية بتتعد بالـ <span class="m">evaluations</span> مش <span class="m">generations</span>: الـ <span class="m">GA</span> عمل حوالي <span class="m">1,428 generation</span> على <span class="m">A</span>.</li>
  <li>النتيجة (<span class="m">A</span>، <span class="m">20 seeds</span>): <span class="m">fitness 17,689 +/- 43</span>، تغطية <span class="m">99.71 +/- 0.25%</span>، <span class="m">67.2 +/- 2.8</span> سنسور، <span class="m">0/20 feasible</span>. على <span class="m">B</span>: <span class="m">17,104 +/- 754</span> وتغطية <span class="m">95.91%</span> و <span class="m">0/5</span>. على <span class="m">C</span>: <span class="m">17,998 +/- 59</span> و <span class="m">99.30%</span> و <span class="m">0/5</span>.</li>
  <li>الـ <span class="m">GA-rand</span> (بداية عشوائية) على <span class="m">A</span>: <span class="m">17,656 +/- 64</span> و <span class="m">0/8</span> — يعني الـ <span class="m">jittered grid</span> هي اللي بتخلي الـ <span class="m">crossover</span> يشتغل.</li>
</ul>

<h2 class="person">Person 4 - حسن اشرف حسن السعداوى: الـ Memetic Algorithm</h2>
<div class="file">File: wsn/ma.py</div>
<ul>
  <li>الـ <span class="m">MA = GA + local search</span> على كل خامس <span class="m">offspring</span>: <span class="m">8</span> محاولات إصلاح، كل محاولة بتتحسب <span class="m">evaluation</span> وبتتقبل لو الـ <span class="m">fitness</span> اتحسن (<span class="m">Lamarckian</span>: الفرد المصلح بيورث).</li>
  <li>إصلاح التغطية: يختار خلية مش متغطية، وفي نص الحالات يشغل سنسور احتياطي عليها (بيبعد <span class="m">rc-1</span> عن أقرب سنسور لو بعيدة)، وإلا يحرك أقرب سنسور <span class="m">2</span> إلى <span class="m">4</span> خلايا ناحيتها.</li>
  <li>إصلاح الاتصال: يختار مكون مفصول عن الـ <span class="m">base</span> ويحرك أقرب سنسور فيه ناحية مكون الـ <span class="m">base</span>. إصلاح مش بيغير حاجة (مثال الشبكة متوصلة أصلا) مبيتحسبش <span class="m">evaluation</span>.</li>
  <li>النتيجة (<span class="m">A</span>، <span class="m">20 seeds</span>): <span class="m">fitness 17,740 +/- 2</span>، تغطية <span class="m">100.00%</span>، <span class="m">67.7 +/- 1.9</span> سنسور، <span class="m">20/20 feasible</span>، <span class="m">651 +/- 12 generation</span> (أقل من الـ <span class="m">GA</span> لأن الـ <span class="m">local search</span> بياكل <span class="m">evaluations</span>).</li>
  <li>على <span class="m">B</span>: <span class="m">17,824 +/- 2</span> و <span class="m">5/5</span>، وعلى <span class="m">C</span>: <span class="m">18,118 +/- 1</span> و <span class="m">5/5</span>. الـ <span class="m">MA</span> أحسن من الـ <span class="m">GA</span> بـ <span class="m">+51</span> على <span class="m">A</span> (<span class="m">p = 8.8e-5</span>) و <span class="m">+720.60</span> على <span class="m">B</span> و <span class="m">+119.80</span> على <span class="m">C</span>، بس <span class="m">B</span> و <span class="m">C</span> بـ <span class="m">p = 0.062</span> (أقل <span class="m">p</span> ممكن بـ <span class="m">5</span> أزواج).</li>
</ul>

<h2 class="person">Person 5 - انطون مجدي سامي جاد: الـ baselines والتجارب والإحصاء و 3.8</h2>
<div class="file">File: wsn/baselines.py + experiments/ + experiments/backtracking_relays.py</div>
<ul>
  <li><span class="m">Random search</span>: أفراد <span class="m">grid</span> عشوائية (<span class="m">45</span> إلى <span class="m">80</span> سنسور) بنفس الميزانية، <span class="m">6 seeds</span>: تغطية <span class="m">99.97%</span> بس دايما حوالي <span class="m">80</span> سنسور، <span class="m">fitness 17,723 +/- 5</span>، <span class="m">1/6 feasible</span>.</li>
  <li><span class="m">Greedy set cover</span>: كل مرة يحط سنسور في الخلية اللي بتغطي أكتر خلايا جديدة وتوصل بالشبكة. حتمي ومالوش ميزانية: على <span class="m">A</span> <span class="m">63</span> سنسور (<span class="m">17,745</span>)، بعد الـ <span class="m">redundancy pruning</span> <span class="m">61</span> سنسور (<span class="m">17,747</span>)؛ على <span class="m">B</span> <span class="m">72</span> ثم <span class="m">69</span>؛ وعلى <span class="m">C</span> <span class="m">64</span> ثم <span class="m">62</span>.</li>
  <li>التجارب: <span class="m">A</span>: <span class="m">GA</span> و <span class="m">MA</span> بـ <span class="m">20 seed</span>، والباقي (<span class="m">random-init</span>، <span class="m">unguided</span>، <span class="m">random search</span>) <span class="m">6</span> إلى <span class="m">8 seeds</span>. <span class="m">B</span> و <span class="m">C</span>: <span class="m">5 seeds</span>. بتتكمل من آخر نقطة. الإحصاء: <span class="m">paired Wilcoxon</span> لأن <span class="m">GA</span> و <span class="m">MA</span> بنفس الـ <span class="m">seeds</span>، و <span class="m">Holm</span> للتصحيح، و <span class="m">Cliff's delta</span> و <span class="m">bootstrap CI</span>.</li>
  <li><span class="m">3.8</span> (جديدة، <span class="m">3</span> درجات): <span class="m">exact relay search</span> بالـ <span class="m">backtracking</span> — بيدي أقل عدد <span class="m">relays</span> بتوصل السنسورات الثابتة بالـ <span class="m">base</span>. إثبات الـ <span class="m">exactness</span>: اتقارن بـ <span class="m">brute force</span> على <span class="m">5</span> أمثلة صغيرة وطلعوا نفس النتيجة. الأرقام: <span class="m">1</span> إلى <span class="m">3 relays</span> في <span class="m">2</span> إلى <span class="m">114 node</span>. وعلى الـ <span class="m">deployment</span> الحقيقي (<span class="m">terrain B</span>، <span class="m">50</span> سنسور، <span class="m">31</span> متوصل) الـ <span class="m">search</span> عمل <span class="m">44,276 node</span> في <span class="m">45</span> ثانية من غير <span class="m">proof</span>، والـ <span class="m">greedy</span> بيوصل بـ <span class="m">42 relay</span> — يعني الأداة دي للـ <span class="m">subproblem</span> بس.</li>
  <li>مقارنة مع الـ <span class="m">MA</span>: على نفس المثال الصغير الـ <span class="m">exact</span> طلع <span class="m">2 relays</span> في <span class="m">0.30</span> ثانية و <span class="m">47 node</span>، والـ <span class="m">MA repair</span> وصّل الشبكة في <span class="m">13</span> محاولة (حوالي <span class="m">1 ms</span>) بتحريك <span class="m">2</span> سنسور والتغطية زادت من <span class="m">524</span> لـ <span class="m">550</span> خلية.</li>
</ul>

<h2 class="person">Person 6 - احمد هشام محمد فتحي: الـ plots والـ GUI والـ runner والـ tests والتقرير</h2>
<div class="file">File: wsn/plots.py + gui.py + wsn/run_single.py + main.py + tests/ + report</div>
<ul>
  <li><span class="m">plots.py</span>: خريطة الانتشار (أخضر متغطي، رمادي مش متغطي، غامق عائق، خطوط اتصال، نجمة <span class="m">base</span>، برتقالي سنسور مفصول) ومنحنى التقارب <span class="m">mean +/- std</span>. خرائط الانتشار هي أحسن <span class="m">run</span> مش <span class="m">run</span> عادي، ومكتوب في الـ <span class="m">README</span>.</li>
  <li><span class="m">GUI</span> (<span class="m">3</span> درجات لو ناقصة): <span class="m">gui.py</span>. المدخلات: <span class="m">terrain</span> (<span class="m">A/B/C</span>)، <span class="m">method</span> (<span class="m">GA/MA</span>)، <span class="m">seed</span>، <span class="m">population</span>، <span class="m">budget</span>، <span class="m">tournament</span>، <span class="m">crossover</span>، <span class="m">survivors</span>، <span class="m">elitism</span>، <span class="m">jitter</span>، <span class="m">add/remove</span>، <span class="m">rs</span> و <span class="m">rc</span>، <span class="m">pool size</span>، عدد السنسورات في البداية، و <span class="m">LS_EVERY</span> و <span class="m">LS_ROUNDS</span> للـ <span class="m">MA</span> — وكلهم <span class="m">defaults</span> من <span class="m">config.py</span>.</li>
  <li>مخرجات الـ <span class="m">GUI</span>: <span class="m">fitness</span>، <span class="m">coverage %</span>، <span class="m">connected %</span>، عدد السنسورات، وتحتها <span class="m">generations</span> و <span class="m">evaluations</span> و <span class="m">wall time</span> و <span class="m">feasible indicator</span>، وجنب الأرقام رسم الـ <span class="m">deployment</span> (سنسورات، تغطية، عوائق، خطوط، <span class="m">base</span>) ورسم منحنى الـ <span class="m">fitness</span> لنفس الـ <span class="m">run</span>. الـ <span class="m">layout</span> كده عشان الرقم لوحده بيخبي الفرق بين ثقب صغير بعيد وثقب كبير قريب.</li>
  <li><span class="m">main.py</span> بيشغل <span class="m">run</span> واحد <span class="m">GA</span> وواحد <span class="m">MA</span> ويحفظ الصور. <span class="m">run_single.py</span> هو الـ <span class="m">core</span> اللي الـ <span class="m">GUI</span> بينادي عليه، وكل حاجة بتتبعت له صريحة من غير <span class="m">global state</span>.</li>
  <li><span class="m">tests</span>: <span class="m">LoS</span> متماثل ومحجوب، <span class="m">nearest free</span>، سنسور مفصول مبياخدش تغطية، الميزانية بالظبط، عدد السنسورات في الـ <span class="m">init</span>، الاتصال <span class="m">multi-hop</span>، معادلة الـ <span class="m">fitness</span>، و <span class="m">feasibility</span> للـ <span class="m">greedy</span> والـ <span class="m">pruning</span>.</li>
  <li>التقرير: <span class="m">45</span> صفحة، <span class="m">11 figure</span>، <span class="m">5 tables</span>، <span class="m">6 references</span> في <span class="m">6.2</span>: <span class="m">Assis et al.</span> (<span class="m">Applied Soft Computing</span>)، <span class="m">Rebai et al.</span> (<span class="m">Computers &amp; Operations Research</span>)، <span class="m">Yoon &amp; Kim</span> (<span class="m">IEEE TCYB 2022</span>)، <span class="m">Chen et al.</span> (<span class="m">Sensors 2014</span>)، <span class="m">Chen et al.</span> (<span class="m">IEEE TCYB 2015</span>)، <span class="m">Zhang &amp; Hou</span> (<span class="m">AHSWN 2005</span>).</li>
</ul>



</body></html>"""

html = HTML_DOC.replace('/*CSSHERE*/', CSS)
io.open("/tmp/div.html", "w", encoding="utf-8").write(html)
HTML(string=html, base_url="/tmp").write_pdf("/downloads/WSN-Study-Division.pdf")
print("wrote /downloads/WSN-Study-Division.pdf")
