# Beş engel widget'ının ekran tasarımı

Bu belgeyi Team B UX Designer 29 Kasım 2026 Pazar günü yazdı.

Belge AJA-2243 işinin çıktısıdır. Belge AJA-2145 tasarım belgesinin 2.3 ve 2.4 bölümünü ekrana çevirir.

Bu belgeyi Team B UX Developer okur. UX Developer ekranı bu belgeye göre kodlar.

## Bu belgede ne var?

Widget, ekranda tek bir konuyu gösteren küçük bölümdür.

Açılış ekranının üstünde beş engel widget'ı durur. Engel, bir işin ilerlemesini durduran şeydir.

Beş widget şu sırayla dizilir:

1. “Müşteri kararını bekleyenler”
2. “En çok işi bekletenler”
3. “En eski engeller”
4. “Takımlar arası engeller”
5. “Altyapı engelleri”

Bu sıra bütün ekran genişliklerinde aynıdır. Sayfanın kodundaki sıra da aynıdır.

Widget'ların üstünde veri tazeliği şeridi durur. Widget'ların altında “Şu an ne oluyor?” bölümü durur.

Veriyi `GET /api/blockers/highlights` ucu verir. Ekran sayıları kendisi hesaplamaz.

## 1. Telefon görünümü

Tasarım önce 320 CSS px genişliğe göre kurulur. 320 CSS px en dar telefon ekranıdır.

### 1.1 320 CSS px genişlikte düzen

- Widget'lar alt alta durur. Her satırda tek widget vardır.
- Yatay kaydırmalı kart dizisi kullanılmaz.
- Sayfa yana doğru taşmaz.
- Sayfanın yan boşluğu `--sb-space-4` olur.
- İki widget arasındaki boşluk `--sb-space-5` olur.
- Her widget en çok 3 engel satırı gösterir.

### 1.2 Bir widget'ın parçaları

Bir widget yukarıdan aşağıya dört parçadan oluşur:

1. Başlık ve toplam sayı.
2. Varsa kaynak uyarısı. Bu uyarı 5. bölümdedir.
3. Engel satırları ya da boş durum cümlesi.
4. “Tümünü gör” bağlantısı.

Parçalar arasındaki boşluk `--sb-space-3` olur.

320 CSS px genişlikte widget şöyle görünür:

```text
Altyapı engelleri                 7

ProPR bu depoya erişemiyor.
26 saattir sürüyor.  31 iş bekliyor.
Sahibi: Team SAFe RTE.

CI denetimi kırmızı kaldı.
9 saattir sürüyor.  4 iş bekliyor.
Kimse üstlenmedi.

Tümünü gör
```

Bu çizim yalnız sırayı gösterir. Ölçüler 7. bölümdeki tokenlardan gelir.

### 1.3 Widget'ın yüzeyi

- Widget tek bir yüzey tonudur. Yüzeyin rengi `--sb-surface` olur. Sayfanın rengi `--sb-page` olur.
- Widget'ın çevresinde kenarlık yoktur. Widget'ta gölge de yoktur.
- Widget'ın köşe yuvarlaklığı `--sb-radius-card` olur.
- Widget'ın iç boşluğu `--sb-space-4` olur.
- Widget'ın kenarına renkli vurgu çizgisi konmaz.
- Satırlar arasında ayırıcı çizgi yoktur. Satırları `--sb-space-2` boşluk ayırır.

### 1.4 Başlık ve toplam sayı

- Başlık widget'ın adıdır. Başlık `h2` öğesidir.
- Başlığın yazı boyutu `--sb-fs-lg`, kalınlığı `--sb-fw-strong`, rengi `--sb-ink` olur.
- Toplam sayı başlığın yanında, satırın sonunda durur.
- Toplam sayının yazı boyutu `--sb-fs-lg`, kalınlığı `--sb-fw-strong`, rengi `--sb-ink` olur.
- Toplam sayı renkle uyarı vermez. Sayı her durumda aynı renkte yazar.
- Ekran okuyucu sayıyı cümleyle okur. Örneğin “7 açık engel” diye okur.
- Uzun başlık kelimeler arasından alt satıra iner. Kelime ortasından bölünmez.

### 1.5 “Tümünü gör” bağlantısı

- Bağlantı widget'ın en altında durur.
- Bağlantının metni “Tümünü gör” olur. Yazı boyutu `--sb-fs-sm`, rengi `--sb-link` olur.
- Bağlantının dokunma yüksekliği en az `--sb-hit` olur.
- Bağlantı engel raporunu o widget'ın süzgeciyle açar.
- Ekran okuyucu bağlantıyı widget adıyla okur. Örneğin “Altyapı engelleri, tümünü gör” diye okur.
- Widget boşsa bağlantı gösterilmez. Boş durum 4. bölümdedir.

### 1.6 360, 375 ve 390 CSS px genişlikte düzen

Bu üç genişlikte düzen 320 CSS px düzeniyle aynıdır.

- 360 CSS px genişlikte widget'lar alt alta durur. Satır metni daha az alt satıra iner.
- 375 CSS px genişlikte de düzen aynıdır.
- 390 CSS px genişlikte de düzen aynıdır.
- Bu genişliklerde yazı boyutu, boşluk ve satır sayısı değişmez.

### 1.7 “Altyapı engelleri” widget'ındaki alt başlıklar

Bu widget dört alt başlık gösterir: “ProPR”, “CI”, “Kota” ve “Repo erişimi”.

- Her alt başlık `h3` öğesidir. Yazı boyutu `--sb-fs-sm`, kalınlığı `--sb-fw-strong`, rengi `--sb-ink-2` olur.
- Her alt başlığın yanında o başlıktaki açık engel sayısı yazar.
- Dört alt başlık her zaman görünür. Alt başlık boş olsa da gizlenmez.
- Alt başlıkta engel yoksa altında “Açık engel yok.” yazar.
- Telefonda dört alt başlık alt alta durur.
- Satır sınırı widget'ın bütünü için geçerlidir. Telefonda toplam en çok 3 satır görünür.
- Satırlar widget'ın sırasıyla dağıtılır. Önce gelen engel önce yer alır.
- Bir alt başlığa satır kalmayabilir. O alt başlık yalnız sayısını gösterir.

## 2. Tablet ve masaüstü görünümü

### 2.1 Tablette iki sütun

Ekran genişliği 640 CSS px olunca widget'lar iki sütun olur.

- İki sütun eşit genişliktedir. Sütunlar arasındaki boşluk `--sb-space-5` olur.
- İlk dört widget ikişer ikişer dizilir.
- “Altyapı engelleri” widget'ı en altta durur ve iki sütunu kaplar.
- “Altyapı engelleri” içindeki dört alt başlık ikişer ikişer dizilir.
- Her widget en çok 5 engel satırı gösterir.
- Aynı sıradaki widget'lar eşit yükseklikte olur. “Tümünü gör” bağlantısı widget'ın dibinde durur.

### 2.2 Masaüstünde üç sütun

Ekran genişliği 1100 CSS px olunca widget'lar üç sütun olur.

- Üç sütun eşit genişliktedir. Sütunlar arasındaki boşluk `--sb-space-5` olur.
- İlk sırada ilk üç widget durur.
- İkinci sırada “Takımlar arası engeller” tek sütunu kaplar.
- İkinci sırada “Altyapı engelleri” kalan iki sütunu kaplar.
- “Altyapı engelleri” içindeki dört alt başlık ikişer ikişer dizilir.
- Her widget en çok 5 engel satırı gösterir.

### 2.3 Bütün genişliklerde değişmeyenler

- Satırın düzeni bütün genişliklerde aynıdır. Satır tabloya dönmez.
- Yazı boyutu dar ekranda küçülmez.
- Ekran cihaz adına bakmaz. Düzeni yalnız kullanılabilir genişlik belirler.
- Telefon yan çevrilince genişlik 640 CSS px sınırını geçebilir. O zaman iki sütun görünür.
- Yön değişince klavye odağı aynı satırda kalır.
- Ucun verdiği 4. ve 5. satır 640 CSS px altında gösterilmez. Ekran okuyucu da bu satırları okumaz.

## 3. Bir satırın düzeni

Her engel bir satırdır. Satırlar bir liste içinde durur. Liste `ul`, satır `li` öğesidir.

### 3.1 Satırdaki dört bilgi

Satır dört bilgiyi şu sırayla gösterir:

| Sıra | Bilgi | Ekranda nasıl yazar? |
| --- | --- | --- |
| 1 | Neden cümlesi | Sözlükteki cümle. Örneğin “ProPR bu depoya erişemiyor.” |
| 2 | Yaş | “26 saattir sürüyor.” ya da “3 gündür sürüyor.” |
| 3 | Bekleyen iş sayısı | “31 iş bekliyor.” |
| 4 | Sahip | “Sahibi: Team SAFe RTE.” |

- Neden cümlesi ilk satırda tek başına durur.
- Yaş ve bekleyen iş sayısı ikinci satırda yan yana durur.
- Sahip bilgisi sığarsa ikinci satırda kalır. Sığmazsa alt satıra iner.
- Bilgiler arasında nokta ya da çizgi işareti kullanılmaz. Bilgileri boşluk ayırır.
- Yan yana duran bilgilerin arası `--sb-space-3`, alt alta duranların arası `--sb-space-1` olur.

### 3.2 Yazı biçimi

| Parça | Yazı boyutu | Kalınlık | Renk |
| --- | --- | --- | --- |
| Neden cümlesi | `--sb-fs-md` | `--sb-fw-medium` | `--sb-ink` |
| Yaş | `--sb-fs-sm` | olağan | `--sb-ink-2` |
| Bekleyen iş sayısı | `--sb-fs-sm` | `--sb-fw-strong` | `--sb-ink` |
| Sahip | `--sb-fs-sm` | olağan | `--sb-ink-2` |

- Yazı tipi Outfit'tir.
- Okunan her metin en az 14 CSS px olur. En küçük boyut tokenı `--sb-fs-sm` tokenıdır.
- Sayılar eşit genişlikli rakamla yazar. Böylece sayılar alt alta hizalı durur.

### 3.3 Metin kuralları

- Kök neden kodu gösterilmez. Yalnız sözlükteki cümle yazar.
- Neden cümlesi kısaltılmaz ve üç noktayla kesilmez. Uzun cümle alt satıra iner.
- Metin kelimeler arasından alt satıra iner. Kelime ortasından bölünmez.
- Yaş metni rapordaki yaşla aynı birimi kullanır. Ekran yaşı yeniden hesaplamaz.
- Bekleyen iş sayısı, bekleyen aktif işlerin toplamıdır. Her iş bir kez sayılır.
- Durdurulmuş `backlog` işleri bu sayıya girmez. Bu işleri engel raporu ayrı gösterir.
- Bekleyen iş yoksa “Bekleyen iş yok.” yazar.

### 3.4 Sahibi olmayan engel

Engelin sahibi yoksa sahip bilgisinin yerine “Kimse üstlenmedi.” yazar.

- Bu bir uyarıdır. Uyarı metinle anlatılır, yalnız renkle anlatılmaz.
- Uyarı küçük bir ton kutusu içinde durur. Kutunun zemini `--sb-warn-bg`, yazısı `--sb-warn` olur.
- Kutunun köşe yuvarlaklığı `--sb-radius-pill`, yan iç boşluğu `--sb-space-2` olur.
- Kutunun kenarlığı ve kenar çizgisi yoktur.

### 3.5 Satıra dokunma

- Satırın tamamı tek bir bağlantıdır. Bağlantı `a` öğesidir.
- Kullanıcı satıra dokununca engel raporu o engelde açılır.
- Satırın dokunma yüksekliği en az `--sb-hit` olur.
- Satırın iç boşluğu üstte ve altta `--sb-space-2` olur.
- Satırın köşesi yuvarlak değildir. Bunun nedeni 6. bölümdeki odak çizgisidir.
- Fare satırın üstüne gelince satırın zemini `--sb-surface-2` olur.
- Kullanıcı satıra basınca satırın zemini `--sb-surface-3` olur.
- Fareyle üstüne gelme, hiçbir bilginin tek erişim yolu değildir.
- Ekran okuyucu dört bilgiyi yukarıdaki sırayla tek bağlantı olarak okur.

## 4. Boş widget görünümü

Widget'ta açık engel yoksa widget boştur. Boş widget gizlenmez.

- Başlık yerinde durur. Toplam sayı “0” yazar.
- Satırların yerinde şu cümle yazar: “Bu türde açık engel yok.”
- Cümlenin yazı boyutu `--sb-fs-sm`, rengi `--sb-muted` olur.
- Cümlenin üstündeki ve altındaki boşluk `--sb-space-4` olur.
- Cümle yeşil renkle ya da onay işaretiyle süslenmez. Düz metin yeter.
- “Tümünü gör” bağlantısı gösterilmez.
- Boş widget sütun düzenindeki yerini korur. Yanındaki widget'la eşit yükseklikte olur.

320 CSS px genişlikte boş widget şöyle görünür:

```text
Takımlar arası engeller           0

Bu türde açık engel yok.
```

## 5. Kaynak hatası görünümü

Kaynak, verinin okunduğu yerdir. Örneğin Paperclip ve GitHub birer kaynaktır.

Bir kaynak okunamazsa widget şu uyarıyı gösterir: “Veri eksik olabilir.”

### 5.1 Uyarının yeri ve görünümü

- Uyarı başlığın hemen altında, satırların üstünde durur.
- Uyarı bir ton kutusu içinde durur. Kutunun zemini `--sb-warn-bg`, yazısı `--sb-warn` olur.
- Kutunun köşe yuvarlaklığı `--sb-radius-inner` olur.
- Kutunun iç boşluğu üstte ve altta `--sb-space-3`, yanlarda `--sb-space-4` olur.
- Kutunun kenarlığı ve kenar çizgisi yoktur.
- Uyarının yazı boyutu `--sb-fs-sm` olur.
- Uyarı yalnız renkle anlatılmaz. Uyarının metni her zaman yazar.
- Uyarı kutusu `role="status"` taşır. Ekran okuyucu uyarıyı kullanıcının işini kesmeden okur.

### 5.2 Uyarıyla birlikte satırlar

- Okunabilen engeller varsa satırlar uyarının altında görünür.
- “Tümünü gör” bağlantısı yerinde durur.
- Toplam sayı okunabilen engellerin sayısını gösterir.
- Hiç engel okunamadıysa widget yalnız uyarıyı gösterir.
- Bu durumda “Bu türde açık engel yok.” cümlesi yazmaz. Çünkü veri eksiktir ve engel olabilir.
- Hiç engel okunamadıysa toplam sayı yazmaz. Ekran yanlış bir “0” göstermez.

320 CSS px genişlikte kaynak hatası şöyle görünür:

```text
Altyapı engelleri                 3

Veri eksik olabilir.

ProPR bu depoya erişemiyor.
26 saattir sürüyor.  31 iş bekliyor.
Sahibi: Team SAFe RTE.

Tümünü gör
```

### 5.3 Veri ilk kez yüklenirken

- Veri gelene kadar satırların yerinde boş ton blokları durur. Blokların rengi `--sb-surface-2` olur.
- Blokların köşe yuvarlaklığı `--sb-radius-inner` olur.
- Bloklar gerçek satırların yerini tutar. Veri gelince sayfa zıplamaz.
- Bloklar hareket etmez ve yanıp sönmez.
- Yükleme sırasında widget `aria-busy="true"` taşır.

## 6. Klavye odağı

Klavye odağı, klavyeyle gezen kullanıcının o an üstünde durduğu öğedir.

### 6.1 Odak nasıl görünür?

- Çevreleyen odak halkası kullanılmaz. Öğenin çevresine çerçeve çizilmez.
- Odaktaki satırın zemini `--sb-surface-2` olur.
- Odaktaki satırın alt kenarında düz bir çizgi görünür.
- Çizginin rengi `--sb-accent`, kalınlığı `--sb-focus-width` olur.
- Çizgi satırın içine çizilir. Çizgi satırın yüksekliğini değiştirmez.
- Çizginin değdiği köşeler yuvarlak değildir. Bu yüzden satırın köşesi düzdür.
- Satır widget'ın iç boşluğunun içinde durur. Çizgi widget'ın yuvarlak köşesine değmez.
- Odak yalnız zemin tonuyla anlatılmaz. Çizgi her zaman zemin tonuyla birlikte görünür.
- Çizgi ile satır zemini arasındaki renk farkı en az 3'e 1 olur.

### 6.2 “Tümünü gör” bağlantısında odak

- Odaktaki bağlantının metninin altı çizilir.
- Alt çizginin rengi `--sb-accent`, kalınlığı `--sb-focus-width` olur.
- Bağlantının çevresine çerçeve çizilmez.

### 6.3 Odak ne zaman görünür?

- Odak göstergesi başta kapalıdır.
- Kullanıcı Tab ya da Shift+Tab tuşuna basınca gösterge açılır.
- Kullanıcı fareyle ya da parmakla dokununca gösterge kapanır.
- Sayfada bu davranış zaten vardır. Widget'lar aynı davranışı kullanır ve yeni ayar eklemez.
- Odak ile fare üstünde durma aynı şey değildir. Çizgi yalnız klavye odağında görünür.

### 6.4 Klavyeyle gezinme sırası

1. Tab tuşu ilk widget'ın ilk satırına gider.
2. Tab tuşu sonraki satırlara sırayla gider.
3. Tab tuşu son satırdan sonra “Tümünü gör” bağlantısına gider.
4. Tab tuşu sonra sıradaki widget'ın ilk satırına gider.

- Başlık ve toplam sayı odak almaz.
- Boş widget'ta odak alacak öğe yoktur. Tab tuşu boş widget'ı geçer.
- Enter tuşu odaktaki satırın engelini raporda açar.
- Gezinme sırası ekrandaki sırayla aynıdır. Sütun düzeni bu sırayı değiştirmez.

### 6.5 Veri yenilenince odak

- Veri yenilenince odak aynı engelin satırında kalır.
- Bunun için her satır engelin sabit anahtarını `data-key` değeriyle taşır.
- Odaktaki engel listeden çıkarsa odak widget'ın “Tümünü gör” bağlantısına geçer.
- Widget boşaldıysa odak sıradaki widget'ın ilk satırına geçer.

### 6.6 Zorlanmış renk modu

Zorlanmış renk modu, işletim sisteminin renkleri kendi seçtiği yüksek karşıtlık modudur.

- Bu modda sayfanın var olan kuralı geçerlidir. Kural `forced-colors: active` sorgusuna bağlıdır.
- Widget'lar bu mod için yeni kural eklemez.
- Uyarı kutuları bu modda da metniyle anlaşılır.

## 7. Tasarım tokenları

Token, bir renge ya da ölçüye verilen addır. Kod değeri değil bu adı kullanır.

Bu belgede sabit renk ve sabit ölçü yazmaz. Bütün değerler aşağıdaki tokenlardan gelir.

### 7.1 Var olan tokenlar

Bu tokenlar `frontend/src/shell/tokens.css` dosyasında tanımlıdır. UX Developer bu tokenları aynen kullanır.

Kabuktaki bütün token adları `sb` ön ekini taşır. Örneğin vurgu rengi `--sb-accent` olur.

| Token | Ne için kullanılır? |
| --- | --- |
| `--sb-page` | Sayfanın zemini. |
| `--sb-surface` | Widget'ın zemini. |
| `--sb-surface-2` | Fare altındaki ve odaktaki satırın zemini. Yükleme blokları. |
| `--sb-surface-3` | Basılan satırın zemini. |
| `--sb-ink` | Başlık, toplam sayı, neden cümlesi ve bekleyen iş sayısı. |
| `--sb-ink-2` | Yaş, sahip ve alt başlık. |
| `--sb-muted` | Boş durum cümlesi. |
| `--sb-link` | “Tümünü gör” bağlantısı. |
| `--sb-accent` | Odak çizgisi. |
| `--sb-warn` | Uyarı yazısı. |
| `--sb-warn-bg` | Uyarı kutusunun zemini. |
| `--sb-space-1` | Alt alta duran satır bilgilerinin arası. |
| `--sb-space-2` | Satırlar arası boşluk. Satırın üst ve alt iç boşluğu. |
| `--sb-space-3` | Widget parçalarının arası. Yan yana duran bilgilerin arası. |
| `--sb-space-4` | Widget'ın iç boşluğu. Sayfanın yan boşluğu. |
| `--sb-space-5` | Widget'lar ve sütunlar arası boşluk. |
| `--sb-radius-card` | Widget'ın köşe yuvarlaklığı. |
| `--sb-radius-inner` | Kaynak uyarısı kutusunun ve yükleme bloklarının köşesi. |
| `--sb-radius-pill` | “Kimse üstlenmedi.” kutusunun köşesi. |
| `--sb-hit` | Satırın ve bağlantının en az dokunma yüksekliği. |
| `--sb-fs-sm` | Yaş, bekleyen iş sayısı, sahip, uyarı ve bağlantı yazısı. |
| `--sb-fs-md` | Neden cümlesi. |
| `--sb-fs-lg` | Başlık ve toplam sayı. |
| `--sb-dur` | Zemin tonu geçişinin süresi. |
| `--sb-ease` | Zemin tonu geçişinin eğrisi. |
| `--sb-focus-width` | Odak çizgisinin ve odak alt çizgisinin kalınlığı. |

Önceki sürüm odak kalınlığı için yeni bir token istiyordu. Kabukta bu iş için `--sb-focus-width` tokenı zaten var. Bu yüzden belge yeni bir odak tokenı istemez.

### 7.2 Yeni tokenlar

Bu iki token `frontend/src/shell/tokens.css` dosyasında henüz yoktur. UX Developer bu tokenları bu dosyanın `:root` listesine ekler.

| Token | Ne için kullanılır? | Başlangıç değeri nereden gelir? |
| --- | --- | --- |
| `--sb-fw-medium` | Neden cümlesinin yazı kalınlığı. | Kabuktaki bugünkü orta kalınlık. |
| `--sb-fw-strong` | Başlığın, sayıların ve alt başlığın yazı kalınlığı. | Kabuktaki bugünkü başlık kalınlığı. |

Kabukta yazı kalınlığı bugün sabit sayı olarak yazılıdır. Yeni tokenlar bu sabit sayıların yerini alır.

### 7.3 Token kuralları

- Widget'ın kodunda sabit renk, sabit boşluk ve sabit yazı boyutu yazmaz.
- Koyu tema aynı token adlarını kullanır. Widget koyu tema için ayrı kural yazmaz.
- Görünen düğme boyutu ile dokunma alanı ayrıdır. Dokunma alanını `--sb-hit` tokenı verir.
- Renk çiftleri WCAG 2.2 AA karşıtlık ölçüsünü tutar. UX Developer bunu iki temada ölçer.

## 8. Hareket

- Widget'larda tek hareket satır zemininin ton geçişidir.
- Geçişin süresi `--sb-dur`, eğrisi `--sb-ease` olur. Geçiş iki yönde de aynı süreyi kullanır.
- Kullanıcı az hareket isterse kabuk `--sb-dur` değerini sıfırlar. Bu kural `frontend/src/shell/tokens.css` dosyasında vardır.
- Odak çizgisi geçişsiz, hemen görünür.
- Veri yenilenince satırlar kayarak yer değiştirmez. Yeni sıra hemen görünür.
- Sayı değişince sayı sayarak artmaz. Yeni sayı hemen yazar.

## 9. Denenecek ekranlar

Team B QA bu ekranları sahte veriyle dener. Canlı veri kullanılmaz.

| Genişlik | Beklenen düzen |
| --- | --- |
| 320 CSS px | Tek sütun, en çok 3 satır. |
| 360 CSS px | Tek sütun, en çok 3 satır. |
| 375 CSS px | Tek sütun, en çok 3 satır. |
| 390 CSS px | Tek sütun, en çok 3 satır. |
| 639 CSS px | Tek sütun, en çok 3 satır. |
| 640 CSS px | İki sütun, en çok 5 satır. |
| 1099 CSS px | İki sütun, en çok 5 satır. |
| 1100 CSS px | Üç sütun, en çok 5 satır. |

Her genişlikte şu dört durum denenir:

1. Dolu widget.
2. Boş widget.
3. Kaynak hatası ve okunabilen satırlar.
4. Kaynak hatası ve hiç satır yok.

Denemede uzun neden cümlesi ve uzun sahip adı da kullanılır.

## 10. Bu belgede verilen tasarım kararları

Kaynak tasarım şu dört konuyu açık bırakmıştı. Bu belge dört konuda karar verdi.

1. İki sütun 640 CSS px genişlikte, üç sütun 1100 CSS px genişlikte başlar. Sayfa bu iki sınırı zaten kullanıyor.
2. “Altyapı engelleri” widget'ı geniş ekranda iki sütunu kaplar. Çünkü dört alt başlık taşır.
3. Satır sınırı “Altyapı engelleri” widget'ının bütünü için geçerlidir. Alt başlıklar her zaman görünür.
4. Hiç engel okunamadıysa widget boş durum cümlesini ve “0” sayısını göstermez.

Team B PO bu kararları değiştirebilir.
