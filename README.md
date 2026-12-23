# Lumi · Aimi 小小花园 · 幼儿英语启蒙

给 4 岁小朋友做的英语学习小游戏：**听音喂食、摘菜复习、装扮小屋**，全部用单个 HTML 文件 + 本地图片实现，不依赖 CDN、框架、构建工具，手机竖屏一屏就能玩。

<p align="center">
  <img src="docs/shot-home.jpg" width="31%" alt="首页：小花园与三个板块">
  <img src="docs/shot-feed.jpg" width="31%" alt="听音喂食：听单词选图卡">
  <img src="docs/shot-wardrobe.jpg" width="31%" alt="装扮小屋：水彩纸娃娃换装">
</p>

**亮点**

- **12 类 111 个词**：数字、颜色、水果、动物、交通、身体、情绪、家人、天气、服装、职业、形状。图卡是 84 张手绘水彩插画（`assets/word/`，200×200 透明 PNG，合计 884KB），数字用大号数字卡、颜色用色块卡、形状用内联 SVG。
- **零音频文件**：单词朗读走浏览器 `speechSynthesis`，提示音用 Web Audio 现场合成，断网也能响。
- **正向激励**：胡萝卜/爱心、5 题一关、宝箱随机开出 20 件装扮，亲密度 0~60 逐件解锁。
- **三层存档**：localStorage → 导出/导入存档码 → 可选的自建同步微服务（`sync.py`，纯标准库，无第三方依赖）。
- **家长看板**：每个词的答对/答错次数、正确率、错词排行、今日学习量。

---

## 打开先问一句"主人，你叫什么名字"

每次打开或刷新页面，先出现一张小卡片：

```
主人，你叫什么名字呀？
[ 例如：Aimi / 木木 ]
[ 口令（4~8 位，家长定） ]
👧 Aimi   👧 木木          ← 记过口令的，点一下直接进
[ 开始游戏 ]
```

- **存档身份 = 名字 + 口令**：`Aimi + 2580` 和 `Aimi + 9999` 是两份互不相干的记录，别人家孩子也叫 Aimi 也不会串。
- 口令规则：4~8 位，数字/字母都行，家长随便定一个。存档键只用**口令指纹**；为了让孩子"一点就进"，最近用过的 名字+口令 会记在本机 `localStorage`（`aimi_creds_v1`，明文，仅本机可读）；**服务端不存口令**，文件名是 `sha1(名字 + 口令)`，存档内容里也只写名字。
- 上次用过的名字/口令会自动填好，孩子只要点「开始游戏」；同一名字存过多个口令时，快捷按钮会显示 `Aimi ①` `Aimi ②` 区分。
- 右上角 `👧 Aimi` 可以随时切换主人/口令；升级前那份"只有名字"的存档，会在第一次用同样名字登录时自动迁移过去。
- 名字和口令会同时写进浏览器本地和服务器（见下面「存档」），所以换手机、换浏览器、清缓存都不丢。

## 三个板块

| 板块 | 玩法 | 练什么 |
| --- | --- | --- |
| 🥕 **听音喂兔子** | 听到单词发音，在 3~4 张图卡里点出正确的那张；答对后胡萝卜从卡片位置飞向小兔子，兔子蹦一下、爆星星、+1 | 听音辨义、单词—图像联结 |
| 🧺 **摘菜复习** | 菜地里冒出单词筐，看图选词 / 看词选图，答对才摘得下来，攒进菜篮 | 复习已学词、字形记忆 |
| 🏡 **装扮小屋** | 给水彩纸娃娃换装：5 条裙子、2 件外套（米白开衫/粉纱披肩）、8 件头饰（蝴蝶结、雏菊发夹、草帽、碎花发带、白蕾丝发带、雏菊花环、小熊头套、紫花小皇冠）、4 件手持（雏菊小篮、胡萝卜篮、小藤篮、向日葵花束）、1 套蕾丝鞋袜，共 20 件；裙子/外套/头饰/手持/鞋袜五个位置可同时穿，亲密度 0~60 逐件解锁 | 正向激励，让孩子愿意回来 |

### 关卡与宝箱
- 每答对 1 题点亮 1 个圆点，**满 5 题过关**（`LV_STEP = 5`），关卡 +1、宝箱 +1。
- 首页宝箱按钮会弹跳并带数字角标；开箱必得一件**还没解锁、也没送过**的装扮，自动穿上；全部收集完则 +5 爱心。
- 每日爱心/胡萝卜上限 `DAY_MAX = 40`，避免一口气刷完。

### 发音与音效（针对 4 岁）
- **每次出题先响一段「叮—咚—叮」铃声**（Web Audio 现场合成 C6/E6/G6 三音 + 高频泛音，不加载任何音频文件，断网也能响），把注意力先拉回来，再开口读词。
- 铃声后隔约 0.7 秒读单词（语速 0.6），再隔约 0.55 秒**更慢地读第二遍**（语速 0.5）；用浏览器 `speechSynthesis`（en-US）。
- 答对时换成上扬的「叮咚」奖励音，再读 `Yes! apple` → 正常 → 更慢，共三遍。
- 音色取决于设备自带 TTS（iPad 上最自然的是 Ava / Allison / Samantha），代码侧只能通过**降速 + 铃声开场 + 优选 voice 列表**改善。iOS 需要先点一次屏幕才允许出声（浏览器策略），点「开始游戏」即已解锁。

### 首页招呼（中文萌萌女声）
- 点「开始游戏」进首页时，小兔子会先轻轻「叮咚」一声，然后用中文女声说：**「欢迎回来，<名字>，今天可以陪我玩吗？」**，气泡同时显示同一句。
- 中文部分单独走一套语音通道：`lang='zh-CN'`、`pitch=1.5`（音调拉高更萌）、`rate=0.92`（稍慢），并优先挑 `Ting-Ting / Tingting / 婷婷 / Mei-Jia / 美佳 / Xiaoxiao 晓晓 / Huihui 慧慧` 这类女声；英文单词仍用 `en-US` 的原声。
- **点气泡可以再听一遍**（`#bubble` 绑定了 `greetVoice()`）；孩子反复点也不会叠音（有 `greetBusy` 锁）。
- 招呼是在「开始游戏」的点击手势里立刻触发的，这样 iOS 才允许出声；iPhone 如果开了侧边静音开关，网页语音也会被静音。

### 首页小细节
- 花园里有 3 只蝴蝶（粉、蓝两色，用内联 SVG 画，颜色在任何设备上都一致）、2 只蜜蜂沿三条不同轨迹飘飞，扇翅频率不同（蜜蜂更快），纯 CSS 动画，不占性能。
- 首页主视觉是一位**水彩纸娃娃**（Aimi 本人）站在花园里，原来的 3D 小兔子缩小后坐在她脚边当玩伴，会轻轻浮动。
- 换装是"整张画布对齐"：底娃和每件衣物都是同一张 600×1680 的透明 PNG，衣服已经按位置画在画布上，页面只按 `feet → dress → coat → head → hand` 的顺序叠图，不再逐件算百分比坐标，所以任何尺寸下都不会穿歪。

### 家长看板
首页底部「家长」或右上齿轮进入：每个词的**答对/答错次数**、正确率、错词排行、今日学习量、总计；可切换主人、导出/导入存档码、一键重置进度。

---

## 词库：111 个词，12 类

| 分类 | 数量 | 例词 |
| --- | --- | --- |
| 数字 Numbers | 10 | one … ten |
| 颜色 Colors | 10 | red, blue, yellow, green, pink … |
| 水果 Fruits | 10 | apple, banana, orange, grape, pear … |
| 动物 Animals | 14 | cat, dog, rabbit, panda, tiger, duck … |
| 交通 Transport | 9 | car, bus, bike, train, plane, ship … |
| 身体部位 Body | 8 | head, eye, nose, mouth, hand, foot … |
| 情绪 Feelings | 8 | happy, sad, angry, sleepy, scared … |
| 家庭成员 Family | 8 | mom, dad, grandma, grandpa, sister … |
| 天气 Weather | 9 | sunny, rainy, windy, snowy, cloudy … |
| 服装 Clothes | 9 | shirt, pants, shoes, hat, dress … |
| 职业 Jobs | 9 | doctor, teacher, police, farmer, cook … |
| 形状 Shapes | 7 | circle, square, triangle, star, heart, diamond, cross |

> 形状用**内联 SVG** 绘制；数字用大号数字卡、颜色用色块卡；其余 9 类共 84 个词各有**一张水彩卡通插画**（`assets/word/<k>.png`，200×200 透明 PNG，共 884KB），由 `art(it)` 统一渲染，图片缺失时自动回退 emoji。形状与数字/颜色都不需要图片，**加词只需改一行数据**。

### 怎么加自己的词
打开 `index.html`，搜索 `var CATS = [`（词库定义），结构如下：

```js
var CATS = [
  { id:'fruits', name:'水果', icon:'🍎', items:[
    { k:'apple',  w:'apple',  e:'🍎' },
    { k:'banana', w:'banana', e:'🍌' },
    // 形状类不用 emoji，改成 svg: circle / square / triangle / star / heart / diamond / cross
  ]},
];
```

- `k` 是唯一键（家长看板按 `分类.键` 统计，**不要改名**，否则历史记录作废），`w` 是英文单词（交给浏览器朗读，只写一个词或短语），`e` 是 emoji 备用图（找不到 `assets/word/<k>.png` 时才会显示）。
- 新增带插画的词：把同名 PNG（透明底、方形、主体居中）放进 `assets/word/<k>.png`，不用改代码。
- 新加一个分类就再加一个对象，`icon` 用任意 emoji，三个板块和分类筛选条会自动带上它。
- 改完保存、刷新即生效；干扰项会从**同一分类**里随机抽（"🎲 混合"模式则跨分类），所以每类至少留 4 个词最好玩。

---

## 文件结构

```
index.html          单文件应用（HTML + CSS + JS + 词库 + SVG 形状），约 56 KB
sync.py             存档同步微服务（纯标准库，默认监听 127.0.0.1:8903）
assets/             背景、兔子、月亮、宝箱、3 个按钮图标（全部相对路径）
assets/doll/        纸娃娃素材：doll.png 底娃 + 20 件衣物/头饰/手持（同名 _t.png 是衣柜卡片用的小图）
assets/word/        词卡插画：84 张 200×200 透明 PNG，文件名 = 词库里的 k（共 884KB）
deploy/
  nginx-english.locations.conf   nginx 片段：静态站点 + /english/api/ 反代
  aimi-english-sync.service      systemd 单元
```

## 存档

### 分三层，任何一层坏了都不影响玩
1. **本地（主）**：`localStorage`
   - `aimi_state_v1::<名字>::<口令指纹>` 每个「名字+口令」一份状态
   - `aimi_creds_v1` 记住用过的名字+口令（起始页快捷按钮用），`aimi_owner_v1` 上次用的名字
   - 老版本的 `aimi_state_v1`、`lumi_state_v1`、以及上一版按名字存的 `aimi_state_v1::<名字>`，首次登录时自动迁移
2. **服务器（备份 / 跨设备）**：`GET|POST /english/api/state/<名字>?p=<口令>`
   - 每次保存后 1.2 秒合并推一次；打开页面时拉一次，谁的 `updatedAt` 新就用谁的
   - 服务端只存一个 JSON（`/opt/aimi-english/data/<sha1(名字+口令)前16位>.json`），口令不落盘；请求失败全部静默，不会卡住游戏
3. **存档码（手动兜底）**：家长看板里能看到整段 JSON，复制到另一台设备点「导入存档码」即可

### 状态结构
```js
{ carrots, hearts, total, learn:{'分类.单词':{r,w}}, weeds:[], equip:{head,body,face},
  day:{d,n}, cat, lvl, prog, chest, owned:[], updatedAt }
```

## 本地运行

```bash
cd Lumi
python3 -m http.server 8899 --bind 0.0.0.0
# 电脑：http://127.0.0.1:8899/
# 手机（同一 WiFi）：http://<电脑内网IP>:8899/
```

同步服务可选，本地不跑也能玩（同步请求 404 会被静默忽略）：

```bash
AIMI_DATA=./data AIMI_PORT=8903 python3 sync.py
```

## 部署（本次实际用法）

1. 代码目录 `/opt/aimi-english`（本仓库的一份检出），**记得 `chmod -R a+rX`**：scp 上传的文件常是 600，nginx 读不到会 403。
2. nginx：`/etc/nginx/snippets/aimi-english.locations.conf`（仓库 `deploy/` 同名文件），在 `aimi-core.locations.conf` 首行 `include` 进来。

```nginx
location = /english { return 301 /english/; }
location ^~ /english/api/ { proxy_pass http://127.0.0.1:8903/; client_max_body_size 1m; }
location ^~ /english/assets/ { alias /opt/aimi-english/assets/; expires 7d; }
location ^~ /english/ { alias /opt/aimi-english/; index index.html; add_header Cache-Control "no-cache"; }
```

要点：
- `^~` 前缀保证优先于原有兜底的 `location /`（那条反代到微信公众号服务）；`/english/api/` 比 `/english/` 更长，所以先命中反代。
- `alias` **不能**配 `try_files`：nginx 1.14 下目录请求会 403，只用 `alias` + `index`。
- `index.html` 不缓存，改完刷新就生效；图片 7 天缓存。

3. 同步服务：

```bash
cp deploy/aimi-english-sync.service /etc/systemd/system/
systemctl daemon-reload && systemctl enable --now aimi-english-sync
curl http://127.0.0.1:8903/health     # {"ok": true}
```

- 服务器是 CentOS 8 自带的 Python 3.6，`ThreadingHTTPServer` 在 3.7 才有，`sync.py` 里已做兼容兜底。
- 只监听 127.0.0.1，对外只经 nginx 的 `/english/api/`。
- 更新页面：`cd /opt/aimi-english && git pull`；改 `sync.py` 后 `systemctl restart aimi-english-sync`。

## 已知限制

- 发音取决于设备自带 TTS：iPad/iPhone 音质最好，部分安卓机需要系统里装英文语音包。
- 口令只是"防撞名"，不是账号密码：知道名字+口令的人就能读写这份进度，服务端也没有限流。这里只存"答对几题"，没有个人信息，够用；介意的话把 `/english/api/` 的 location 去掉即可退回纯本地存档。
- **口令忘了就打不开那份记录**（本地指纹 + 服务端哈希都是单向的）。想换口令时，先在家长页复制"存档码"，再退回起始页用新口令登录、点"导入存档码"，进度就搬过去了。
- 浏览器无痕模式下本地存储会被清空，页面会在起始卡片上给出提示，这时用「存档码」搬运。
- 没有账号体系、没有排行榜、没有联网对战——刻意保持简单，孩子点开就能玩。

## 待办 / Roadmap

见 [TODO.md](TODO.md) 与 [Issues](https://github.com/yiyezhiqiu331/Lumi/issues)。当前只有一条：**关卡地图（小岛 + 木牌 + 小动物）**，先让孩子玩两天看留存再决定要不要做。

## 说明

玩法灵感来自开源项目 [K-LIU2016/phonics-game](https://github.com/K-LIU2016/phonics-game)（自然拼读练习），本仓库是为自家孩子重写的版本：界面、词库、奖励系统、家长看板均为重新实现，与上游无代码复用关系。

## 许可证

代码与随仓库分发的素材（背景、纸娃娃、84 张词卡插画）均以 [MIT](LICENSE) 授权。素材由 AI 生成并经过手工调色/裁切，如需商用请自行确认可接受。

## 致谢

- 玩法灵感来自 [K-LIU2016/phonics-game](https://github.com/K-LIU2016/phonics-game)。
- 所有插画素材为本项目单独生成，未使用第三方图库。
