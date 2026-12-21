# Eval draft review

60 drafts by claude-sonnet-5-5 (cost $0.14). Every number in every answer was checked automatically against its source passage, and all passed.
Items marked ✓* were also checked by hand against the source text.

**Recommendation:** drop 4 (✗), keep 56 (47 Japanese, 9 English). Mark a different verdict in the right-hand column if you disagree.

| id | lang | source p. | question | answer | verdict |
|---|---|---|---|---|---|
| 000 | ja | n1210000 p12,13 | 電通が市場調査向けに開発した、1億人規模の仮想ペルソナを再現するAIモデルの名称は何ですか? | People Model | **✓ keep** |
| 001 | ja | n1210000 p25,26 | AI活用先進企業へのヒアリング調査で、部門ごとに生成AIの効果が見込める対象業務を選定しプロンプトのテンプレートを作成して社内展開した結果、社内の生成AI利用率が直近でどの水準に到達したとされている企業グループはどこで、その利用率はどの程度ですか? | 日清食品グループで、社内の生成AI利用率は直近で7割超に到達している。 | **✓ keep** |
| 002 | ja | n1210000 p14 | ソフトバンクの子会社Gen-AXが開発する、顧客対応の自動化を支援するサービス「X-Ghost」では、現在、顧客とやりとりを行うオペレーターAIと、どのような役割を担うAIが連携してサービスを提供しているか。 | 発話やシステムの挙動をリアルタイムで監視・制御するモニタリングAI | **✓ keep** |
| 003 | ja | n1110000 p2,3 | 2025年度個人向け調査と2024年度個人向け調査を比較した場合、日本・米国・ドイツ・中国のうち、何らかの生成AIサービスやテキスト生成AIサービスを「使っている(過去使ったことがある)」と回答した割合が最も大きく増加した国はどこか。 | 日本 | **✓* keep** |
| 004 | ja | n1210000 p7 | 企業における生成AIの活用により生じうる影響を尋ねた調査で、日本において「作業時間の短縮などによる業務の効率化」と回答した企業の割合は何%でしたか。 | 61.6% | **✓ keep** |
| 005 | en | n1210000 p18 | In Chugai Pharmaceutical's "Chugai AI Strategy" (including its "Chugai AI Vision"), what are the three pillars it sets out? | "AI Everyday", "AI Everywhere", and "AI Transformation" | **✓ keep** |
| 006 | ja | n1210000 p17 | 中外製薬が2020年に策定した全社の経営戦略は何という名称で、同社はその中でどの分野を2030年までの成長戦略の最も重要なキードライバーの一つに定めていますか? | 経営戦略は「TOP I 2030」で、キードライバーの一つはDX。 | **✓ keep** |
| 007 | ja | n1210000 p13,14 | 営業活動、カスタマーサポート、店舗対応など、顧客との接点における業務でのAI活用の事例として挙げられている企業はどこか。 | 明治安田生命、Gen-AX、イオン | **✓* keep** |
| 008 | ja | n1210000 p9 | パナソニックホールディングスの「設計AI」は、シミュレーションと組み合わせた設計プロセスにおいて、計算速度が従来の何倍に向上したとされていますか。 | 7倍 | **✓ keep** |
| 009 | en | n1210000 p17 | In the white paper's section presenting individual interviews with Japanese companies that are advanced in AI use, which aspects of their initiatives are reviewed? | The positioning of AI use in management strategy, human-AI collaboration, organizational structure and environment for promoting AI use, the effects of AI use, talent development and cultural reform, and the building of rules and governance. | **✗ drop** — Asks about the section's structure, not a fact; a six-item answer is hard to judge. |
| 010 | ja | n1210000 p11 | 伊藤忠テクノソリューションズが提供する、要件定義を支援するAIシステム「Acsim」を活用すると、従来1か月以上かかっていた要件定義のプロトタイピングはどの程度の時間に短縮できるとされていますか。 | 1時間 | **✓ keep** |
| 011 | ja | n1210000 p20 | AIを活用した創薬に取り組む企業が、生成AI登場以前の機械学習の時代から、内部統制上必要なリスク管理として行ってきたこととは何か。 | AIアルゴリズムをリスク評価によってカテゴライズし管理してきた。 | **✓ keep** |
| 012 | ja | n1210000 p2 | 生成AI活用による業務変革等に関する戦略や方針の状況を尋ねた調査で、日本において回答割合が最も高かった項目は何か。 | 「経営戦略のなかでAI活用の目的や方針が明示されている」 | **✓* keep** |
| 013 | ja | n1210000 p17,18 | 今回の調査(AI活用に関する企業ヒアリング)で協力した企業として挙げられている、製薬会社と鉄鋼関連の企業はそれぞれどこですか? | 製薬会社は中外製薬株式会社、鉄鋼関連の企業は小松鋼機株式会社 | **✗ drop** — 「鉄鋼関連」 is not in the paper (the model guessed from the name 小松鋼機). |
| 014 | en | n1110000 p10 | In the survey on how people perceive generative AI (the question "What kind of existence is generative AI?"), which response category was the second most common in Japan, compared with 'friend' in the US and China and 'counselor' in Germany? | "Dictionary/encyclopedia" (辞書・百科事典) | **✓ keep** |
| 015 | en | n1210000 p8 | In the white paper's overview of advanced corporate AI use cases by business area, which company is cited as actively using generative AI in research, and what central approach is it using to reform its overall business structure? | Chugai Pharmaceutical (中外製薬), which is pursuing reform of its overall business structure centered on "AI drug discovery." | **? check** — Two-part question. Keep, or cut to the company only. |
| 016 | ja | n1210000 p22 | AI活用先進企業へのヒアリングでは、AI活用を前提とした業務プロセスの再設計にあたり、各社が重要視している設計上の要素は何とされていますか? | 人間とAIの役割分担の設計 | **? check** — Same answer as draft-049 (人間とAIの役割分担), but different pages and wording. I'd keep both. |
| 017 | ja | n1110000 p6,7 | 生成AIサービスの利用目的(利用シーン)に関する国際比較調査で、日本および他の3か国のすべてにおいて、「定期的に利用している」と「過去に何度か利用したことはある」の回答割合の合計が最も高かった利用目的は何か。 | 情報の理解 | **✓ keep** |
| 018 | ja | n1210000 p21 | アイニコグループがAIツール活用の成果につながった要因として挙げた、業務スキルの属人化を防ぐ観点から根付いている取組には、どのようなものがありますか? | 業務フロー整備、タスクリスト・チェックシート整備、業務手順の動画化等 | **✓ keep** |
| 019 | ja | n1210000 p5,6 | 企業における生成AIの導入・活用に関して、セキュリティリスクや法的・倫理的問題などの不適切な利用を防ぐための取組状況を尋ねた調査で、日本において最も回答割合が高かった取組とその割合は何か。 | 「全社的な指針やガイドラインを整備している」で41.1% | **✓ keep** |
| 020 | en | n1210000 p19 | Since which year has Chugai Pharmaceutical provided an in-house AI platform that gives employees an environment where they can always use the latest AI tools from various companies? | Since 2024. | **✓ keep** |
| 021 | ja | n1210000 p20,21 | AI活用プロジェクトを1年間集中的に実施した企業で、全10事業部の合計で年間何時間分の業務時間削減につながったと最終報告会で報告されたか。 | 2,247時間 | **✓ keep** |
| 022 | ja | n1110000 p10,11 | AIの利用に関するリスク意識の調査で、日本において「非常にリスクだと感じる」と「どちらかと言えばリスクだと感じる」の回答割合の合計が最も高かったリスク項目は何ですか。 | 実在する人物の精巧なフェイク映像や音声、実在しない景色や人物などの画像を本物であると思ってしまうこと | **✓ keep** |
| 023 | ja | n1210000 p9,10 | 調達領域における生成AI等の活用事例の一つとして挙げられている製薬会社はどこですか。 | ロート製薬 | **✓ keep** |
| 024 | ja | n1210000 p22 | AI活用で先進的な取組を進める企業へのヒアリングで、経営戦略上の位置付けとして共通して見られたものとして、企業全体の経営戦略の重要な要素として何を位置付けていると述べられているか。 | DX | **✓ keep** |
| 025 | ja | n1110000 p5 | 総務省の調査(2026年)で、日本において何らかの生成AIサービスを「使っている(過去使ったことがある)」と回答した割合が最も高かった年齢階層はどれで、その割合は何%か。 | 15歳~19歳で91.7% | **✓ keep** |
| 026 | ja | n1210000 p10 | ダイキン工業が蓄積してきた設備図面や過去の保全記録などを、グラフ構造で表現するデータモデルとして取り込んでいるものは何と呼ばれていますか。 | ナレッジグラフ | **✓ keep** |
| 027 | ja | n1210000 p16 | 株式会社ラクスが経費精算をAIが自動で作成するβ版として提供を開始したエージェントの名称は何ですか。 | 楽楽AIエージェント for 楽楽精算 | **✓ keep** |
| 028 | en | n1210000 p19 | In the white paper's case study on promoting AI use, what two types of talent is the company working to develop, based on its recognition that people who understand both business and technology are needed? | AI engineers who understand each business, and AI-skilled personnel within business departments. | **✓ keep** |
| 029 | ja | n1210000 p20 | 奈良県や京都府南部を中心に注文住宅・リフォーム・介護・保育・DXコンサルティング等を手がけるアイニコグループ株式会社の経営者は、生成AIを壁打ちに活用し始めた際、AIの登場をどの技術の登場時以上の衝撃だと認識したか。 | クラウドコンピューティング | **✓ keep** |
| 030 | ja | n1210000 p23 | ダイキン工業が、空調機の専門知識に関する生成AIの精度向上を目指して着手しているとされる取組は何か。 | 独自のLLM(大規模言語モデル)の開発 | **✓ keep** |
| 031 | ja | n1210000 p15 | イオンが実店舗の従業員向けに開発し、一部の店舗で導入している、免税対応・商品の配送・落とし物の管理などのマニュアルを学習したAI搭載端末は何と呼ばれていますか? | AIアシスタント | **✓* keep** |
| 032 | ja | n1210000 p10 | 工場や物流の状態をデジタル基盤上でリアルタイムにとらえるCPSと、調達管理AIエージェントや在庫管理AIエージェントなど複数のAIエージェントを組み合わせる、ロート製薬の調達におけるAI活用構想は、サプライチェーン全体の迅速化・効率化によってどのような貢献をするとされていますか。 | 需要変動が激しい環境下でも欠品や過剰在庫を抑えた安定した供給体制の実現、物流効率の向上によるCO2排出量の削減、人材不足の解消に貢献する。 | **✓ keep** |
| 033 | ja | n1210000 p1,2 | 生成AIの活用方針について、「利用を禁止している」と回答した対象を除き、業務変革等に関する組織的な取組状況を尋ねた調査で、日本において全社横断的、各部署単位、または個人業務単位で組織的な活用に取り組んでいると回答した企業の割合は何%か。 | 65.6% | **✓ keep** |
| 034 | en | n1210000 p23,24 | According to the Japanese white paper's discussion of generative AI, what kind of generative AI—beyond general uses—is pointed out as potentially becoming a future "killer app" in relation to AI training data? | Generative AI that creates data specialized for AI training (such as image data). | **✓ keep** |
| 035 | ja | n1210000 p15 | イオンリテールが店舗業務でのAI活用の先に考えている、一人一人に応じた購買の提案に加えて行う「購買の前提となる提案」とは何か。 | 献立の提案 | **✓ keep** |
| 036 | ja | n1210000 p25 | AI活用先進企業へのヒアリングによると、AI導入・活用による効果創出の段階的な取組の第一歩として、どのようなAIをどのように活用することが考えられるとされていますか? | 比較的安価で導入しやすい汎用AIを、社員の個人作業で活用することを組織的に浸透させること。 | **✓ keep** |
| 037 | ja | n1110000 p1,2 | 2025年度個人向け調査で、何らかの生成AIサービスを「使っている(過去使ったことがある)」と回答した割合が最も高かった国はどこで、その割合は何%か(米国・ドイツ・中国の3か国のうち)? | 中国で93.6% | **✓ keep** |
| 038 | ja | n1210000 p24 | ダイキン情報技術大学の新入社員向け講座では、毎年何名程度を対象に、AIやデータ分析技術に関して何年間の教育カリキュラムが組まれているか。 | 毎年100名程度を対象に、2年間の教育カリキュラムが組まれている。 | **✓ keep** |
| 039 | ja | n1210000 p16 | 情報通信白書で紹介されている、経営業務におけるAI活用の事例（キリンホールディングス）では、経営会議の発言から抽出した論点や意見を経営陣に提示するAIの名称は何ですか。 | CoreMate | **✗ drop** — Same fact as draft-051 (CoreMate). Keeping the English one tests cross-lingual retrieval. |
| 040 | ja | n1210000 p8 | 2025年度の企業向け調査において、日本企業と比べて生成AIの「研究・商品開発」での活用や効果の実感が比較的高い結果となった国はどこか。 | 米国と中国 | **✓* keep** |
| 041 | ja | n1210000 p19,20 | 中外製薬が実施している、全社員が参加可能なボトムアップ型のアイデア創出プログラム「Digital Innovation Lab(DIL)」では、採択にあたり何を基準に判断するとしていたか。 | ROI(投資利益率)は問わず、先進性、拡張性、将来性等、ビジネスに与えるインパクトの可能性で判断する。 | **✓ keep** |
| 042 | ja | n1110000 p1 | 2025年度の個人向けアンケート調査で、業務や日常生活において生成AIサービスを一つでも「使っている(過去使ったことがある)」と回答した日本の回答者の割合は何%でしたか。 | 58.8% | **✓ keep** |
| 043 | ja | n1210000 p25 | AI導入・活用による効果創出のステップのうち、汎用AIを活用した個人作業の効率化において、社員が個人の判断でAIを業務に使用し、入力した機密情報の流出等のリスクを孕む行為は何と呼ばれているか。 | シャドーAI | **✓ keep** |
| 044 | ja | n1210000 p11 | NTTデータのシステム開発支援「Acsim」では、システム開発の上流工程を標準化・自動化することで、どのような効果が見込まれているか。 | 属人的な作業を削減し、誰もが高品質な成果を出せるようになること。 | **✗ drop** — Wrong company: Acsim is 伊藤忠テクノソリューションズ (p11), not NTTデータ. Fixed, it would duplicate draft-010. |
| 045 | ja | n1210000 p26 | AI活用を前提とした業務の変革において、AI活用に優先的に取り組むべき業務領域を検討する主体として挙げられているのは誰か。 | 経営層(経営層の判断で、企業の経営戦略や成長戦略に基づいて検討する) | **✓ keep** |
| 046 | ja | n1210000 p1 | 2025年度企業向け調査で、生成AIの活用方針について「積極的に活用する方針である」または「活用する領域を限定して利用する方針である」と回答した日本企業の割合の合計は何%でしたか? | 68.9% | **✓ keep** |
| 047 | ja | n1210000 p19 | 中外製薬のAI戦略「Chugai AI Strategy」の一つ目の柱である「AI Everyday」では、何名ほどの社員向けに生成AIを内製開発したとされていますか? | 約7,800名 | **✓ keep** |
| 048 | ja | n1210000 p13 | サイバーエージェントが「極予測シリーズ」の動画広告について、AIによる完全自動の広告生成を実現することを目指している年はいつか。 | 2026年中 | **✓ keep** |
| 049 | ja | n1210000 p20 | 中外製薬は、ビジネスプロセスの変革において、AIを活用する際には何について十分に検討した上でガバナンスに基づくべきだと考えているか。 | 人間とAIの役割分担 | **✓ keep** |
| 050 | ja | n1210000 p18,19 | 中外製薬が2025年に、事業部門ごとの個別ニーズに対応できる体制を構築するため、DX部門の中に新たに立ち上げたグループの名称は何ですか。 | ビジネスアーキテクトグループ | **✓ keep** |
| 051 | en | n1210000 p15,16 | What is the name of the AI executive developed by Kirin Holdings that was trained on ten years of board meeting and group management strategy meeting minutes, internal data, and the latest external information, with distinct roles such as finance and marketing? | CoreMate | **✓ keep** |
| 052 | en | n1210000 p20 | In the case study of a company that launched an AI utilization project under a management stance emphasizing small starts ("try quickly, judge quickly"), which specialized support company did it partner with to hold a study session for all employees, and how long did the subsequent full-scale AI utilization project run? | It partnered with THA Co., Ltd. (株式会社THA) for the all-employee study session, and the full-scale AI utilization project was carried out intensively for one year. | **? check** — Two-part question; fine, but harder to judge. Keep, or cut to the partner company only. |
| 053 | ja | n1210000 p4,5 | 総務省「国内外における最新の情報通信技術の研究開発及びデジタル活用の動向に関する調査研究」(2026)において、日本企業が生成AIの活用で懸念するリスクとして最も回答割合が高かった項目は何ですか? | 社内情報の漏洩などのセキュリティリスクがある | **✓ keep** |
| 054 | ja | n1110000 p13,14 | 仕事においてAIが今後担いうる役割やもたらしうる影響に関する調査で、日本において「そう思う」と「どちらかと言えばそう思う」の回答割合の合計が最も高かった項目は何か。 | 「単純・非効率な仕事を生成AIに任せる」 | **✓ keep** |
| 055 | ja | n1110000 p8 | 目的別のAI利用状況について、日本国内で年齢階層別に見たとき、15歳~19歳及び20歳~29歳で「日常の些細な疑問や雑談に関する情報を気軽に得ようとするとき」や「自身の心身や生活、将来に係る専門的な相談をするとき」に「AIのみ」または「主にAI(他の方法は補助的)」を利用すると回答した割合は、どの程度に及ぶ傾向でしたか。 | 2割から3割程度 | **✓ keep** |
| 056 | ja | n1110000 p13 | 生成AIサービスを使ったことがある人を対象に、AIを適切に利用するために気を付けていることを尋ねた調査で、日本において最も回答割合が高かった項目は何か。 | 生成内容が正しいか、他の方法で確認している | **✓ keep** |
| 057 | en | n1110000 p2 | In the survey on generative AI usage experience by country, what percentage of respondents in China answered that they have used (have previously used) some kind of text generation AI service? | 88.3% | **✓ keep** |
| 058 | ja | n1210000 p19 | 中外製薬が全社的にAI活用を進めるなかで、アプリ「Chugai AI Assistant」の平均ユニークユーザ数は約何人とされていますか? | 約5,400人 | **✓ keep** |
| 059 | ja | n1210000 p22 | AIの活用が作業の自動化にとどまった場合、効率は向上するが、何は上がらないと指摘されているか。 | AI自体の資産価値 | **✓ keep** |

Kept if you accept: **56** (9 English, 47 Japanese).
