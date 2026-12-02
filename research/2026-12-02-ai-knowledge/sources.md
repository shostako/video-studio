# 出典の控え（AI は知の世界をどこまで変えるのか）

この動画は review.py が入る前（2026-12-01〜02）に作った。控えは、当時 Codex がウェブで集めた事実台帳と、台本 v1 の照合の結果、あとから書き直した梯子の章の出典を、そのまま並べた物（1 行に 1 つの形にはなっていない）。

## 梯子の章（台本 107〜110 行、資料 17 ページ。2026-12-02 に出典から書き直した）

- 博士課程の訓練の中心だった作業（文献を読む、予想を試す、途中の結果を証明する）が AI で数時間のうちにできるようになりつつある／行き詰まりと失敗の中で粘り強さ・深い理解・判断が育つ／学生の 89% が、AI を使うと数学者として育つ力が弱まりうると答えた | 数学者の調査と提言 | Martingale Foundation「Mathematics in the Age of AI」Briefing Note（2026-10） | https://martingale.foundation/wp-content/uploads/2026/10/Martingale-Foundation-Mathematics-in-the-Age-of-AI-Briefing-Note.pdf と https://martingale.foundation/nine-in-ten-mathematicians-surveyed-expect-ai-to-threaten-their-work-as-phd-students-fear-for-their-development-and-careers/ | 2026-12-02 に開いた
- 演習問題を自分で解くことが数学の学びの中心 | 数理科学分野の学習方法 | 日本学術会議「大学教育の分野別質保証のための教育課程編成上の参照基準 数理科学分野」 | https://www.scj.go.jp/ja/member/iinkai/daigakusuisin/pdf/s-suurikagaku5-2.pdf | 2026-12-02 に開いた

## 8 月の実験（台本 52〜53 行。「丸投げ」の資料のときに確かめた物）

- 約42%（41.6%）→ 約67%（67.25% 超）| 臨界線上にあり、かつ単純な零点の割合の、保証できる下限。予想そのものは解けていない | Anthropic の発表と論文 | https://www.anthropic.com/research/riemann-zeta と https://arxiv.org/abs/2609.02882 | 2026-11-30 に Codex が確かめた

## 事実台帳（Codex、2026-12-01）

以下は、2026年12月1日時点で確認できた資料を整理した「動画用の事実台帳」です。企業発表だけのもの、査読前、機械検証済みだが人間向け説明が未完成、といった段階差も明記します。

## A. チェス・将棋・囲碁

### 1. Deep Blue 対 Kasparov

- 1997年5月3～11日、ニューヨークで6局。
- IBMのDeep Blueがガルリ・カスパロフに **3.5対2.5（2勝1敗3分）** で勝利。
- 通常の持ち時間によるマッチで、コンピューターが現役世界王者を破った初の例。最終第6局は5月11日、Deep Blueの勝ち。
- 出典：[IBM公式史](https://www.ibm.com/history/deep-blue)、[AP・2026年の回顧](https://apnews.com/article/35a11b814e3077e5adc172de2e445455)

### 2. AlphaGo 対李世乭

- 2016年3月9～15日、ソウルで5局。AlphaGoが **4勝1敗**。
- 李世乭は3連敗後、3月13日の第4局に勝利。白78手目の中央への割り込みが「神の一手」と呼ばれ、直後のAlphaGoの79手目が大きなミスになった。DeepMindの棋譜解説も「78がAlphaGoを混乱させた」とする。[DeepMind公式棋譜解説PDF](https://deepmind-media.storage.googleapis.com/alphago/pdf-files/english/ls-vs-ag4/LS%20vs%20AG%20-%20G4%20-%20English.pdf)、[米国囲碁協会・2016-03-13](https://www.usgo.org/content.aspx?club_id=454497&item_id=122142&page_id=5)
- 李は2019年11月に引退。「AIには勝てない」と感じたことが主因で、「囲碁界で自分が一番になっても、倒せない存在がある」と説明した。[聯合ニュース・2019-11-27](https://en.yna.co.kr/view/AEN20191127004800315)
- 注意：第4局は「人類がAIに勝った最後の対局」と一般化されるが、正確にはこの5番勝負での唯一の人間勝利である。

### 3. 将棋電王戦

- 2017年4月1日と5月20日、第2期電王戦二番勝負で、Ponanzaが当時の佐藤天彦名人・叡王に **2連勝**。[ドワンゴ公式・第1局](https://dwango.co.jp/news/8803120255883393409/)、[結果回顧](https://book.mynavi.jp/shogi/detail/id%3D151093)
- その前後から、若手を中心にソフトを序盤研究、局面評価、感想戦に使うことが常態化。渡辺明は「2018年ごろ本格的にAI研究を始めてから、週末を休むという概念がなくなった」と述べている。[PLOS ONE・2024年、棋士のAI利用研究](https://pmc.ncbi.nlm.nih.gov/articles/PMC11065245/)
- したがって「2017年の敗戦を境に、全員が一斉に使い始めた」ではなく、2013年前後から広がり、2017～18年ごろトップ棋士にも定着した、とするのが安全。

### 4. 中継のAI評価値

- 発端は2012年、ドワンゴ川上量生会長の「格闘ゲームのHPゲージのようにできないか」という提案。
- 2013年3月の第2回電王戦で、ニコニコ生放送がAI評価値バーを表示。
- 人間同士の公式戦では、**2013年10月17日、第26期竜王戦第1局**が初。後にABEMAが点数ではなく勝率％を採用し、NHKなどにも広がった。[テレビ朝日・2024-10-19](https://news.tv-asahi.co.jp/news_society/articles/900010389.html)
- 観戦の変化について、ABEMA担当者は「長時間でも見られる」「途中から見ても瞬時に状況が分かる」と説明。[ABEMA TIMES・2021年](https://times.abema.tv/articles/-/8654657)
- 一方、評価値は「棋士が最善手を外した」という見方を強める危険もある。ニコ生担当者は当初、棋士をおとしめない局面だけ表示する運用をしていた。2017年12月の藤井聡太―深浦康市戦では、評価値が+2000台から一気に逆転し、コメント欄が「あああああ」で埋まったという具体例がある。[テレビ朝日](https://news.tv-asahi.co.jp/news_society/articles/900010389.html)

### 5. PNAS 2023の研究

- 正しい著者は **Minkyu Shin、Jin Kim、Bas van Opheusden、Thomas L. Griffiths**。「Shin, Kim, Kim」ではない。
- 2023年3月13日公開。1950～2021年のプロ棋士の **585万7,513手**を分析し、AIで **580億通り**の反実仮想局面を生成。
- 2016～17年以降、人間の着手品質と新規性が明確に上昇。新手とAI後の交互作用係数は **β=0.515、p<0.001**。
- 人間の着手の約 **40%** はAI最善手と一致したが、残り60%だけを見ても品質向上が残った。21～50手目でも改善が見られ、単純な丸暗記だけでは説明しにくい。
- ただし著者自身が、観察研究なので「AIが新規性を増やし、それが品質を改善した」という完全な因果連鎖は未確立としている。[PNAS論文](https://doi.org/10.1073/pnas.2214840120)

### 6. 人気は続いているか

- 続いている。ただし、AIだけが人気増の原因ではなく、コロナ禍、配信、Netflix『クイーンズ・ギャンビット』などが大きい。
- Chess.comの日次利用者は2020年3月に **28万人から100万人超**へ、同作公開後のピークには1日最大 **600万人**。[Google Cloud／Chess.com](https://cloud.google.com/blog/products/ai-machine-learning/chess-com-relies-on-google-cloud-as-users-and-traffic-surges)
- Chess.comは2020年3月の会員 **3,400万人**から、2026年には **2億5,000万アカウント**規模と報道。[US Chess](https://new.uschess.org/news/inside-story-peter-doggers-and-chess-revolution)、[Le Monde・2026年](https://www.lemonde.fr/m-perso/article/2026/06/20/la-revanche-des-echecs-se-mettre-a-reflechir-pendant-quarante-minutes-devant-un-echiquier-a-ne-penser-rien-qu-a-ca-ca-fait-du-bien_6705259_4497916.html)
- 2021年世界選手権は平均 **23万9,781人**、ピーク **61万3,439人**の配信視聴。2022年候補者大会も平均9万7,700、ピーク20万4,135。[Chess.com集計](https://www.chess.com/news/view/is-classical-chess-being-phased-out?page=2)
- 囲碁・将棋について世界横断で比較できる最新競技人口統計は **未確認**。人気継続は棋戦中継や藤井聡太人気からは確認できるが、チェス同様の一貫した世界統計はない。

### 7. 藤井聡太とAI

- 藤井は2020年の朝日新聞インタビューで、「ソフトの評価や読み筋の理由を説明できることが大切」「理解しなければ応用できない」「ソフトで勉強するだけでは強くならないので、自分でもう一度考える」と発言。[朝日新聞公式動画・2020-08-03](https://www.youtube.com/watch?v=nv4Jo6oseOE)
- 2022年にも、AIが棋士の研究だけでなく、中継で評価値を見せることで観戦を変えたと述べた。[経団連対談](https://www.keidanren.or.jp/journal/monthly/2022/04_taidan.html)
- 「AIの答えを暗記する天才」ではなく、評価の根拠を自分の言葉・感覚に戻す、という説明が本人発言に最も近い。

## B. 数学

### 1. IMO 2024・2025

- 2024年7月、AlphaProofとAlphaGeometry 2が6問中4問を解き、**28/42点**。金メダル基準29点に1点届かず銀相当。ただし自然言語からLean等への人手による翻訳を要した。[Google DeepMind](https://deepmind.google/blog/ai-solves-imo-problems-at-silver-medal-level/)
- 2025年7月、Gemini Deep Thinkは自然言語のまま制限時間内に5問完答、**35/42点、金相当**。IMOコーディネーターが採点を確認。[Google DeepMind](https://deepmind.google/blog/advanced-version-of-gemini-with-deep-think-officially-achieves-gold-medal-standard-at-the-international-mathematical-olympiad/)
- OpenAIも未公開の実験モデルについて5問、35点、金相当と発表した。ただしGoogleほど詳細な公式技術報告・IMO側声明が当初公開されなかったため、動画では「両社が金相当を報告、GoogleはIMO関係者による採点確認を公表」と区別するのが安全。

### 2. 「GPT-5がErdős問題を解いた」騒ぎ

- 2025年10月、OpenAI関係者が「GPT-5で10問を解いた」趣旨を投稿したが、主な成果は、データベース上で未解決扱いだった問題について **既存文献の完全解や部分結果を発見したこと**。
- 例えば問題#339は、約20年前の解を見つけたもの。研究報告自身も「10問について既存文献中の重要な部分結果を報告」と整理している。[OpenAI/Sawhney–Sellke報告](https://cdn.openai.com/pdf/4a25f921-e4e0-479a-9b38-5367b47e8fd0/early-science-acceleration-experiments-with-gpt-5.pdf)、[OpenAI公式解説](https://openai.com/index/accelerating-science-gpt-5/)
- 本当に新規と認定された例：
  - **Erdős #728**：2026年1月、GPT-5.2 Proが非形式的証明、HarmonicのAristotleがLean形式証明を作成。「AIが自律的に完全解決した最初のErdős問題」と論文が位置づける。[arXiv:2601.07421](https://arxiv.org/abs/2601.07421)
  - **平面単位距離問題（#90）**：2026年5月20日、OpenAIモデルが従来の格子型構成を上回る新構成を発見し、約80年間の予想を反証。人間の数学者が検証・改良。[OpenAI発表](https://www.youtube.com/watch?v=Br4l9YjCyRU)、[Scientific American・2026-05-21](https://www.scientificamerican.com/article/ai-just-solved-an-80-year-old-erdos-problem-and-mathematicians-are-amazed/)
  - #1196などにもAI支援の新解があるが、人間の問題選択・検証・論文化が大きい。[Quanta・2026-08-03](https://www.quantamagazine.org/why-the-legendary-erdos-problems-are-falling-to-ai-20260803/)

### 3. Terence Tao

- 2023年の予測：「適切に使えば、2026年レベルのAIは数学研究で信頼できる共著者になる」。
- 2024年時点ではo1を「平凡だが全く無能ではない大学院生」ではなく、より正確には「その程度の研究助手」と説明。[The Atlantic・2024-10-04](https://www.theatlantic.com/technology/archive/2024/10/terence-tao-ai-interview/680153/)
- 2026年には予測を「適切に使えば、という条件付き」と維持しつつ、証明不足から証明過剰へ移る「Math 2.0」を提唱。人間の理解、説明、検証、価値ある問題選択がボトルネックになるとの立場。[Taoインタビュー](https://www.dwarkesh.com/p/terence-tao)、[Nature・2026-10-22](https://www.nature.com/articles/d41586-026-03389-1)、[ICM論考](https://arxiv.org/abs/2608.16753)
- 「AIが数学者を不要にする」と言ったのではない。

### 4. LeanとMathlib

- Leanは定理を機械が一手ずつ型検査する証明支援系、Mathlibはその共同数学ライブラリ。
- 2025年のAMS資料は、Leanを数学界で急速に主流化している証明支援系と説明。[AMS 2025資料](https://www.ams.org/images/cebb-2025-MASTER-eBOOK.pdf)
- 2026年11月時点でMathlibは **750人超の貢献者**。2025年1月比でコード量は **44%増**。[Lean開発者資料](https://leodemoura.github.io/static/svil-palo-alto-2026/)、[FLoC 2026講演](https://leodemoura.github.io/static/floc26/)
- 重要なのは「Leanが正しい証明を発見する」ことと「与えられた形式証明を検査する」ことは別、という点。

### 5. 2026年の大型企画

- **First Proof**：2026年2月5日に、現役研究から生じた未公開10問をAIに提示。2月13日に第1回解答を公開し、複数モデルを透明・独立に評価する仕組み。[公式サイト](https://1stproof.org/)、[問題論文](https://arxiv.org/abs/2602.05192)
- **DARPA expMath**：2026年3月キックオフ。純粋数学で「有用な抽象概念を提案し証明するSI（Silicon Intelligence）共著者」を開発し、数学進歩を指数的に加速する目標。[DARPA公式](https://www.darpa.mil/research/programs/expmath-exponential-mathematics)
- 2026年5月の形式証明探索研究は、353件中 **9件のErdős問題**、492件中 **44件のOEIS予想**を自律解決したと報告。ただし査読・問題設定・新規性確認は別工程。[arXiv:2605.22763](https://arxiv.org/abs/2605.22763)

### 6. 2026年11月のAlpöge–Claudeリーマン予想

これは「未確認」ではありません。ただし、何が確認済みかを分解する必要があります。

- **2026年11月20日**、Anthropic所属の数学者Levent Alpögeが、Claudeと共同でリーマン予想およびDirichlet L関数の一般化リーマン予想を証明したと発表。
- 公開物はLean **17万5,187ファイル、約1,700万行**。11月25日には同じ定理を示す **約7万6,000行**の圧縮版が公開された。
- **11月21日**、Lean FROとMathlib Initiativeは、Mathlibで事前定義されていたリーマン予想そのものを証明しており、Leanカーネルが受理したとして「statementとproofの双方が正しいと認証する」「完全な確信がある」と声明。
- Waterloo、MITなどでも再コンパイル、依存公理検査、Lean以外を含む独立カーネル検査が通過。短縮版は6種の検査器を通過。[Waterloo検証台帳](https://www.math.uwaterloo.ca/~mrubinst/alpoge_claude_grh/)、[AP・2026-11-21](https://apnews.com/article/4fe8b69a891f160f9e7f0c85af8c55c8)、[Nature](https://www.nature.com/articles/d41586-026-03812-7)
- ただし人間向け証明はまだ作成途中。Waterlooの解説は45ページ／265ページ規模だが、主要補題の一部は依然として形式証明を参照している。
- Peter Sarnakの立場は、今後は「証明を生み出すこと」以上に「何が証明されたかを検証し、理解すること」が中心になる、という趣旨。彼は同時に、AI時代には未発表アイデアを出すと先を越される懸念も表明。[Nature・2026年11月](https://www.nature.com/articles/d41586-026-03719-3)
- Andrew Granvilleは当初の4ページ説明を「garbled（混乱していて読めない）」と批判。Maksym Radziwiłłは、数学の目的は正否だけでなく「なぜか」を理解することだと強調。これはLean検査が誤りだという批判ではなく、**人間向け理解が欠けている**という批判。
- Clay数学研究所の賞金は **未授与**。公式規則では、世界的な査読付き数学媒体への掲載、少なくとも **2年間**の経過、数学界での一般的承認が必要。2026年12月1日時点では問題は「Active／Unsolved」扱い。[Clay公式規則](https://www.claymath.org/wp-content/uploads/2022/03/millennium_prize_rules_0.pdf)
- したがって動画では「Lean上では独立再検証済みの証明が出た。ただし人間向け査読・理解とClay賞認定は未完」とするのが正確。

### 7. 数学者の不安

- 2026年9～10月、大学院生・ポスドク **268人**の自主回答調査で、AIが教授職への道を容易にすると答えたのは約 **7%**。[Nature・2026年11月](https://www.nature.com/articles/d41586-026-03795-5)、[調査原論文](https://arxiv.org/abs/2610.40584)
- 英国の260人超の調査では、学生50人の **62%** が研究職を以前より達成困難と感じ、**44%** が研究職への関心を失い、教員の **59%** が今後5年で研究職が減ると予想。[Martingale Foundation・2026年10月](https://martingale.foundation/nine-in-ten-mathematicians-surveyed-expect-ai-to-threaten-their-work-as-phd-students-fear-for-their-development-and-careers/)
- Peter Sarnak：「新しいアイデアを共有すると他人がAIで先に論文にするため、誰も共有したがらなくなる」。大学院生Jakub Dobrowolskiは「進行中の研究の講演要旨すら出すのを恐れる人がいる」と証言。[Nature](https://www.nature.com/articles/d41586-026-03719-3)
- 2026年9月には **フィールズ賞受賞者25人**を含む公開書簡が、AI企業のベンチマーク競争と数学界の教育・理解の目的は「深刻にずれている」と警告。[Le Monde・2026-09-11](https://www.lemonde.fr/en/opinion/article/2026/09/11/25-fields-medalists-warn-the-goals-of-the-ai-companies-and-the-goals-of-the-mathematical-community-are-severely-misaligned_6757433_23.html)

## C. 物理

### 1. 2024年ノーベル物理学賞

- **2024年10月8日**、John J. HopfieldとGeoffrey E. Hinton。
- 授賞理由は「人工ニューラルネットワークによる機械学習を可能にした基礎的発見と発明」。Hopfieldネットワークと、Hintonのボルツマンマシンが中心。[ノーベル賞公式](https://www.nobelprize.org/uploads/2024/11/press-physicsprize2024-2.pdf)
- 「AIそのものがノーベル物理学賞を取った」ではなく、統計物理・ニューラルネットの基礎研究への授賞。

### 2. 核融合プラズマ制御

- **2022年2月16日、Nature**。DeepMindとEPFLが、強化学習でTCVトカマクの19個の磁場コイルを制御し、複数のプラズマ形状を実機で維持。
- 「核融合発電を実現した」のではなく、プラズマ形状制御器を自動学習し実機で実証した研究。[DeepMind公式](https://deepmind.google/blog/accelerating-fusion-science-through-learned-plasma-control/)

### 3. 天気予報

- **2023年11月14日、Science**。GraphCastは10日先までを約1分で予測。
- ECMWFの決定論的HRESと比べ、評価した **2,760の変数・予報時間の89.3%**で高精度。別の集計単位では1,380ターゲットの90%以上と表現される。[論文・DeepMind](https://deepmind.google/research/publications/22598/)、[公式解説](https://deepmind.google/blog/graphcast-ai-model-for-faster-and-more-accurate-global-weather-forecasting/)
- 観測同化や予報官を不要にしたわけではなく、初期値は従来の観測・解析システムに依存する。

### 4. 2025～26年の例

- 2025年のPNAS研究では、AIが複雑プラズマ中の粒子運動から、従来仮定と異なる有効法則を抽出。ただし「新しい基本法則の確立」ではなく、特定多体系に対する候補則。[PNAS DOI:10.1073/pnas.2505725122](https://doi.org/10.1073/pnas.2505725122)
- 2026年1月、BrookhavenのWeiguo YinらはLLM支援でフラストレート磁性体の長年の一般化問題を解き、Physical Review Bに掲載。[Brookhaven公式・2026-01-05](https://www.bnl.gov/newsroom/news.php?a=122742)
- 2026年3月の「ALBERT」は過去データから標準模型とトップクォークの必要性を再発見し、質量を **178.9±5.0 GeV**と推定。ただし既知物理の再発見であり、未知粒子の実発見ではない。[arXiv:2603.28935](https://arxiv.org/abs/2603.28935)
- 「AIが新物理を発見した」と断言できる、独立実験で確認済みの2025～26年例は **未確認**。

## D. 化学・生物

### 1. AlphaFold

- **2020年11月、CASP14**。AlphaFold 2は中央値 **GDT_TS 92.4**、92ドメイン中87でGDT>70、58で実験精度相当のGDT>90。[CASP14解析論文](https://pmc.ncbi.nlm.nih.gov/articles/PMC9299164/)
- AlphaFold DBは2022年7月に約 **2億構造、約100万種**へ拡張。ノーベル財団も「既知タンパク質約2億」を記載。
- **2024年10月9日ノーベル化学賞**：David Bakerが計算タンパク質設計で半分、Demis HassabisとJohn Jumperがタンパク質構造予測で残り半分。賞金総額1,100万スウェーデンクローナ。[ノーベル賞公式](https://www.nobelprize.org/uploads/2024/10/press-chemistryprize2024-3.pdf)
- **AlphaFold 3、2024年5月8日**：タンパク質だけでなくDNA、RNA、低分子、イオンなどの複合体構造・相互作用を統一モデルで予測。[Nature論文](https://doi.org/10.1038/s41586-024-07487-w)
- 予測構造は実験構造そのものではなく、動態、複数状態、細胞環境、低信頼領域には限界がある。

### 2. GNoMEとA-Lab

- **2023年11月、Nature**。GNoMEは **220万**の低エネルギー候補結晶を提示し、そのうち約 **38万1,000**を安定候補とした。
- CheethamとSeshadriは2024年、「新規性・信頼性・有用性を同時に満たす証拠は乏しい」と批判。既知構造の置換・近似重複、現実性の低い化合物が含まれる。[EU JRCレビュー](https://publications.jrc.ec.europa.eu/repository/bitstream/JRC143482/JRC143482_01.pdf)、[C&EN・2026年10月](https://cen.acs.org/research-integrity/Google-DeepMind-structures-near-duplicates-questionable/104/web/2026/10)
- A-Labは当初「17日で58標的中41～43の新材料」と報告したが、解析・同定への批判後、2026年訂正では **57標的中36成功**へ修正。
- 「220万の新材料を作った」ではない。大半は計算上の候補で、実際の合成・物性検証は別。

### 3. AI設計薬

- Rentosertib（ISM001-055）は生成AIで標的TNIKを選び、分子設計した特発性肺線維症薬。
- **2022年2月**に第I相開始。**2025年8月、Nature Medicine**に第IIa相の無作為化二重盲検試験を掲載。
- 患者数は4群合計 **71人**。有害事象率はプラセボ70.6%、投与群72.2～83.3%。安全性・忍容性と一部有効性シグナルを示したが、著者は大規模・長期試験が必要と結論。[Nature Medicine論文](https://doi.org/10.1038/s41591-025-03743-2)
- 2026年時点でも承認薬ではない。「AIが薬を作り、効いた」と確定する段階ではない。

### 4. AI科学者

- Sakana AI Scientist-v1：**2024年8月**発表。アイデア、コード、実験、論文作成、レビューを自動化。
- v2は2025年、3本をICLRワークショップに匿名投稿し **1本が採択**。ただし本会議論文ではなくワークショップで、Sakana自身も3本ともICLR本会議水準には未達と評価。[Sakana・2025-03-12](https://sakana.ai/ai-scientist-first-publication/)、[技術報告](https://arxiv.org/abs/2504.08066)
- Google AI co-scientist：**2025年2月19日**発表。未公表だった細菌遺伝子伝達機構を独立に再導出。2026年にNature掲載。[Google公式](https://research.google/blog/accelerating-scientific-breakthroughs-with-an-ai-co-scientist/)、[Nature 2026](https://www.nature.com/articles/s41586-026-10644-y)
- FutureHouse Robin：文献探索、仮説、実験計画、データ分析を複数エージェントで回し、2026年にNature掲載。研究開始から投稿まで **2.5か月**だが、人間チームと実験設備は必要。[FutureHouse・2026-05-19](https://www.futurehouse.org/research/demonstrating-end-to-end-scientific-discovery-with-robin-a-multi-agent-system)、[Nature](https://www.nature.com/articles/s41586-026-10652-y)
- 「AIだけで無人の科学が完成」ではなく、現状は人間が課題設定、装置操作、結果解釈、責任を担う半自動系。

## E. その他の分野

### 1. 社会科学

- **2026年7月8日、Nature**。LLMが訓練データに含まれない社会科学実験の結果を予測できるかを大規模検証し、実験の事前選別・パイロット設計に利用可能と報告。[Nature論文](https://www.nature.com/articles/s41586-026-10742-x)
- ただし人口集団の代替・実験不要を意味しない。モデルの文化的偏りや、現実の政策介入による分布変化が限界。

### 2. 人文学・歴史学

- 2026年11月24日、歴史家Mark Humphriesが、GPT-6.2による資料横断探索から、1808年カナダ旅行の匿名スケッチ帳の作者をLouis-Guy-Charles-Guillaume de Rohan-Chabotと同定したと発表。日誌の旅程・筆跡・描画地点で照合。
- 現時点では研究者発表と報道による確認で、査読論文は **未確認**。[報道・2026-11-26](https://www.techradar.com/ai-platforms-assistants/chatgpt/chatgpt-6-2-makes-significant-historical-discovery-in-only-22-minutes-openai-model-names-anonymous-creator-of-1808-sketchbook-in-remarkable-find)

### 3. 医学

- Rentosertib第IIa相が最も具体的な「AI発見→人間での無作為化試験」の節目。
- 一方で、有効性の確証、承認、従来創薬より成功率が高いという比較証拠はまだない。[Nature Medicine解説・2025年](https://www.nature.com/articles/s41591-025-03832-2)

### 4. 科学者の受け止め

- **Nature 2023、1,600人超**：期待と懸念が併存し、約70%が盗用、誤り、偽情報の拡大を懸念。[Nature・2023-09-27](https://www.nature.com/articles/d41586-023-02980-0)
- **Nature 2025、5,229人**：
  - 論文編集へのAI利用は90%以上が条件付きで容認。
  - 初稿作成は65%が何らかの形で容認、35%が全面反対。
  - AIによる一次査読は **52%が全面反対、14%が機密性を理由に反対**。
  - 実際にAIで論文を編集した人は28%、初稿作成は8%。利用者は非開示の方が多かった。[Nature・2025-05-15](https://www.nature.com/articles/d41586-025-01463-8.pdf)
- Natureの2025年博士課程調査では、**81%がAIを全面的には信用せず、65%が思考・研究・文章力を弱めると懸念**。[Nature公式ウェビナー・2026年](https://www.youtube.com/watch?v=fkzUG4iD5h0)

## 動画で言い過ぎになりやすい点

- 「Deep Blueでチェスが終わった」  
  → 競技・配信ともその後拡大した。

- 「AlphaGoの第78手が神の一手」  
  → 第78手は李世乭の手。AlphaGoの象徴的な手は第2局37手目と混同されやすい。

- 「PNAS研究がAIの因果効果を証明した」  
  → 大規模観察研究で強い関連を示したが、著者自身が完全な因果推論ではないとする。

- 「評価値は勝つ確率を客観的に示す」  
  → 使用エンジン、探索量、局面、勝率変換式で変わる。真の確率ではない。

- 「IMOでAIが公式金メダルを取った」  
  → AIは公式出場者ではなく「金メダル相当」。

- 「2025年にGPT-5がErdős問題を10問解いた」  
  → 主に既存解・部分結果を文献から発見したもの。

- 「Leanが通ったので誰も読む必要がない」  
  → 形式的正しさと、人間が理由を理解し、重要性・新規性・定義の妥当性を評価することは別。

- 「リーマン予想は完全に決着し、賞金も出た」  
  → 形式証明は複数の独立検査を通ったが、人間向け査読とClayの2年ルールは未了。賞金未授与。

- 「AIが核融合を実現した」  
  → トカマクのプラズマ形状制御を実証した段階。

- 「GraphCastは気象機関や観測を不要にした」  
  → 初期解析や観測網、確率予報、予報官の判断に依存する。

- 「AlphaFoldがタンパク質問題を全部解いた」  
  → 静的構造予測の大突破だが、動態、相互作用、細胞内環境、実験確認は残る。

- 「GNoMEが220万個の新材料を発見・合成した」  
  → 220万は計算候補。新規性・安定性・合成可能性には大きな論争がある。

- 「AI設計薬が承認された」  
  → Rentosertibは第IIa相まで。承認・確証試験は未了。

- 「AI Scientistの論文が一流学会本会議を通った」  
  → 採択されたのはICLRのワークショップ論文1本。

- 「AIが単独で科学をしている」  
  → 現状の成功例は、人間による問題設定、実験、検証、責任、文献確認と組み合わさったもの。

## 台本 v1 の照合（Codex、2026-12-01）

以下は、2026年12月1日時点で、一次資料・公式発表・大手報道と照合した結果です。問題や補足が必要な行だけを挙げます。

## 修正・補足が必要な行

### 3行目

**問題**  
2013年の第26期竜王戦が、ニコニコ生放送で人間同士のタイトル戦に評価値を常時表示した初期の重要例であることは確認できます。ただし「人間どうしの公式戦で初めて」は範囲が広すぎます。公式戦一般で世界初だったとの一次資料までは確認できず、テレビ朝日の取材も実質的には「タイトル戦中継での導入」を扱っています。

**文案**  
「人間どうしのタイトル戦中継で本格的に表示された初期の例が、2013年の第26期竜王戦だった。」

**出典**  
[テレビ朝日「AI評価値秘話」](https://news.tv-asahi.co.jp/news_society/articles/900010389.html)

---

### 12行目

**問題**  
数値は概ね正しいものの、「会員」は実利用者数と誤解されます。これはChess.comの累計登録アカウント数で、重複・休眠・閉鎖アカウントを含み得ます。また2026年3月末にはすでに2億5,200万超、同年第3四半期には2億7,700万超でした。「2026年には2億5千万規模」は年初時点なら正しい表現です。

**文案**  
「Chess.comの累計登録アカウントは、2020年3月の約3400万から、2026年初めには2億5000万を超えた。ただし、これは日常的に利用する人数ではない。」

**出典**  
[Chess.comの2億5000万到達発表](https://www.chess.com/news/view/chesscom-reaches-250-million-members)  
[2026年第1四半期報告](https://www.chess.com/board-reports/2026-q1)  
[2020年の3400万についてのChess Life記事](https://new.uschess.org/sites/default/files/media/documents/cl_11-2024_doggersinterview_r12_h.pdf#page=7)

---

### 13行目

**問題**  
結論は妥当ですが、「585万手」は研究の表現では「580万超」です。また、質の向上はAIによる評価指標で測った平均的傾向で、すべての棋士・すべての局面が上達したという意味ではありません。

**文案**  
「1950年から2021年までのプロ囲碁の580万手以上を調べた研究では、AlphaGo登場後、AIで測った平均的な着手の質と新規性が上がっていた。」

**出典**  
[PNAS論文](https://doi.org/10.1073/pnas.2214840120)

---

### 14行目

**問題**  
藤井聡太本人の確認できる発言は「評価値という数字を見るだけではあまり意味がない」「評価値や読み筋から自分なりに考える」です。「理由を理解しなければ応用できない」は趣旨として近いものの、本人の発言より一段強い言い換えです。

**文案**  
「藤井聡太は、ソフトの評価値という数字を見るだけではあまり意味がなく、評価値や読み筋から自分なりに考えている、と話している。」

**出典**  
[永瀬拓矢・藤井聡太インタビュー](https://news.livedoor.com/article/detail/18918635/)  
[藤井聡太インタビュー](https://book.mynavi.jp/shogi/detail/id%3D92184)

---

### 18行目

**問題**  
「正式な出場ではない」をGoogleとOpenAIの両方に一括して付けると不正確です。高校生選手として出場したわけではありませんが、Google DeepMindの解答はIMO側によって公式に採点・認定されました。OpenAIは独自評価でした。

**文案**  
「2025年には、Google DeepMindとOpenAIが金メダル相当を報告した。高校生選手としての出場ではなく、GoogleはIMOによる公式採点、OpenAIは独自評価だった。」

**出典**  
[Google DeepMind公式発表](https://deepmind.google/blog/advanced-version-of-gemini-with-deep-think-officially-achieves-gold-medal-standard-at-the-international-mathematical-olympiad/)  
[Reuters報道](https://www.streetinsider.com/Reuters/Google%2Bclinches%C2%A0milestone%2Bgold%2Bat%2Bglobal%2Bmath%2Bcompetition%2C%2Bwhile%2BOpenAI%2Balso%2Bclaims%2Bwin/25076763.html)

---

### 19行目

**問題**  
「GPT-5が10問解いた」という断定自体が、当時の誤解をそのまま再現しています。発端の投稿は「openとされていた10問について解答を見つけた」という趣旨で、実態は主として文献探索でした。一方、同時期の別件ではGPT-5が人間との共同作業で新しい解決に寄与した例もあり、「すべて単なる検索だった」と一般化しない方が安全です。

**文案**  
「2025年10月には、GPT-5が未解決と登録されていたエルデシュ問題10問の解答を見つけた、という投稿が騒ぎになった。だが、この10問については、主に既存論文にあった解答を文献検索で発見したものだった。」

**出典**  
[OpenAIの科学研究実験](https://openai.com/index/accelerating-science-gpt-5/)  
[Valency Hubの詳細報告](https://hub.valency.io/works/W_qrshuaqb)  
[Scientific Americanの経緯整理](https://www.scientificamerican.com/article/ai-just-solved-an-80-year-old-erdos-problem-and-mathematicians-are-amazed/)

---

### 20行目

**問題**  
「平面の点の距離についての予想」では曖昧です。また、単位距離「問題」全体を解いたのではなく、エルデシュが予想した漸近上界を反例で覆しました。

**文案**  
「5月、OpenAIの内部モデルが、平面上の点対のうち距離が1になる組の最大数について、エルデシュが1946年に立てた予想を反例で覆した。」

**出典**  
[OpenAI公式発表](https://openai.com/index/model-disproves-discrete-geometry-conjecture/)  
[人間が検証・整理した論文](https://arxiv.org/abs/2605.20695)

---

### 21行目

**問題**  
趣旨は正しいものの、「一流誌」より具体的に、ガワーズは『Annals of Mathematics』への掲載をためらわず推薦しただろうと述べています。

**文案**  
「数学者ティモシー・ガワーズは、人間が書いて『Annals of Mathematics』に投稿した論文なら、ためらわず掲載を推薦しただろう、と評した。」

**出典**  
[OpenAI付属論文](https://cdn.openai.com/pdf/00191fd2-3b93-47a3-aff3-6e8bcf787959/unit-distance-proof.pdf)  
[Scientific American](https://www.scientificamerican.com/article/ai-just-solved-an-80-year-old-erdos-problem-and-mathematicians-are-amazed/)

---

### 23行目

**問題**  
「解が壊れる例を作った」は少し断定的です。発表時点では、OpenAIがそう主張し、Leanによる形式検証も示したものの、数学界・Clay研究所による賞の認定は済んでいません。

**文案**  
「9月8日、OpenAIは、およそ1万のAIエージェントを88時間走らせ、外力のある3次元ナビエ・ストークス方程式で有限時間特異点を構成した、と発表した。」

**出典**  
[Scienceによる検証報道](https://bpb-us-w2.wpmucdn.com/wp.wpi.edu/dist/a/409/files/2026/09/Science_2026_How-an-AI-math-breakthrough-ignited-a-controversy.pdf)  
[報道された実行規模](https://www.coindesk.com/tech/2026/09/09/openai-says-10-000-ai-agents-solved-a-usd1-million-math-problem-now-mathematicians-are-fighting)

---

### 24行目

**問題**  
「流れの速さが無限大になる」は一般向けの近似説明ですが、厳密には有限時間で滑らかな解を継続できなくなる、すなわち特異点・ブローアップが生じるという主張です。

**文案**  
「滑らかな外力を加えた3次元の流れで、有限時間後に滑らかな解を続けられなくなる特異点が生じる、という主張だ。」

**出典**  
[Clay研究所の公式問題文](https://www.claymath.org/wp-content/uploads/2022/06/navierstokes.pdf)

---

### 25行目

**問題**  
重要な公平性の問題があります。外力は単なる抜け道ではなく、Clayの公式問題文の反例側、Statement C・Dで明示的に認められています。したがって「外力が不自然だからミレニアム問題ではない」と受け取れる構成は不公平です。物理的自然さや数学的意義への批判と、問題文への適合性は分ける必要があります。

**文案**  
「外力の作り方は人工的だという批判が出た。ただし、Clay研究所の公式問題文は、反例を示す場合には条件を満たす滑らかな外力を認めている。OpenAIは賞金を請求しないと述べた。」

**出典**  
[Clay公式問題文――Statement C・D](https://www.claymath.org/wp-content/uploads/2022/06/navierstokes.pdf)  
[Science報道](https://bpb-us-w2.wpmucdn.com/wp.wpi.edu/dist/a/409/files/2026/09/Science_2026_How-an-AI-math-breakthrough-ignited-a-controversy.pdf)

---

### 26行目

**問題**  
25人という数字は確認できます。ただし、声明はOpenAIの個別論文だけを否定したのではなく、難問解決をAIベンチマークにする競争や、理解・教育・共同体への影響を批判したものです。

**文案**  
「3日後、フィールズ賞受賞者25人が声明を出し、難問解決をAIの競争指標にする企業の目標と、理解や人材育成を重んじる数学界の目標は、深刻にずれていると訴えた。」

**出典**  
[声明を掲載したLe Monde](https://www.lemonde.fr/en/opinion/article/2026/09/11/25-fields-medalists-warn-the-goals-of-the-ai-companies-and-the-goals-of-the-mathematical-community-are-severely-misaligned_6757433_23.html)  
[Scientific American](https://www.scientificamerican.com/article/25-winners-of-maths-nobel-prize-decry-the-ai-invasion-of-their-discipline/)

---

### 27行目

**問題**  
「証明だ」と言い切るより、公開から11日しかたっていない現状では「証明を主張するプレプリント」です。形式証明用データの公開・再現状況にも未確認部分があります。

**文案**  
「1つは、外力なしでも有限時間特異点が生じると主張する、アルポゲとバックマスターのプレプリントだった。AIを大きく利用して書かれたが、数学界による検証はまだ終わっていない。」

**出典**  
[プレプリントの概要](https://math.observer/breakthroughs/buckmaster-alpoge-unforced-navier-stokes-claim/)  
[Scienceによる経緯](https://bpb-us-w2.wpmucdn.com/wp.wpi.edu/dist/a/409/files/2026/09/Science_2026_How-an-AI-math-breakthrough-ignited-a-controversy.pdf)

---

### 28行目

**問題**  
引用の趣旨は確認できますが、「発表を急ぐ圧力が数学者の側にも」は解釈です。また直接引用として扱うなら「前回のことがあったので」より、公開された表現に近づけるべきです。

**文案**  
「バックマスターは、9月の先行発表を受けて『待つ危険を冒せなかった』という趣旨を書いた。AIによる先取りを恐れて、未整理の成果を早く公開する圧力も生まれている。」

**出典**  
[公開資料と発言の整理](https://alfw.ai/article/alpoge-buckmaster-navier-stokes-certificate-withheld/)  
[Natureによる数学界の状況](https://www.nature.com/articles/d41586-026-03719-3)

---

### 29、32行目

**問題**  
11月20日時点では「証明」と単純に断定するより、アルポゲ自身の発表どおり「証明を発見したと考えている」「形式証明を公開した」とするのが慎重です。翌日の検証声明は非常に強い裏付けですが、Clayによる認定とは別です。

**文案**  
29：「もう1つが、リーマン予想を証明したという発表だった。」  
32：「10月からのおよそ6週間、数論の専門家アルポゲがClaudeと組み、リーマン予想とその一般化の形式証明を完成させたと発表した。」

**出典**  
[AP通信](https://apnews.com/article/4fe8b69a891f160f9e7f0c85af8c55c8)  
[Leanコミュニティの保存リポジトリ](https://github.com/leanprover-community/riemann-hypothesis/blob/main/README.md)

---

### 30行目

**問題**  
2026年は1859年から167年後なので数え方として正しい一方、「167年間ずっと同一形式で未解決」と誤解されないよう「1859年に提唱」を入れる方が明確です。

**文案**  
「リーマン予想は、素数の分布に関わる、1859年に提唱された予想だ。」

**出典**  
[Clay研究所・リーマン予想](https://www.claymath.org/millennium/riemann-hypothesis/)

---

### 31行目

**問題**  
「零点の割合の記録」だけでは、リーマン予想を67.2％証明したように聞こえます。正確には、臨界線上にあり、かつ単純である零点の割合についての無条件下限を41.6％から約67.2％へ更新したとの主張です。

**文案**  
「リーマン予想そのものは解けなかったが、臨界線上にある単純零点の割合について、保証できる下限を約41.6％から約67.2％へ引き上げた。」

**出典**  
[Anthropic公式発表](https://www.anthropic.com/research/riemann-zeta)

---

### 33行目

**問題**  
「Leanという言葉」は不適切です。Leanは形式証明支援系・プログラミング言語です。また声明を出したのは単一の「開発団体」ではなく、Lean FROとMathlib Initiativeです。17万5,187ファイル、約1,740万行というのがより正確です。

**文案**  
「形式証明は、証明支援系Leanで書かれた17万5187ファイル、約1740万行だった。翌日、Lean FROとMathlib Initiativeは、定理の文と形式証明を検査し、正しいとの共同声明を出した。」

**出典**  
[Leanコミュニティのリポジトリ](https://github.com/leanprover-community/riemann-hypothesis/blob/main/README.md)  
[独立したファイル数・行数の整理](https://www.math.uwaterloo.ca/~mrubinst/alpoge_claude_grh/)

---

### 34行目

**問題**  
「人間だけで」は著者・発表者による申告であることを示す方が安全です。またMasulloの原稿は単なる「別のリーマン予想の証明」より強く、任意の数体のHecke L関数について一般化リーマン予想を主張しています。

**文案**  
「同じ日、MasulloがAIを使わず約12年かけたとする、940ページの一般化リーマン予想の別証明案も公開された。ただし未完成の草稿で、残された計算や未整理の箇所がある。」

**出典**  
[Masullo原稿の案内と読解地図](https://rlankenau.github.io/rh/masullo/)  
[原稿の位置づけ](https://www.arpaia.io/files/mathematics/riemann-hypothesis-masullo.pdf)

---

### 35行目

**問題**  
公開直後についてはアルポゲ自身を含め「全体を読んだ人はいない」という説明と整合しますが、時間とともに変わる事実です。公開時点を明記すべきです。

**文案**  
「公開時点では、アルポゲ本人を含め、この約1740万行を最初から最後まで人間として読み通した人はいなかった。」

**出典**  
[AP通信](https://apnews.com/article/4fe8b69a891f160f9e7f0c85af8c55c8)  
[公開物の概要](https://www.math.uwaterloo.ca/~mrubinst/alpoge_claude_grh/)

---

### 36行目

**問題**  
ほぼ正しいですが、「雑誌」は正確にはClayが定める“Qualifying Outlet”です。査読誌だけに限られるとは規則上断定できません。

**文案**  
「Clay研究所の賞金はまだ出ていない。規則では、指定条件を満たす媒体での公表後、少なくとも2年が経過し、世界の数学界で広く受け入れられる必要がある。」

**出典**  
[Clay研究所の公式規則](https://www.claymath.org/millennium-problems/rules/)

---

### 37行目

**問題**  
「初めて」は言い過ぎです。四色定理、ケプラー予想、有限単純群の分類など、機械検証・巨大証明と人間の理解の隔たりは以前から議論されてきました。今回それが極端かつ象徴的になった、という表現が妥当です。

**文案**  
「機械による形式的な正しさの確認と、人間が全体を理解することとの隔たりが、かつてなく大きく、はっきり表れた。」

**出典**  
[Terence TaoのMath 2.0をめぐる解説](https://conversationswithtyler.com/episodes/terence-tao/)  
[Natureの数学界特集](https://www.nature.com/articles/d41586-026-03719-3)

---

### 39、40行目

**問題**  
数値は正しいですが、無作為抽出された英国数学者全体の代表標本ではありません。また90％は「少なくとも中程度、仕事を脅かすと予想」です。62％は質問を受けた学生50人の部分標本です。

**文案**  
39：「2026年10月に英国の大学で集めた数学者262人の任意回答調査では、90％が、AIは数学者の仕事を少なくとも中程度は脅かすと答えた。」  
40：「学生への設問では、回答した50人の62％が研究者への道が遠のいたと感じ、教員らの59％が5年以内に研究職が減ると予想した。」

**出典**  
[Martingale Foundation調査](https://martingale.foundation/nine-in-ten-mathematicians-surveyed-expect-ai-to-threaten-their-work-as-phd-students-fear-for-their-development-and-careers/)

---

### 41行目

**問題**  
調査対象は約60機関の大学院生・ポスドク268人で、MIT所属者だけではありません。また設問は「教授になりやすいか」ではなく、「テニュアトラック職を得やすくなるか」です。調査自身も科学的な代表標本ではないと注意しています。

**文案**  
「MITの博士課程学生らが約60機関の大学院生とポスドク268人に行った任意回答調査では、AIによってテニュアトラック職を得やすくなると答えた人は、ごく少数だった。」

数値の7％を残すなら、図表の元データと丸め方を再確認してから使うのが安全です。

**出典**  
[調査原論文](https://arxiv.org/abs/2610.40584)

---

### 42行目

**問題**  
趣旨は正しいですが、「AIで先に論文にしてしまう」は説明的な補足です。サルナックの直接発言は「他人がすばやく持っていって論文を書けるため、誰も新しいアイデアを共有したがらない」です。

**文案**  
「数論学者ピーター・サルナックは、誰かが新しいアイデアをすばやく持ち去って論文にできるため、誰も共有したがらなくなっている、と話す。」

**出典**  
[Nature](https://www.nature.com/articles/d41586-026-03719-3)

---

### 46行目

**問題**  
「Leanを通れば正しい」は重大な単純化です。Leanが保証するのは、与えられた定理文が、採用した公理・定義・カーネルのもとで形式的に導出されたことです。定理文が意図した問題と一致するか、ライブラリやカーネルを信頼できるかは別途確認が必要です。

**文案**  
「数学では、証明支援系のカーネルが、定理文と公理・定義に照らして形式証明を検査できる。ただし、定理文が本来の問題を正しく表しているかは、人間による確認も必要だ。」

**出典**  
[Leanコミュニティのリーマン予想検証リポジトリ](https://github.com/leanprover-community/riemann-hypothesis/blob/main/README.md)  
[独立した依存公理監査](https://arxiv.org/abs/2611.37492)

---

### 47行目

**問題**  
「人間より速く走る選手」は一部の特定課題では妥当ですが、研究数学全般で人間より速いと一般化するには広すぎます。

**文案**  
「つまり数学では、AIは審判そのものではなく、選手や共同研究者にもなり始めた。特定の問題では、人間を大きく上回る速さで探索する。」

---

### 48行目

**問題**  
趣旨は正しいですが、現状の事実の断定ではなく、Taoが提示した予測・研究構想です。

**文案**  
「テレンス・タオは、数学が『証明不足』の時代から『証明過剰』の時代へ移る可能性がある、と論じている。」

**出典**  
[Conversations with TylerでのTaoの説明](https://conversationswithtyler.com/episodes/terence-tao/)  
[Axios](https://www.axios.com/2026/09/08/ai-math-anthropic-openai-google)

---

### 52行目

**問題**  
概ね正しいですが、公式授賞理由は「ニューラルネットワークの基礎を作った」より、「人工ニューラルネットワークによる機械学習を可能にした基礎的発見と発明」です。

**文案**  
「2024年のノーベル物理学賞は、人工ニューラルネットワークによる機械学習を可能にした基礎的発見と発明に対して、ホップフィールドとヒントンに贈られた。」

**出典**  
[ノーベル賞公式発表](https://www.nobelprize.org/uploads/2024/11/press-physicsprize2024-2.pdf)

---

### 53行目

**問題**  
TCVを「核融合の実験炉」と呼ぶと、発電・エネルギー増幅を目指す炉のように聞こえます。これはスイスの研究用トカマク装置です。またAIは19個のコイルを個別に直接操作したというより、19個の磁気コイルを用いる制御系を学習しました。

**文案**  
「2022年には、AIがスイスの研究用トカマクTCVで、19個の磁気コイルを使って複数のプラズマ形状を制御した。核融合発電を実現したわけではない。」

**出典**  
[Google DeepMind公式解説](https://deepmind.google/blog/accelerating-fusion-science-through-learned-plasma-control/)

---

### 54行目

**問題**  
「従来の方法」全般ではなく、ECMWFの決定論的予報システムHRESとの比較です。また「項目の約9割」は、変数と予報時間を組み合わせた検証ターゲットです。

**文案**  
「GraphCastは、単一TPUで10日予報を1分未満で生成し、ECMWFの決定論的予報HRESと比べた1380の変数・予報時間の組み合わせの約90％で、より高い精度を示した。」

**出典**  
[Science論文](https://doi.org/10.1126/science.adi2336)  
[Google DeepMind公式解説](https://deepmind.google/blog/graphcast-ai-model-for-faster-and-more-accurate-global-weather-forecasting/)

---

### 55行目

**問題**  
「物理の新しい法則」の定義が曖昧で、「まだ確かめられていない」という全分野的な不存在証明も困難です。AIが有用な経験則・有効モデル・候補方程式を見つけた研究は存在します。

**文案**  
「ただし、既存理論の補助ではなく、自然界の新しい基本法則をAIが単独で発見し、実験で広く確認されたといえる例は、まだ明確ではない。」

---

### 57行目

**問題**  
公開された2億超は実験で決定した構造ではなく「予測構造」です。ここは明示した方がよいです。

**文案**  
「AlphaFoldは、たんぱく質の立体構造を予測し、2億を超える予測構造をデータベースで公開した。その開発は2024年のノーベル化学賞の対象になった。」

**出典**  
[AlphaFold公式ページ](https://deepmind.google/science/alphafold/)  
[ノーベル化学賞公式資料](https://www.nobelprize.org/uploads/2024/10/advanced-chemistryprize2024.pdf)

---

### 58行目

**問題**  
「220万の新しい結晶を見つけた」は元発表の広報表現ですが、論文上は「既存データベースに対して安定と予測された220万の結晶構造」です。うち特に安定な候補は約38万で、全件が新規・合成可能とは主張できません。

**文案**  
「GNoMEは、既存データベースに照らして安定と予測される220万の結晶構造を報告した。しかし、既知構造に近い候補や、実際の合成可能性が不明な候補も多いと批判された。これは予測候補であり、作られた物質の数ではない。」

**出典**  
[Nature原論文](https://doi.org/10.1038/s41586-023-06735-9)  
[C&ENによる検証報道](https://cen.acs.org/research-integrity/Google-DeepMind-structures-near-duplicates-questionable/104/web/2026/10)

---

### 59行目

**問題**  
正しいものの、「試験まで進んだ」より、71人を無作為化した第2a相試験が完了・報告された、とする方が正確です。なお有効性を確証する規模ではなく、主要評価項目は安全性でした。

**文案**  
「AIで標的選定と分子設計を行ったrentosertibは、71人を対象とする第2a相試験まで進んだ。主要評価項目は安全性で、まだ承認薬ではない。」

**出典**  
[Nature Medicine論文](https://www.nature.com/articles/s41591-025-03743-2.pdf)  
[PubMed](https://pubmed.ncbi.nlm.nih.gov/40461817/)

---

### 61行目

**問題**  
「人間の研究者と組んで、Natureに論文を載せた」だと、AI自身が著者になったようにも読めます。実際には人間の研究チームが、Co-ScientistとRobinのシステムおよび実験結果をNature論文として報告しました。

**文案**  
「人間の研究チームは、GoogleのCo-ScientistとFutureHouseのRobinを用いて仮説や治療候補を提案・実験し、その結果を2026年にNatureで報告した。」

**出典**  
[Natureのプレスリリース](https://www.natureasia.com/en/info/press-releases/detail/9330)  
[Co-Scientist論文](https://www.nature.com/articles/s41586-026-10644-y_reference.pdf)  
[Nature社説](https://www.nature.com/articles/d41586-026-01551-3.pdf)

---

### 62行目

**問題**  
「作者を突き止めた」は強すぎます。AIはLouis-Guy-Charles-Guillaume de Rohan-Chabotを有力候補として挙げ、歴史家が日記・書簡で補強しましたが、Yaleの目録はなお「作者不明」で、査読も未了です。また「作者」より「画家・制作者」が適切です。

**文案**  
「11月には歴史学で、AIが1808年の匿名スケッチ帳の制作者としてフランス貴族Rohan-Chabotを提案し、歴史家が日記や書簡で裏付けたと発表した。Yaleの目録はまだ作者不明のままで、査読前である。」

**出典**  
[TechRadar](https://www.techradar.com/ai-platforms-assistants/chatgpt/chatgpt-6-2-makes-significant-historical-discovery-in-only-22-minutes-openai-model-names-anonymous-creator-of-1808-sketchbook-in-remarkable-find)  
[資料状況の検証記事](https://news.lyntev.com/news/gpt-6.2-astra-1808-sketchbook-yale-chabot)

---

### 65行目

**問題**  
「盤上のゲーム」全般では広すぎます。AIが人間を明確に超えたのは、ここで扱ったチェス・囲碁・将棋など、完全情報・二人・零和型の主要ゲームです。すべての盤上ゲームについて証明されたわけではありません。

**文案**  
「チェス、囲碁、将棋では、AIはすでに3段目にいる。通常の条件で人間の最上位が追いつくのは難しい。」

---

### 66行目

**問題**  
リーマン予想については強い形式検証がある一方、Clayの認定前です。数学全体が「3段目へ移った」とするには、まだAIが苦手な分野・問題選択・概念形成も多く、断定が強めです。

**文案**  
「数学の一部では、2段目から3段目への移行を思わせる例が現れた。AIはミレニアム問題の候補証明にまで関与している。」

---

### 68行目

**問題**  
「どの分野も同じ向きに進んでいることは確か」は検証不能な一般化です。分野ごとにデータ、実験コスト、誤りの検出可能性、規制、説明責任が大きく異なります。

**文案**  
「進み方とAIの役割は分野ごとに大きく違うが、多くの分野で、人間とAIの分業を見直す動きが始まっている。」

---

## 抜けている重要な事実

- **計算資源と再現可能性**：OpenAIのナビエ・ストークス実行は、一般の数学者には利用できない規模だったと推定されています。AIの能力だけでなく、資金・計算資源へのアクセス格差も重要です。
- **2026年の数学成果はすべて同じ確度ではない**：人間が読める論文として検証されたもの、Leanカーネルだけが検査したもの、まだプレプリント段階のものを区別すべきです。
- **Lean検証の意味**：形式検証は非常に強い証拠ですが、「人間の説明」「定理文の妥当性」「新しい概念の価値」「Clayの賞の認定」とは別問題です。
- **数学者側の肯定的評価**：不安の調査が厚い一方、AIが文献探索、反例探索、形式化、単調作業を助け、「数学発見の黄金時代になり得る」と期待する数学者もいます。たとえばNatureの記事はJames Maynardらの楽観論も紹介しています。
- **アンケートの限界**：262人調査も268人調査も無作為抽出による代表調査ではありません。強い不安の存在を示す資料ではありますが、「数学者の90％」一般へそのまま外挿すべきではありません。

## 構成上の偏り

全体として、前半はAIをかなり強く持ち上げ、後半は数学者の失職不安を強く描いています。特に「初めて」「確かだ」「人間より速い」「追いつけない」が重なり、2026年の未確定な発表を歴史的事実として先取りする傾向があります。

バランスを取るには、次の三つを一度明示するとよいです。

1. AIの成果には「人間が検証済み」「形式検証のみ」「未検証」の三段階がある。  
2. 現在の最も強い成果も、人間の問題設定、既存文献、実験、形式化基盤に依存している。  
3. AIは数学・科学全体を一様に進んでいるのではなく、正解を機械的に検査できる領域から先に進んでいる。
## 2 回目の確かめで足した物（2026-12-02）

- 約7万6千行（7.6万行）、5日後（11月25日）、6種の検査器、概要 45ページ | リーマン予想の形式証明の短縮版（compact edition。Luke Sernau ら）。11月26日に 6 つのカーネルすべてが受理 | Michael Rubinstein（Waterloo 大学）の検証の記録 | https://www.math.uwaterloo.ca/~mrubinst/alpoge_claude_grh/ | 2026-12-02 に開いた
- 壊れるなら速度が限りなく大きくなる | ナビエ–ストークスの問題文（Fefferman）「if there is a solution with a finite blowup time T, then the velocity becomes unbounded near the blowup time」 | クレイ研究所の問題文 | https://www.claymath.org/wp-content/uploads/2022/06/navierstokes.pdf | 2026-12-02 に開いた
- 面の高さ −log10|ζ(s)| | P9 のゼータの曲面。0<実部<1、0.5<虚部<45 の格子で mpmath が計算した値（zeta_grid.npz）。零点の位置は zeros100.npy | 試算（research/2026-12-02-ai-knowledge） | - | 2026-12-02 に 3 点を計算し直して確かめた
- 将棋の中継では、評価値を手がかりに見る楽しみ方が広がった | 評価値の表示は 2013 年の電王戦で好評で、視聴者から「タイトル戦でも出してほしい」という声が届き、同年の竜王戦から人間どうしの中継に入った。形勢が動くとコメントが盛り上がる | テレ朝NEWS「ニコ生担当者が明かす将棋の“AI評価値”秘話」（2024-10-19） | https://news.tv-asahi.co.jp/news_society/articles/900010389.html | 2026-12-02 に開いた

## 7 回目の確かめ（推論の強さ medium）で足した物（2026-12-02）

- 第 III 相、320 人を予定、2026年9月（9月10日に最初の患者へ投与）、中国の 47 施設 | AI で設計した薬 Rentosertib の臨床試験 GENESIS-IPF-3。第 IIa 相（71 人）は終了。未承認 | Insilico Medicine の発表（2026-09-10） | https://insilico.com/news/isn1009261-insilico-medicine-doses-first-patient-genesis-ipf-3 | 2026-12-02 に開いた
- 同時に約 1 万（10,000）のエージェント、開始から約 88 時間で到達、Lean の形式化と検査にさらに 17 時間 | OpenAI のナビエ–ストークスの発表（2026-09-08）。「on the order of 10,000 concurrent agents」「about 88 hours after the first agents were launched」「Lean formalization and verification took an additional 17 hours」 | OpenAI | https://openai.com/index/navier-stokes-solution/ | 2026-12-02 に開いた
- 「解決されたらしいという発表を検討する。急がない」 | クレイ数学研究所の発表（2026-09-11）。「contemplate the announcement that the Navier-Stokes problem has apparently been settled」「The process is deliberately unhurried」。解決とは認めていない | Clay Mathematics Institute | https://www.claymath.org/news/navier-stokes-announcement/ | 2026-12-02 に開いた
- 全体で約11万行（113,000 行）、コードは約7.6万行（76,000 行） | リーマン予想の形式証明の短縮版（compact edition）の行数。「About 76,000 lines of code; 95,000 non-blank lines with comments; 113,000 lines in all」 | 短縮版の README | https://raw.githubusercontent.com/lsernau/grh-lean/main/grh-compact/README.md | 2026-12-02 に開いた
- 約 7%、268 人 | 大学院生とポスドクの調査。「only around 7% of the 268 voluntary respondents … felt that AI developments would make it easier for them to get a job that would lead to an eventual professorship」 | Nature（2026-11-23） | https://www.nature.com/articles/d41586-026-03795-5 | 2026-12-02 に開いた
- 1380 の項目の 90% 超、HRES（ECMWF の予報）、10 日先を 1 分足らず | GraphCast。「more accurate predictions on more than 90% of 1380 test variables and forecast lead times」 | Google DeepMind（2023-11-14） | https://deepmind.google/blog/graphcast-ai-model-for-faster-and-more-accurate-global-weather-forecasting/ | 2026-12-02 に開いた
- 124 人（ポスドク 25、若手・中堅 43、教授 56）、59% | Martingale の調査の「academics」の回答者。5 年以内に研究職が減ると見る割合 | Martingale Foundation の報告書 | https://martingale.foundation/wp-content/uploads/2026/10/Martingale-Foundation-Mathematics-in-the-Age-of-AI-Briefing-Note.pdf | 2026-12-02 に本文で確かめた
