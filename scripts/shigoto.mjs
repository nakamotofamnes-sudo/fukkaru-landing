// 記事が「何の仕事の話か」を、ここ1か所で決める（2026-12-27）
//
// なぜ要るか：
// まとめのページ（柱）・関連記事・相談の欄は、記事の JSON にある category だけを見て選んでいた。
// category は記事を書くAIが付けるので、「沼津市の単身引越し」が「家具組立」、「木の伐採」が「庭まわり」になり、
// 引越しの記事から家具の組み立てへ、伐採の記事から空き家調査へ案内していた。
// 2026-12-27 に数えたら、240本のうち 130本ほどで、案内先がずれているか、どこにもつながっていなかった。
//
// **記事の JSON は直さない。**題名と住所（slug）から、組み立てるときに決める。
// これから自動で増える記事にも、そのまま効く。例外は下の KOTEI に1行足す。
//
// 使っている所：build-blog.mjs（記事・まとめ・一覧）／vite.config.ts（トップの記事の札）／
// public/keisoku.js に渡す「仕事」の名前。

/** 仕事の一覧。label は画面に出る分類の名前、pillar はまとめのページ（content/pillar の slug） */
export const SHIGOTO = {
  shisetsu: { label: '引越し・家具の運搬', pillar: 'hikkoshi-unpan' },
  tanshin: { label: '引越し・家具の運搬', pillar: 'hikkoshi-unpan' },
  unpan: { label: '引越し・家具の運搬', pillar: 'hikkoshi-unpan' },
  houjin: { label: '引越し・家具の運搬', pillar: 'hikkoshi-unpan' },
  nizukuri: { label: '荷造り・荷解き', pillar: 'hikkoshi-unpan' },
  idou: { label: '家具の移動・模様替え', pillar: 'kagu-kumitate' },
  kumitate: { label: '家具の組み立て', pillar: 'kagu-kumitate' },
  heya: { label: '片付け・遺品整理', pillar: 'katazuke' },
  fuyohin: { label: '不用品の運搬・引き取り', pillar: 'fuji-unpan-kaitori-guide' },
  gomi: { label: 'ごみの出し方', pillar: 'fuji-gomi-dashikata' },
  gomi_hoka: { label: 'ごみの出し方', pillar: 'katazuke' },
  kusa: { label: '草刈り・草むしり', pillar: 'kusakari' },
  niwaki: { label: '庭木の伐採・剪定', pillar: 'kusakari' },
  jari: { label: '防草シート・砂利', pillar: 'kusakari' },
  anchor: { label: '物置', pillar: 'monooki-anchor' },
  monooki: { label: '物置', pillar: 'monooki' },
  senjo: { label: '高圧洗浄・掃除', pillar: 'senjo' },
  jikka: { label: '空き家・実家の片付け', pillar: 'akiya' },
  akiya: { label: '空き家・建物の管理', pillar: 'akiya' },
  line: { label: '駐車場のライン引き', pillar: null },
  kaimono: { label: '買い物代行', pillar: 'kaimono' },
  kaisha: { label: '会社のこと', pillar: null },
};

// 題名だけでは決まらない記事。slug → 仕事
const KOTEI = {
  'fukkaru-toha-fuji-benriya': 'kaisha',
  // 「老人ホーム」とあるが、運ぶ先のない荷物を片付ける話（施設の引越しは 'shisetsu'）
  'roujin-home-taikyo-nimotsu-katazuke': 'heya',
  // 「刈った草の出し方」「枝の出し方」と題名にあるが、読む人が頼むのは草刈り
  'fuji-kusakari-erabikata-nanndemoya': 'kusa',
  'fuji-kusakari-shori-benriya-hikaku': 'kusa',
  // 「落ち葉片付け」とあるが、離れて住む人の別荘の庭の話
  'izu-besso-niwa-kusakari-ochiba-benriya': 'akiya',
};

// **上から順に当てる。**はじめに当たったものに決まるので、並びが大事。
// 例：「引越しのとき物置はどうするか」は物置の話、「引越し前の片付け」は片付けの話なので、引越しより先に置く
const JUNBAN = [
  ['kaimono', /買い物|買い出し/],
  ['line', /ライン引き|白線/],
  ['anchor', /アンカー/],
  // 物置の中身を片付ける話は、不用品のほうへ
  ['fuyohin', /物置(?:の中|の片付け|片付け|・倉庫の片付け)/],
  ['shisetsu', /老人ホーム|介護施設|施設から施設/],
  // 空き家・実家を片付ける話は「離れて住む家族が、立ち会わずに頼む」記事。空き家のまとめへ
  ['jikka', /(?:空き家|空家|実家|別荘).*(?:片付け|片づけ|残置物)/],
  // 富士市以外の「出し方」。早見表は富士市だけの内容なので、片付けのまとめへ。相談の例も、引き取り・解体の話にする
  ['gomi_hoka', /(?:富士宮|沼津|静岡|三島|御殿場|裾野|伊豆の国|伊豆|伊東|熱海)市.*(?:捨て方|捨てるには|出し方|粗大ごみ|粗大ゴミ|ごみの持ち込み)/],
  ['gomi', /捨て方|捨てるには|出し方|どう出す|粗大ごみ|粗大ゴミ|一般廃棄物|市が受けない|家電4品目|持ち込み先/],
  ['monooki', /物置|倉庫/],
  // 部屋を丸ごと片付ける話（1R・1K 40,000円〜）と、品物を運び出す話（5,000円〜）は、料金も頼み方も別
  ['heya', /ゴミ屋敷|ごみ屋敷|遺品|生前整理|部屋の片付け|引越し前の片付け/],
  ['fuyohin', /片付け|片づけ|不用品|残置物|手放/],
  ['nizukuri', /荷造り|荷解き/],
  // 家具の組み立てが主役の記事（「引越し・新築時の家具組立」「IKEAの家具を嫌がる理由」）は、運搬より先に
  ['kumitate', /IKEA|イケア|家具組立・移動/],
  ['houjin', /部品|資材を/],
  ['idou', /家具(?:の)?移動|模様替え/],
  // 部屋ごと引っ越す人と、1点だけ運びたい人は、送っていただく写真も料金も別（15,000円〜 と 8,000円〜）
  ['tanshin', /単身|(?:引越し|引っ越し)の見積/],
  ['unpan', /引越|引っ越|冷蔵庫|洗濯機|運搬|輸送|配送|運ぶ/],
  ['jari', /防草シート|砂利/],
  // 空き家の話は、草や庭の話でも「離れて住む人が、代わりに頼む」記事
  ['akiya', /空き家|空家|実家|見回り|見守り|共用部|アパート|マンション管理|別荘/],
  ['niwaki', /伐採|剪定|抜根|切り株|庭木|枝|竹/],
  ['kusa', /草刈|草むしり|草取り|雑草|除草|草/],
  ['kumitate', /組立|組み立て|家具|ベッド|デスク|机|棚|テレビ台/],
  ['senjo', /洗浄|清掃|掃除|カーポート|汚水|外壁|洗車/],
  ['niwaki', /庭/],
];

// 題名で決まらないときの受け皿（記事の JSON の category）
const CATEGORY = {
  '家具組立': 'kumitate', '物置': 'monooki', '庭まわり': 'kusa', '草刈り': 'kusa', '不用品の運搬': 'fuyohin',
  '掃除': 'senjo', '水まわりの軽作業': 'senjo', '空き家・マンション管理': 'akiya', '荷造り・荷解き': 'nizukuri',
  '家具移動・模様替え': 'idou', '家具の運搬': 'unpan', '軽引越し': 'unpan', '買い物代行': 'kaimono', '会社のこと': 'kaisha',
};

/** 記事 → 仕事の id。決まらなければ null（分類はもとの category のまま、まとめの案内は出さない） */
export function shigotoOf(article) {
  if (KOTEI[article.slug]) return KOTEI[article.slug];
  const t = String(article.title || '');
  const hit = JUNBAN.find(([, re]) => re.test(t));
  return hit ? hit[0] : CATEGORY[article.category] || null;
}

/** 画面に出す分類の名前 */
export function bunruiOf(article) {
  const s = SHIGOTO[shigotoOf(article)];
  return s ? s.label : article.category || 'コラム';
}

/** まとめのページの slug（無ければ null） */
export function pillarSlugOf(article) {
  const s = SHIGOTO[shigotoOf(article)];
  return s ? s.pillar : null;
}

/** まとめのページで、相談の欄に出す仕事（1つのまとめに仕事がいくつか入るので、代表を1つ決める） */
const PILLAR_SHIGOTO = {
  'hikkoshi-unpan': 'unpan',
  'kagu-kumitate': 'kumitate',
  katazuke: 'heya',
  'fuji-unpan-kaitori-guide': 'fuyohin',
  'fuji-gomi-dashikata': 'gomi',
  kusakari: 'kusa',
  monooki: 'monooki',
  'monooki-anchor': 'anchor',
  senjo: 'senjo',
  akiya: 'akiya',
  kaimono: 'kaimono',
};
export function shigotoOfPillar(slug) {
  return PILLAR_SHIGOTO[slug] || 'kaisha';
}
