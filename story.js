/* DAKINE S28/F28 季節商品資訊（來源：原廠 SPRING 2028 + FALL 2028 Sales Sample Colors 型錄、Dakine 台灣訂單本、原廠官網商品資料）
   只放商品本身的資訊（系列、材質、機能、配色方向）。不放任何價格、銷售目標、折扣、原廠日期與內部時程。
   season＝右上「季節商品資訊」面板。sx＝series/ 型錄頁（已遮掉型錄日期、價格欄）；pick＝'分頁|系列' 自動帶該系列有商品圖的款。 */
window.DK_STORY = {
  season: {
    title: 'DAKINE S28/F28 季節商品資訊',
    lead: '這次訂貨涵蓋 2028 春夏（S28）與 2028 秋冬（F28）：生活包款、旅行箱袋、帽款、衝浪、單車五條線以 S28 為主，F28 加秋冬新配色；雪地（手套、背包、雪板袋、雪鏡、護具、保暖配件、雪具保養）都在 F28。長銷款在卡片標「常青款」。',
    sections: [
      {
        h: '分頁內容',
        note: '到貨月份待原廠提供，卡片只標季別。',
        table: {
          head: ['分頁', '季別', '內容'],
          rows: [
            ['生活系列', 'S28／F28', 'Campus、Heli Daypack LT、J-Connection 2.0、Renovation 2.0、Method、Educated、365 後背包，腰包、斜背包、托特與收納小物'],
            ['旅行箱袋', 'S28／F28', 'Split 滾輪袋、行李箱與旅行後背包、EQ 2.0 旅行袋、Neo Coated 防潑水塗層系列、盥洗包'],
            ['帽款', 'S28', '高帽冠、中帽冠、低帽冠三種版型的網帽與棒球帽'],
            ['衝浪', 'S28', '止滑墊、腳繩、衝浪板袋與板襪、車架護墊、衝浪帽、乾濕分離包，加上 Mayhem 聯名'],
            ['單車', 'S28', '水袋背包、腰包、手套、護具、安全帽、護目鏡、載車與托運用品'],
            ['雪地', 'F28', '手套、野雪與滑雪背包、雪板袋與雪鞋袋、雪鏡與鏡片、安全帽與護具、毛帽與保暖配件、雪具保養']
          ]
        }
      },
      {
        h: '生活與旅行',
        cards: [
          { t: 'HELI DAYPACK LT', sx: ['s03'], pick: ['生活系列|HELI DAYPACK LT'], b: [
            '以經典 Heli 野雪背包為原型的輕量日用款，保留前方交叉彈力繩。',
            '22L、18L、14L 三個尺寸，另有迷你吊飾；S28 四色、F28 再加三色。',
            '多款配色用 Multi Ripstop、Crushed Ripstop 格紋防撕裂布，部分為塗層版本。'
          ]},
          { t: 'J-CONNECTION 2.0', sx: ['s04', 's05'], pick: ['生活系列|J-CONNECTION 2.0'], b: [
            '一系列可以互相搭配的小包：June 後背包、Jude 卡夾、Jagger 兩用腰包、Journey 迷你斜背包、Jean 腰包。',
            '同一組配色，方便整組陳列、搭配加購。'
          ]},
          { t: 'RENOVATION 2.0', sx: ['s06'], pick: ['生活系列|RENOVATION 2.0'], b: [
            '輕量日常包：托特 33L、斜背包、LT 後背包 22L、腰包。',
            'Micro Coated 塗層面料，好清理。'
          ]},
          { t: 'SPLIT／EQ 旅行系列', sx: ['s20', 's17'], pick: ['旅行箱袋|SPLIT FRANCHISE', '旅行箱袋|EQ DUFFLE'], b: [
            'Split：分層開口，像隨身帶一個置物櫃；有四輪行李箱、滾輪袋、登機箱與旅行後背包。',
            'EQ 2.0 旅行袋：可收折的圓筒袋，35L／50L／75L，另有迷你吊飾。',
            'Neo Coated：Split 與 EQ 的防潑水塗層版本，表面好擦拭。'
          ]}
        ]
      },
      {
        h: '衝浪與單車（S28）',
        cards: [
          { t: '職業選手簽名止滑墊', sx: ['s33', 's34'], pick: ['衝浪|SURF TRACTION SIGNATURE'], b: [
            'Andy Irons、Bruce Irons、Jack Robinson、Shane Dorian、Jackson Dorian、Erin Brooks 簽名款。',
            '可生物分解的 Friendly Foam，搭 3M 海洋級背膠。'
          ]},
          { t: '衝浪腳繩', sx: ['s37', 's40'], pick: ['衝浪|SURF LEASHES', '衝浪|BIG WAVE LEASHES'], b: [
            '日常款 Kaimana、Kainui Plus／Team、Procomp，6–8 呎；大浪款 5/16 吋 Kainui 與 7/16 吋 Peahi。',
            '長板、SUP、水翼、河浪、趴板各有專用腳繩。'
          ]},
          { t: 'MAYHEM × DAKINE', sx: ['s31', 's32'], pick: ['衝浪|MAYHEM X DAKINE'], b: [
            '與 Mayhem（Lost Surfboards）的聯名：止滑墊、腳繩、衝浪網帽、後背包、車架護墊，聯名配色。'
          ]},
          { t: '單車', sx: ['s57', 's58'], pick: ['單車|BIKE BACKPACKS', '單車|BIKE HIP PACKS'], b: [
            'Drafter、Syncline、Session 水袋背包與 Hot Laps 腰包是主力，女款與兒童款另列。',
            'Slayer 安全帽、D3O 護膝護肘、越野手套與 Venue 護目鏡。'
          ]}
        ]
      },
      {
        h: '雪地（F28）',
        cards: [
          { t: '手套', pick: ['雪地|手套'], b: [
            'GORE-TEX 防水款 Titan 2.0、女款 Sequoia 2.0、Baron、Excursion；Leather DLX 真皮加厚版；短筒 Kodiak 2.0、Fillmore、Camaro。',
            '女款、兒童與幼童另有尺寸；材質依官網資料列在卡片「看商品細節與材質」。'
          ]},
          { t: '背包、板袋、雪鏡', pick: ['雪地|後背包', '雪地|雪板袋與雪鞋袋', '雪地|雪鏡與鏡片'], b: [
            'Heli 2.0、Poacher 2.0 野雪背包可外掛雪板；Low Roller、High Roller 雪板滾輪袋依板長分 cm。',
            'Sector、Domain、Venue 雪鏡都有替換鏡片；兒童 Playground 雪鏡。'
          ]},
          { t: '保暖配件與雪具保養', pick: ['雪地|帽款與保暖配件', '雪地|雪具保養與配件'], b: [
            'Cutter 2.0 毛帽、Ninja 2.0 頭套、Prowler 2.0 頸套等保暖配件。',
            '雪板蠟、保養工具組、止滑貼，適合櫃台加購。'
          ]}
        ]
      }
    ],
    foot: '資料來源：原廠 SPRING 2028 + FALL 2028 Sales Sample Colors 型錄、Dakine 台灣訂單本、Dakine 官網商品資料（材質、尺寸重量）。'
  }
};
