# Full-corpus eval draft review

149 drafts from `00zentai.pdf` (913 chunks), by claude-sonnet-5-5 ($0.42). Settings: `--paraphrase` (questions reworded, not copied from the passage), `--english 0.2`, `--skip-covered data/eval/qa_full.jsonl` (no pages the existing 56 already test).

**Automatic checks:**
- Every figure in every answer appears in its passage; the 3 exceptions are English unit conversions, checked by hand.
- No vague 「この資料」-style references.
- The median copied stretch in Japanese questions is 15 characters, against 23 in the first set.

**Recommendation:** drop 18 (✗), keep **131** (101 Japanese, 30 English). Together with the 56 remapped questions that makes **187**. ✓* = checked by hand against the source text. Change any verdict you disagree with.

| id | lang | pages | question | answer | verdict |
|---|---|---|---|---|---|
| 000 | ja | p81 | 日本の情報通信産業の名目GDPは2024年にいくらで、前年と比べて何%増えたか。 | 71.7兆円で、前年(67.5兆円)から6.1%増加した。 | **✓ keep** |
| 001 | ja | p227 | 総務省が高齢者等のデジタル活用支援のため2021年度から2025年度まで実施した事業で、2025年度に携帯電話ショップ等を中心に講習会が開かれたのは全国で何か所以上か。 | 6,000か所以上 | **✓ keep** |
| 002 | ja | p18,19 | 令和8年版情報通信白書では、生成AIの利用に伴うネガティブな側面として、大規模言語モデルの学習によるエネルギー消費、偽・誤情報の生成・拡散リスクのほかに、どのようなリスクが挙げられていますか? | 過度な利用による批判的思考力の低下リスク | **✓ keep** |
| 003 | en | p139,140 | In a survey comparing countries on awareness that using platform companies' services and apps involves providing personal data, what percentage of respondents in Japan said they were aware (combining "well aware" and "somewhat aware"), and which country had the highest share? | Japan: 44.7% (about 40%); the United States had the highest share at 76.4%. | **✓* keep** — Checked against the source: 44.7%, US 76.4%. |
| 004 | en | p73 | In the survey on generative AI risk awareness in Japan, besides the risk of mistaking sophisticated fakes for genuine content, which two risks had the highest combined share of respondents who felt they were "very risky" or "somewhat risky"? | The risk that inappropriate AI judgments result in harm to human life or property, and the risk of AI being used for crimes or other purposes by malicious actors. | **✓ keep** |
| 005 | ja | p210 | トラストサービスのうち、文書の発行元を確認できる仕組みで、総務大臣告示に基づく認定制度があるものは何ですか? | eシール | **✓ keep** |
| 006 | ja | p200 | BS放送および東経110度CS放送で2018年12月に開始された4K・8K衛星放送に対応する受信機等の累計出荷台数は、2026年3月時点でおよそ何台に達しているか。 | 約2,570万台 | **✓ keep** |
| 007 | ja | p205 | 放送法施行規則第八十六条第一項に基づく認定基幹放送事業者(協会及び学園を除く)の事業計画書・事業収支見積書の変更の届出に関する事項を定めた総務省告示は、令和何年の第何号か。 | 令和8年総務省告示第158号 | **✗ drop** — Correct, but taken from a legal-notice footnote (告示 number). |
| 008 | en | p246 | Under Canada's 2025 G7 presidency, what toolkit built on the outcomes of the Hiroshima AI Process was developed and released to promote trustworthy AI adoption? | The "Toolkit for AI adoption by small and medium-sized enterprises (SMEs)" | **✓ keep** |
| 009 | ja | p181 | 公益社団法人全国消費生活相談員協会で常務理事を務めている構成員の氏名は? | 西村真由美 | **✗ drop** — Asks for one member's name on a committee roster; trivia. |
| 010 | ja | p117 | 国連貿易開発会議(UNCTAD)のデータによると、ICT機器・端末の輸出入で日本は何年以降、輸入超過の状態が続いていますか。 | 2010年以降 | **✓ keep** |
| 011 | ja | p67 | 汎用自律人型AIロボットの開発を目指すプロジェクトでは、2030年までにどのようなプロトタイプの開発等が目標とされていますか? | 特定の現場における特定のタスクについて、人による支援のもと、実用上違和感なく状況の変化に対応しながら一連のタスクを完遂でき、民間投資対象となり得る汎用自律人型AIロボットのプロトタイプ。 | **✓ keep** |
| 012 | ja | p208 | ドメイン名とIPアドレスの対応づけを電子証明書で検証し、サーバーのなりすましなどを防ぐ技術であるDNSSECは、何の略称ですか? | DNS Security Extensions | **? check** — DNSSEC's expansion is general knowledge: a model can answer without retrieval. Keep, or drop. |
| 013 | ja | p11 | 情報通信に関する白書の第7節「ICTサービス及びコンテンツ」で、国民生活におけるデジタル活用の動向のうち「デジタルサービスの活用状況」の項目は、目次上で何ページに載っていますか。 | 125ページ | **✗ drop** — Table-of-contents question (page number of a section), not about content. |
| 014 | en | p184,185 | What measures is Japan's Ministry of Internal Affairs and Communications promoting to prevent mobile base station outages caused by power failures or transmission line disconnections during disasters? | Installing larger-capacity storage batteries, using satellite links, and making optical fiber routes redundant (two routes) to strengthen mobile base station functions. | **✓ keep** |
| 015 | ja | p196 | 平日平均でテレビを1日15分以上見る人の割合(行為者率)のデータは、どの機関のどの調査によるものですか。 | NHK放送文化研究所「国民生活時間調査」 | **✗ drop** — Asks for a chart's data source (source line). |
| 016 | ja | p236 | 総務省が2020年3月に策定した、2025年の大阪・関西万博も見据えてNICTの多言語翻訳技術を高度化するための計画の名称は何ですか? | グローバルコミュニケーション計画2025 | **✓ keep** |
| 017 | en | p3 | How many countries and regions made up the Friends Group that agreed with Japan's call for cooperation toward safe, secure and trustworthy AI at the second in-person meeting of the Hiroshima AI Process Friends Group held in March? | 66 countries and regions | **✓ keep** |
| 018 | en | p255 | When was the Japan-Korea ICT policy dialogue held between Japan's Ministry of Internal Affairs and Communications and South Korea's Ministry of Science and ICT, and which ICT topics were discussed? | It was held in December 2023, and the two sides exchanged views on ICT matters of mutual interest, including AI and Open RAN. | **✓ keep** |
| 019 | ja | p199 | 地上基幹放送の中継局を廃止する際の視聴継続措置の実施及び公表義務に関する望ましい対応についてのガイドラインは、何年何月何日に公表されましたか? | 2025年9月19日 | **✓ keep** |
| 020 | ja | p144 | オンライン上で最新のニュースを知りたいときの行動について尋ねた調査で、日本において最も割合が高かった行動は何で、その割合は何%でしたか? | 「ニュースサイト・アプリからのおすすめ情報をみる」で53.2% | **✓ keep** |
| 021 | en | p126 | In the white paper's discussion of Japan's data center market size (revenue), roughly what share is made up of equipment and services related to network infrastructure? | About half | **✓ keep** |
| 022 | ja | p232 | 次世代移動通信の推進体制を強化するため2024年4月に設立されたXGモバイル推進フォーラム(XGMF)で、2026年4月現在形成されているプロジェクトは何件ですか? | 19件 | **✓ keep** |
| 023 | ja | p69 | デジタル庁が経済産業省・総務省と協力して策定した、政府における生成AIのガバナンスや各府省庁の調達・利活用時のルールの考え方を示すガイドラインの名称は何ですか。 | 「行政の進化と革新のための生成AIの調達・利活用に係るガイドライン」 | **✓ keep** |
| 024 | ja | p168 | 2025年10月に総務省が情報通信審議会へ諮問した「ネットワーク環境の変化を踏まえた接続政策等の在り方」では、音声接続料に関してどの方式を原則とすることの検討が行われていますか? | ビル&キープ方式の原則化 | **✓ keep** |
| 025 | ja | p11 | 白書の目次で、郵政事業と信書便事業の動向を扱う節は第何節で、何ページから始まっていますか。 | 第12節で、145ページから | **✗ drop** — Table-of-contents question (page number of a section), not about content. |
| 026 | ja | p10 | 情報通信白書の目次で、「人間とAIの健全な協働に向けて」を扱う第4節は何ページから始まりますか。 | 63ページ | **✗ drop** — Table-of-contents question (page number of a section), not about content. |
| 027 | ja | p10 | 情報通信に関する白書の目次で、「電気通信料金の国際比較」の項目は何ページに載っていますか? | 81ページ | **✗ drop** — Table-of-contents question (page number of a section), not about content. |
| 028 | en | p246 | What is the name of the first international policy framework on the development and use of advanced AI systems such as generative AI, which was produced under Japan's G7 presidency and endorsed in a G7 leaders' statement in December 2023? | The Hiroshima AI Process Comprehensive Policy Framework | **✓ keep** |
| 029 | ja | p222 | 大阪・関西万博で総務省が行った「未来を創るICTスタートアップによる取組発信」では、ステージ発表としてどのようなイベントが開催されましたか。 | 起業家万博のアルムナイ(同窓組織)イベント、及び近畿圏の高校生等によるピッチイベント。 | **✓ keep** |
| 030 | ja | p6 | 情報通信白書の第II部第1章「ICT市場の動向」のうち、我が国の電波の利用状況を扱う節は第何節で、目次では何ページから始まっていますか? | 第4節で、96ページから始まる。 | **✗ drop** — Table-of-contents question (page number of a section), not about content. |
| 031 | ja | p182 | 5Gの主要性能のうち、1平方キロメートルあたりに接続できる機器数はどのくらいとされていますか? | 100万台/km2 | **✓ keep** |
| 032 | ja | p253 | 日米デジタルエコノミーに関する対話(DDE)の第14回官民会合・政府間会合は、いつ、どのような形式で開催されましたか? | 2024年2月6日及び7日に、対面とオンラインのハイブリッドで開催された。 | **✓ keep** |
| 033 | ja | p121 | 世界のEC市場の売上高は、2025年の見込みからどれだけ拡大して2029年にはいくらになると予測されていますか? | 2025年の8.0兆ドルから2029年には11.1兆ドルまで拡大すると予測されている。 | **✓ keep** |
| 034 | ja | p192 | 電波政策の検討のうち、「電波の利用環境の在り方」では、どのような点について検討することとされていますか。 | 電波の利用状況の変化等を踏まえ、意図せず発射される混信等の増加に対応するための電波監視の在り方や、人体に対する電波の安全性に関する研究の方向性など、無線システムが安心して利用できる環境を確保するための方策の在り方。 | **✓ keep** |
| 035 | ja | p263 | 総務省が2025年度から、自治体窓口事務を受託する過疎地の郵便局等に対し、市町村が行政サービスや住民生活支援サービスを委託する際の初期経費について講じている特別交付税措置の措置率はいくつか。 | 0.5 | **✓* keep** — Checked: 特別交付税措置(措置率0.5). |
| 036 | ja | p219 | テレワークの先進事例を選定・公表して導入を後押しするため、総務省が十分な利用実績のある企業・団体への表彰を始めたのは何年からですか? | 2015年 | **✓ keep** |
| 037 | ja | p122 | (empty) | 提示された一節は図表のタイトルと出典URLのみで、質問の根拠となる数値や事実の記述がないため、条件を満たす質問を作成できません。 | **✗ drop** — Empty question: the passage was only a figure title and URL, and the model declined. |
| 038 | ja | p197 | 「情報空間の多様化に対応した今後の放送事業の在り方」について、総務省が情報通信審議会に諮問を行ったのは何年何月何日ですか。 | 2026年5月8日 | **✓ keep** |
| 039 | en | p265 | In the Universal Postal Union (UPU) elections where Japan was elected near the top, how many seats does the Council of Administration have, and how many seats does the Postal Operations Council have? | The Council of Administration has 41 seats and the Postal Operations Council has 48 seats. | **✓ keep** |
| 040 | en | p224 | In the white paper's section on countering false and misleading information during disasters and elections, what harm is said to result when unverified information spreads on social media after a disaster? | It can cause public misunderstanding and confusion, and may hinder prompt lifesaving and rescue operations and smooth recovery and reconstruction efforts. | **✓ keep** |
| 041 | ja | p127,128 | 日本のパブリッククラウドサービス市場の2025年の規模は、前年比20.3%増で何兆円になりましたか? | 4兆4,930億円 | **✓ keep** |
| 042 | en | p174 | In Japan's discussions on emergency inter-operator roaming, what target timing for introducing both roaming methods was set in the third report compiled in May 2024? | Around the end of fiscal year 2025 (end of FY2025) | **✓ keep** |
| 043 | en | p127 | What is the projected global public cloud services revenue for 2025, and what is its year-over-year growth rate, according to the Japanese government's information and communications white paper data collection? | US$980.3 billion (9,803億ドル), up 22.4% from the previous year | **✓ keep** — US$980.3 billion = 9,803億ドル in the source. |
| 044 | ja | p252 | 電子商取引協定をWTO協定に組み込むためのコンセンサスが得られていない中、有志国の間で同協定を実施するために2026年3月に発出された宣言には、日本を含めて何か国のWTO加盟国が参加していますか。 | 66か国 | **✓ keep** |
| 045 | ja | p122 | StatCounterの2026年5月15日取得データによると、世界のパソコン(デスクトップ)における検索サービスのシェアは、GoogleとBingでそれぞれ何%ですか? | Googleが47.5%、Bingが46.9% | **✎ corrected 2026-11-26** — the source says these shares are for 日本, not 世界; found when Haiku flagged it in the answer eval. In qa_full.jsonl the question now says 日本 |
| 046 | ja | p202 | 新しい資本主義のグランドデザイン及び実行計画2025年改訂版で、日本発コンテンツの海外市場規模について2033年までに掲げられている目標額はいくらですか。 | 20兆円 | **✓ keep** |
| 047 | en | p156 | In the white paper's discussion of RPA adoption by Japanese municipalities, which policy area has the largest number of RPA deployments, and which area ranks second? | "Finance, accounting and financial affairs" has the most deployments, followed by "Child welfare and child-rearing" in second place. | **✓ keep** |
| 048 | ja | p259,260 | 2025年10月の日ASEAN首脳会議で採択された、日ASEAN間で初めてのデジタル分野の共同声明の名称は何ですか。 | 「安全、安心で信頼できるAIの推進に関する日ASEANデジタル大臣共同声明」 | **✓ keep** |
| 049 | en | p191 | What is the name of the program in which Japan's Ministry of Internal Affairs and Communications buys radio equipment sold on the market, such as through online shopping, tests whether it meets the weak radio equipment standard, and publishes the results every year to inform consumers? | The "radio equipment test purchase test" (無線設備試買テスト) | **✓ keep** |
| 050 | ja | p225 | 総務省が「ICT活用のためのリテラシー向上に関するロードマップ」を公表したのは何年何月ですか。 | 2023年6月 | **✓ keep** |
| 051 | ja | p244 | 2023年10月に日本・英国・オーストラリア・カナダ・米国の5か国で立ち上げられた電気通信分野の国際的な連合は、2025年1月にどのテーマに関する成果文書を公表しましたか。 | オープンRAN及びAI | **✓ keep** |
| 052 | ja | p68 | 株式会社Preferred Roboticsが、KDDI本社に導入したと発表した自律搬送ロボットの製品名は何ですか? | カチャカプロ | **✓ keep** |
| 053 | en | p106 | In fiscal 2024, how many broadcast suspension incidents in Japan were classified as major incidents, and roughly what share of all incidents did they account for? | 33 major incidents, about 10% of the 339 total broadcast suspension incidents. | **✓ keep** |
| 054 | ja | p242 | 日本方式の地上デジタルテレビ放送を採用している国は、日本を含めて全部で何か国ですか?また、海外の採用国として初めて全土でアナログ放送の停波を完了したのはどの国ですか? | 日本を含む20か国。初めて全土でアナログ放送停波を完了した国はボツワナ(2022年10月)。 | **✓ keep** |
| 055 | ja | p161 | ゆうちょ銀行の貯金残高(国営時代の郵便貯金を含む)について、2025年度末の残高は、1999年度末のピーク時と比べて何兆円減少しているか。 | 73.9兆円(28.4%)減少している(186.1兆円、ピーク時は260.0兆円) | **✓ keep** |
| 056 | ja | p74 | 国際大学グローバル・コミュニケーション・センターの山口真一教授は、AI技術を用いた偽・誤情報の検知技術が現実に有効に機能するために何が重要だと述べていますか? | 人々の通常の利用の中に組み込む自然な「仕掛け」 | **✓ keep** |
| 057 | ja | p172 | メタル固定電話のサービス移行に関する委員会が、2026年4月からの先行的な移行開始までに取り組む事項として、モバイル網を活用した固定電話サービスを光整備エリアで例外的に提供できるとしたのはどのような場合ですか? | 建物の配管等の都合でFTTHを利用できない場合や、利用者が希望した場合といった個別具体的な事情がある場合。 | **✓ keep** |
| 058 | ja | p212 | サイバーセキュリティ分野の実践演習基盤CYROPでは、CYDERと同等の演習環境をどのような目的で開発・提供していますか? | CYDERと同等の演習基盤をNICT以外の組織でも活用できるようにするため。 | **✓ keep** |
| 059 | ja | p257,258 | 2025年8月に横浜で開かれた第9回アフリカ開発会議(TICAD9)で、総務省が公式テーマ別イベントとして開催したセミナーの題名は何ですか? | 「デジタルインパクトinアフリカ-通信インフラ普及の重要性と方策-」 | **✓ keep** |
| 060 | en | p213 | Through which NICT research center is Japan's Ministry of Internal Affairs and Communications conducting joint research with five North American organizations on verifying AI systems' own security against cyberattacks? | NICT's AI Security Research Center (CREATE) | **✓ keep** |
| 061 | ja | p250 | WTDC-25で採択された、2026年から2029年までを対象とする計画と、2028年から2031年までを対象とする計画は、それぞれ何と呼ばれているか。 | 2026-2029行動計画、および2028-2031戦略計画(いずれもWTDC-25宣言とともに採択) | **✓ keep** |
| 062 | ja | p108 | パソコンやスマートフォン向けなどインターネット経由で流通するコンテンツの市場規模は、全体でいくらで、そのうち映像系ソフトが占める割合は何%か。 | 市場規模は6兆7,526億円で、映像系ソフトの構成比は56.6%。 | **✓ keep** |
| 063 | en | p164 | Which three business sectors were named as potentially covered by the system for ensuring stable provision of specified critical infrastructure services under the Economic Security Promotion Act enacted in May 2022 (Act No. 43 of 2022), within the telecommunications, broadcasting and postal fields? | Telecommunications business, broadcasting business, and postal business. | **✓ keep** |
| 064 | ja | p154 | 早稲田大学の世界デジタル政府ランキングの最新回で、日本は前回の11位から何位に順位を上げましたか? | 9位 | **✓ keep** |
| 065 | en | p231,232 | What does the white paper say companies must do to achieve results in international standardization activities, and what kind of top-level involvement does it call for? | Companies need to treat international standardization as part of their own business strategy, and approach it strategically with commitment from management. | **✓ keep** |
| 066 | ja | p211 | NICTが提供する演習基盤CYROPは、サイバーセキュリティ演習に必要な演習環境や演習教材を、何年度から民間企業・教育機関等に提供しているか。 | 2023年度 | **✓ keep** |
| 067 | ja | p213 | 総務省が2023年度から実証事業として進めてきたサイバー関連の取組は、どの時期から本格的な事業として開始されましたか? | 2025年12月 | **✗ drop** — 「サイバー関連の取組」 is ambiguous across the whole paper; 129 already covers CYXROSS. |
| 068 | en | p185 | In which month and year did Japan host the meeting of the working group in which the Ministry of Internal Affairs and Communications promotes standardization activities by submitting Japanese contribution documents, in order to maintain and enhance Japan's presence? | June 2025 | **✓ keep** |
| 069 | en | p232 | In fiscal 2025, how many implementers of R&D projects selected under the Strategic Program for Social Implementation and Overseas Expansion (Business Strategy Support Type) received support for their international standardization activities? | 9 implementers | **✓ keep** |
| 070 | ja | p12 | 白書の目次で、「電気通信インフラの安全・信頼性の確保」の項目の下に(1)として挙げられている取組は何ですか。 | 国際海底ケーブルの防護策 | **✗ drop** — Table-of-contents question (page number of a section), not about content. |
| 071 | en | p207 | Since which month and year have the Ministry of Internal Affairs and Communications, NICT, and internet service providers jointly run the NOTICE project, which surveys IoT devices on the internet that use easily guessed passwords and alerts their users? | February 2019 | **✓ keep** |
| 072 | ja | p132 | 国内の情報セキュリティ製品市場で、2024年と2025年のベンダー別売上シェアを集計すると、シェア1%以上の企業のうち外資系企業が占める割合はどの程度だったか。 | 2024年・2025年ともに6割程度 | **✓ keep** |
| 073 | ja | p188,189 | 自動運転の高度化に向けて、世界的にV2X通信システムの実証・実装に活用が進んでいる周波数帯は何で、日本でもその導入に向けた検討が進められているのはどの帯域ですか? | 5.9GHz帯 | **✓ keep** |
| 074 | en | p190,191 | In Japan's radio policy trends, which type of wireless power transfer system's leaked radio waves is Japan taking the lead in studying technology to prevent interference with existing radio stations, as international standards for wireless power transfer systems move into full-scale discussion? | Wireless power transfer systems for electric vehicles | **✓ keep** |
| 075 | en | p249 | Which international meeting of the ITU's Radiocommunication Sector is responsible for revising the Radio Regulations that define international frequency allocations, and how often is it held? | The World Radiocommunication Conference (WRC), held once every 3 to 4 years. | **✓ keep** |
| 076 | ja | p98,99 | 国内衛星通信サービスの市場規模の推移及び予測において、市場規模の算出対象に含まれているサービスは何ですか。 | 通信事業者が提供する衛星電話およびGEO/MEO、LEO、HAPSによる衛星データ通信サービス、公共交通事業者(航空機・旅客船等)による機内・船内WiFiサービス、スマートフォンによる直接衛星通信サービス。 | **✓ keep** |
| 077 | ja | p179 | 電気通信事業者間の紛争処理を担う委員会が持つ3つの機能は何ですか。 | あっせん・仲裁、総務大臣からの諮問に対する審議・答申、総務大臣に対する勧告 | **✓ keep** |
| 078 | ja | p223 | 警察が集計したSNS型投資詐欺について、2025年1月から12月の1年間の認知件数は何件で、前年と比べて何%増加したか。 | 9,523件で、前年比+48.5% | **✓ keep** |
| 079 | ja | p180,181 | 総務省が電波利用の将来像や電波有効利用に向けた新たな目標設定・実現方策を検討するために2023年11月に開催した懇談会は何という名称ですか。 | デジタルビジネス拡大に向けた電波政策懇談会 | **✓ keep** |
| 080 | ja | p65 | 東京大学の岡田慧教授らの研究グループが開発した、折り曲げ可能で切り貼りして使える触覚センサシートには、約20cm四方に合計何個のセンサが搭載されていますか。 | 476個(28×17) | **✓ keep** |
| 081 | ja | p198 | 「デジタル時代における放送制度の在り方に関する検討会」のもとで、第3期(令和6年3月~12月)に設置された衛星放送ワーキンググループの主査は誰か。 | 伊東晋名誉教授 | **✓ keep** |
| 082 | en | p213,214 | In May 2026, Japan's government began examining cybersecurity measures to address more capable frontier AI models, such as Anthropic's Claude Mythos Preview. Which two perspectives did it use for this examination? | Responding to critical infrastructure, and responding when vulnerabilities are discovered and fixed. | **✓ keep** |
| 083 | ja | p71 | アイデア発想の実験で、AIを使った群と使わなかった群の成果を複数分野の専門家らが客観的に評価した結果、AI利用群はどのような点で優れていると明らかになったか。 | AIを使用した群は、使用しなかった群に比べ、より短時間で高品質なアイデアを発想できた。 | **✓ keep** |
| 084 | ja | p93 | 静止衛星よりも低い高度を周回する非静止の通信衛星が、静止衛星と比べて伝送遅延が小さく高速大容量通信ができる一方で、多数の衛星を同時に運用しなければならないのはなぜですか。 | 衛星が上空を短時間で移動してしまうため。 | **✓ keep** |
| 085 | ja | p217 | 2025年度に政府が設置した「地域未来戦略本部」の地域未来戦略では、地域ごとの戦略産業クラスター形成や地場産業の成長に向けて、どのような3つの類型の計画を進めることとされていますか。 | 戦略産業クラスター計画、地域産業クラスター計画、地場産業成長プラン | **✓ keep** |
| 086 | ja | p251 | 2023年10月に京都の国立京都国際会館で開かれたIGF(インターネット・ガバナンス・フォーラム)の会合は第何回で、現地参加者は何人以上でしたか。 | 第18回で、現地参加者は6,000人以上(オンラインを含めると約1万人) | **✓ keep** |
| 087 | ja | p179,180 | 2001年11月の委員会設立から2026年3月末までに、総務大臣への勧告は何件行われましたか。 | 3件 | **✓ keep** |
| 088 | en | p209 | By what fiscal year is the roadmap for the planned migration of government agencies to post-quantum cryptography (PQC) scheduled to be formulated, following the interim report? | Within fiscal year 2026 (FY2026). | **✓ keep** |
| 089 | ja | p11 | 情報通信白書の目次では、各国企業のデジタル化の状況に続く「テレワーク・オンライン会議」の項目は何ページに載っていますか。 | 136ページ | **✗ drop** — Table-of-contents question (page number of a section), not about content. |
| 090 | ja | p205 | 字幕放送・解説放送・手話放送の普及目標を定めた、視聴覚障害者等のテレビ情報アクセスに関する指針は何という名称で、何年何月に策定され、いつ改定されましたか? | 「放送分野における情報アクセシビリティに関する指針」。2018年2月に策定され、2023年10月に改定された。 | **✓ keep** |
| 091 | ja | p13 | 目次上で「量子技術」の節にはどのような小項目が2つ設けられており、その節は何ページから始まりますか。 | 小項目は「量子技術に関する政策の動向」と「量子通信技術に関する取組」で、222ページから始まる。 | **✗ drop** — Table-of-contents question (page number of a section), not about content. |
| 092 | ja | p166 | 電気通信事業の今後の課題として、社会構造が「人口急減・超高齢化」に向かう中、地方創生のためにICTに期待される役割として挙げられている具体例は何ですか。 | 地域の産業基盤の強化や地方移住の促進 | **✓* keep** — Checked against the source. |
| 093 | ja | p237 | 総務省が量子ネットワークの実現に向けて開始した研究開発では、量子もつれ光源や量子メモリなどの技術開発のほかに、どのような基礎・基盤技術の確立を目指していますか? | 光時計等による高精度な位相同期技術と量子ネットワークの融合、多者間量子通信、量子通信プロトコル等 | **✓ keep** |
| 094 | ja | p233 | 2030年代のAI社会を支える次世代情報通信基盤の実現に向けて、日本が強みを持つ技術として社会実装と本格的な活用が不可欠とされているネットワーク技術は何ですか? | オール光ネットワーク技術 | **✓ keep** |
| 095 | ja | p229,230 | 総務省は、情報通信分野の技術政策として、どのような基盤の実現に向けた取組を中心に推進していますか。 | あらゆる産業や社会活動の基盤となり、国境を越えて活用されていくことが見込まれる次世代の情報通信基盤の実現に向けた取組 | **✗ drop** — Vague question with a long generic answer; hard to judge. |
| 096 | ja | p185 | WRC-23(2023年の世界無線通信会議)の決定で、アジア地域(第3地域)において、700MHz帯をHAPSの携帯電話用基地局として利用できるようになったのは、日本を含め何か国か。 | 14か国 | **✓ keep** |
| 097 | ja | p97,98 | オール光ネットワーク技術は、電気信号と光信号の変換を極力なくすことで、どのような特長を実現する次世代情報通信基盤の中核技術とされていますか。 | 低消費電力・低遅延・大容量 | **✓ keep** |
| 098 | ja | p95 | 電気通信事業者から報告される重大な事故の件数について、年度ごとの推移を単純に比較できないのは、2008年度と2015年度にそれぞれどのような報告基準の変更があったためですか。 | 2008年度から、電気通信役務の品質が低下した場合も重大な事故に該当することになり、2015年度から、電気通信サービス一律ではなくサービスの区分別の報告基準が定められたため。 | **✓ keep** |
| 099 | ja | p212 | 海外製のセキュリティ製品やサービスに頼り続けることの弊害として、M&Aや倒産が起きた場合にはどのようなおそれがあるとされていますか。 | 製品やサービスの提供停止が起き、代替手段がなくなる可能性がある。 | **✓ keep** |
| 100 | ja | p125,126 | 2025年11月時点で、世界のデータセンター数が最も多い国はどこで、その施設数はいくつですか? | 米国で、4,165か所 | **✓ keep** |
| 101 | ja | p6 | 情報通信に関する白書の目次で、「サイバーセキュリティ政策の動向」の節は何ページから始まっているか。 | 192ページ | **✗ drop** — Table-of-contents question (page number of a section), not about content. |
| 102 | ja | p112,113 | 世界のネットワーク機器の出荷額について、2025年の金額と前年からの増加率はどのくらいでしたか。 | 1,195億ドル(前年比10.9%増) | **✓ keep** |
| 103 | ja | p221 | 情報銀行の任意認定制度について、総務省と経済産業省が2018年6月にまとめた指針の名称と、その指針に基づいて認定制度を運用している団体はどこですか。 | 指針は「情報信託機能の認定に係る指針ver1.0」で、認定団体の一般社団法人日本IT団体連盟が認定制度を運用している。 | **✓ keep** |
| 104 | ja | p249 | 国際電気通信連合(ITU)の電気通信標準化局長として、2022年9月の全権委員会議で選出され2023年1月に就任した日本人は誰か。 | 尾上誠蔵氏(元日本電信電話株式会社CSSO) | **✓ keep** |
| 105 | ja | p127 | 世界のクラウドインフラサービス市場で、2025年第3四半期時点におけるMicrosoftの支出額シェアはおよそ何%か。 | 約20% | **✓ keep** |
| 106 | ja | p189 | 700MHz帯ITS通信について、多様な主体による電波の有効活用を進めるため、2025年12月に総務省が行った制度整備の内容は何ですか。 | 700MHz帯ITS通信を利用可能な免許人の範囲の追加等を行う制度整備 | **✓ keep** |
| 107 | ja | p215 | 専任のセキュリティ担当者がいない中小企業等でも最低限の対策を確実に行えるよう、テレワークのセキュリティに関する担当者向けチェックリスト形式の手引きが公表され始めたのは何年からですか? | 2020年 | **✓ keep** |
| 108 | ja | p174 | 総務省が非常時の事業者間ローミング導入に向けて2022年9月に開いた検討会が、同年12月の第1次報告書で、できる限り早期の導入を基本方針とした方式は何か。 | フルローミング方式 | **✓ keep** |
| 109 | ja | p229 | 電話リレーサービス提供業務の評価に関する報告書で、同業務はこれまでどのくらいの期間にわたり概ね適正・確実に実施されてきたと評価されましたか。 | 4年超 | **✓ keep** |
| 110 | ja | p176 | 総務省が電気通信サービスの消費者保護ルールの実効性を確保するため、関係者との情報共有・意見交換の場として全国各地域で毎年開催している会合は、年に何回開かれていますか? | 毎年2回(電気通信消費者支援連絡会を全国各地域で開催) | **✓ keep** |
| 111 | ja | p255 | 日独ICT政策協議の第8回会合は2024年11月に開かれましたが、Beyond 5G/6Gに関する協力趣意書に基づき、日本側の協力相手となっているドイツの省庁はどこですか。 | 連邦研究技術宇宙省(BMFTR) | **✓ keep** |
| 112 | ja | p147 | 日本・米国・ドイツ・中国の企業を対象にしたデジタル化の取組状況の調査で、日本の中小企業のうちデジタル化の取組を「未実施」と答えた割合はおよそどれくらいですか? | 約70% | **✓ keep** |
| 114 | ja | p236 | 2025年度の大阪・関西万博で、NICTが開発した翻訳エンジンを活用した翻訳アプリは、いくつの言語に対応して実装されましたか? | 31言語 | **✓ keep** |
| 115 | en | p4,5 | In the special feature of the Reiwa 8 (2026) edition of Japan's White Paper on Information and Communications, which focuses on the wide-ranging impacts of AI, which three foreign countries were surveyed alongside Japan on AI use by individuals and companies? | The United States, Germany, and China | **✓ keep** |
| 116 | en | p182,183 | According to Japan's "Digital Infrastructure Development Plan 2030" formulated in June 2025, how many 5G base stations and what nationwide and per-prefecture 5G population coverage rate are targeted by the end of FY2030? | 600,000 5G base stations, and 99% 5G population coverage nationwide and in each prefecture by the end of FY2030. | **✓ keep** — 600,000 = 60万局 in the source. |
| 117 | ja | p214 | 総務省が企業のテレワーク導入におけるセキュリティ上の不安を和らげるため、「テレワークセキュリティガイドライン」の策定・公表を始めたのは何年からですか? | 2004年 | **✓ keep** |
| 118 | ja | p77 | AI事業者ガイドラインの「共通の指針」で示されている10の原則のうち、各主体が取り組む事項ではなく、社会と連携した取組が期待される事項に位置づけられているのはどの3原則か。 | 教育・リテラシー、公正競争確保、イノベーション | **✓ keep** |
| 119 | ja | p216,217 | 2000年に情報通信技術戦略本部が設置された後に制定された、ICT利活用の基盤となる法律の名称と法律番号は何ですか。 | 高度情報通信ネットワーク社会形成基本法(平成12年法律第144号) | **✓ keep** |
| 120 | ja | p225,226 | 偽・誤情報に接触した人を対象にした調査で、何らかの手段で他者へ拡散していた人の割合はどれくらいでしたか? | 25.5% | **✓ keep** |
| 121 | ja | p115 | 企業向けルーターの日本市場で、2025年の出荷金額ベースのシェアが2位だったのはどのメーカーで、そのシェアは何%か。 | Yamaha(25.7%) | **✓ keep** |
| 122 | ja | p193,194 | 重点技術領域のうち、システム技術領域を構成する三つの項目は何ですか。 | フィジカルAI・IoTシステム、重要インフラ・ナショナルセキュリティシステム、次世代通信システム(B5G) | **✓ keep** |
| 123 | ja | p16,17 | 人工知能関連技術の研究開発及び活用の推進に関する法律(AI法)に基づく人工知能基本計画が、初めて閣議決定されたのはいつか。 | 2025年12月 | **✓ keep** |
| 124 | ja | p207 | IoT機器を悪用したサイバー攻撃への対策強化として、脆弱性のあるIoT機器やマルウェア感染済み端末を調査し、利用者への注意喚起やメーカーへの助言を行う取組が、NICTの業務として新たに位置付けられたのは何年度からか。 | 2024年度から | **✓ keep** |
| 125 | ja | p178 | 総務省が国民からの電話に関する相談を受け付けるために2025年6月に設置した窓口の通称は何ですか。 | でんわんセンター(迷惑電話対策相談窓口) | **✓ keep** |
| 126 | ja | p227 | 総務省が青少年のインターネット・リテラシー向上のため、2025年度に小学生・中学生・高校1年生を対象にテストを実施した指標の名称は何ですか? | 青少年がインターネットを安全に安心して活用するためのリテラシー指標(ILAS:Internet Literacy Assessment indicator for Students) | **✓ keep** |
| 127 | en | p224 | In the follow-up conducted in May 2025 (Reiwa 7) on how platform operators responded after the "hearing summary," what was found regarding items that had been marked as "non-public" or "no response"? | There were no updates for those items; they remained unchanged. | **✓ keep** |
| 128 | ja | p244 | 2024年度から内閣府の標準活用加速化支援事業を活用して進められている、国際標準化活動を支える人材基盤強化の取組では、どの分野の標準化(ルール形成)人材について、役割・知識・スキル等を体系化したスキルセットによる講習カリキュラム等を開発しているか。 | 情報通信・デジタル分野 | **✓ keep** |
| 129 | ja | p213 | 政府機関等の端末にNICTが開発したセンサーを入れて情報を集め、分析するサイバー脅威情報の収集・分析強化の取組は、何という名称で実施されているか。 | CYXROSS(サイクロス:CYNEX XROSS organ observatory project) | **✓ keep** |
| 130 | ja | p190 | 不要電波による無線設備への妨害の排除や電気・電子機器への障害防止を図るため、総務省が国内の規格化を進める際に受けている答申は、どの審議会によるものですか? | 情報通信審議会の答申 | **✓ keep** |
| 131 | ja | p208 | 総務省が自らのsoumu.go.jpドメインとそのサブドメインについて、2025年7月にDMARCポリシーをどの設定に変更したか。 | 「隔離」 | **✓ keep** |
| 132 | en | p177 | According to the white paper's discussion of consumer protection in telecommunications, approximately how many complaints and consultations per year does the telecommunications sector still receive, despite the government's measures such as revising the guidelines on consumer protection rules under the Telecommunications Business Act? | About 70,000 complaints and consultations per year | **✓ keep** — 70,000 = 約7万件 in the source. |
| 133 | ja | p250 | 2024年10月にインド・ニューデリーで開かれたITU-Tの世界電気通信標準化総会では、16年ぶりに研究委員会(SG)の統合が合意されたが、どのSG同士が統合され、新たにどのSGが設立されたか。 | SG9とSG16が統合され、新たにSG21が設立された。 | **✓ keep** |
| 134 | ja | p174,175 | 非常時事業者間ローミングについて、関連省令の改正等が公布された時期と、MNOが実際に導入した日はそれぞれいつですか。 | 省令の公布は2025年5月、MNOによる導入は2026年4月1日。 | **✓ keep** |
| 135 | ja | p3 | AIの利活用を進める際に注意すべきリスクとして、学習データの質の低さや「ハルシネーション」による誤情報のほかに、どのようなものが指摘されていますか。 | 学習時の大量電力消費による環境への負荷リスク、情報セキュリティリスク、雇用への悪影響リスク、過度な利用による依存リスク | **✓ keep** |
| 136 | ja | p221 | 総務省が文部科学省と連携し、学校外の事業者が持つデジタル学習システム間のデータ連携を可能にする基盤の参照モデルを策定したのは、何年度から何年度にかけてですか。 | 2021年度から2022年度にかけて | **✓ keep** |
| 137 | ja | p221,222 | 総務省が2023年度から実施している、芽出しの研究開発から事業化まで官民の役割分担のもとで一貫して支援する事業の名称は何ですか。 | スタートアップ創出型萌芽的研究開発支援事業 | **✓ keep** |
| 138 | ja | p171 | 固定電話の移行計画に関連して、総務省が2025年10月に情報通信審議会へ諮問した、移行に伴う利用者保護の在り方などの検討は、いつからのエリア単位での段階的なサービス終了等を前提としていますか。また、先行的な移行が始まるのはいつですか。 | 先行的な移行は2026年4月から一部エリアで行い、エリア単位での段階的なサービス終了等は2028年頃から行う予定。 | **✓ keep** |
| 139 | ja | p202 | 世界のコンテンツ市場が今後さらに成長すると見込まれる中、日本政府はコンテンツ産業をどのような産業として位置付けて戦略的に取り組むこととしているか。 | 基幹産業 | **✓ keep** |
| 140 | ja | p234 | 6Gを念頭に置いたIMT-2030の能力やユースケースなど全体像を示すフレームワーク勧告は、2023年11月にどの国際機関の部門で承認されましたか? | 国際電気通信連合無線通信部門(ITU-R) | **✓ keep** |
| 141 | ja | p11 | 白書の目次で、サイバーセキュリティに関する問題が引き起こす経済的損失の項目は、何ページに掲載されていますか。 | 120ページ | **✗ drop** — Table-of-contents question (page number of a section), not about content. |
| 142 | ja | p127 | 国別のデータセンター市場の売上高の推移と予測のグラフは、Statistaのどのサービスから、いつ取得したデータをもとに作成されましたか? | Statista Technology Market Insightsから2026年2月10日に取得したデータ | **✗ drop** — Asks for a chart's data source and retrieval date (source line). |
| 143 | ja | p101 | 2024年度の放送事業者全体の売上高のうち、NHKの経常事業収入は前年度比で何%減少し、金額はいくらでしたか? | 6,125億円(前年度比6.7%減) | **✓ keep** |
| 144 | en | p224 | In the Digital Advertising Working Group hearings held in October under the review council on issues, how many platform operators that had been asked to address impersonation-type "fake ads" on social media were interviewed? | Five platform operators | **✓ keep** |
| 145 | ja | p231 | 情報通信研究開発基金事業のうち、社会実装・海外展開を目指す戦略的プログラムで、情報通信審議会の中間答申を踏まえて重点技術分野とされているのは、オール光ネットワーク関連技術、仮想化ネットワーク関連技術のほかに何か。 | 非地上系ネットワーク(NTN:Non-Terrestrial Network)関連技術 | **✓ keep** |
| 146 | ja | p103 | 2025年度末時点で、BS放送を行う民間放送事業者のうち4K8K衛星放送を実施しているのは何社か。 | 8社 | **✓ keep** |
| 147 | ja | p66 | 令和8年版情報通信白書第I部の注で、近接覚センサ「TK-01N / TK-01G(開発中)」の出典として挙げられている企業はどこですか。 | 株式会社Thinker | **✗ drop** — Asks for a footnote's source company. |
| 148 | ja | p224 | なりすまし型「偽広告」など他人の権利を侵害する広告への対応状況を継続的に把握するため、2025年9月に策定された指針の名称は何ですか。 | デジタル広告の流通を巡る諸課題への対応に関するモニタリング指針 | **✓ keep** |
| 149 | ja | p266 | 日本の郵便システムの海外展開で、これまで主に取り組んできた地域はどこですか。 | 東南アジア | **✓ keep** |
