# Kapsamlı engel raporunun ekran tasarımı

Bu belgeyi Team B UX Designer 29 Kasım 2026 Pazar günü yazdı.

Belge AJA-2293 işinin çıktısıdır. Belge AJA-2145 tasarım belgesinin 3.2, 3.3 ve 3.4 bölümünü ekrana çevirir.

Bu belgeyi Team B UX Developer okur. UX Developer ekranı bu belgeye göre kodlar.

## Bu belgede ne var?

Engel, bir işin ilerlemesini durduran şeydir. Kök engel, zincirin en altındaki asıl engeldir.

Engel raporu bütün açık engelleri tek ekranda gösterir. Raporun adresi `/blockers` olur.

Rapor yukarıdan aşağıya dört parçadan oluşur:

1. Başlık ve toplam sayı.
2. Ortak kabuğun süzgeç çubuğu. Bu çubuk bu belgede çizilmez.
3. Sıralama seçimi ve indirme bağlantıları.
4. Engeller. Telefonda liste, geniş ekranda tablo olur.

Listeyi `GET /api/blockers` ucu verir. Satır ayrıntısını `GET /api/blockers/{blocker_id}` ucu verir.

Ekran sayıları kendisi hesaplamaz. Ekran yaşı, basamağı ve aşamayı da kendisi hesaplamaz.

Bu belge Türkçe ekran yazılarını verir. Yazı tipi Outfit'tir. Okunan her metin en az 14 CSS px olur.

## 1. Telefon görünümü

Tasarım önce 320 CSS px genişliğe göre kurulur. 320 CSS px en dar telefon ekranıdır.

### 1.1 320 CSS px genişlikte düzen

- Her engel bir liste öğesidir. Tablo kullanılmaz.
- Liste `ul`, her engel `li` öğesidir.
- Engeller alt alta durur. Her satırda tek engel vardır.
- Sayfa yana doğru taşmaz. Yatay kaydırmalı kart dizisi kullanılmaz.
- Sayfanın yan boşluğu `--sb-space-4` olur.
- İki engel arasındaki boşluk `--sb-space-3` olur.

### 1.2 Raporun başı

- Başlık “Engel raporu” olur. Başlık `h1` öğesidir.
- Başlığın yazı boyutu `--sb-fs-xl`, kalınlığı `--sb-fw-strong`, rengi `--sb-ink` olur.
- Başlığın altında toplam cümlesi yazar. Örneğin “41 açık engel, 7 ortak kök.”
- Toplam cümlesinin yazı boyutu `--sb-fs-sm`, rengi `--sb-ink-2` olur.
- Toplam cümlesi renkle uyarı vermez.
- Başlık ile süzgeç çubuğu arasındaki boşluk `--sb-space-4` olur.

### 1.3 Sıralama seçimi

Kullanıcı engelleri üç sıradan biriyle dizer.

| Seçenek | Sıra |
| --- | --- |
| “Bekleyen iş” | Çok iş bekleten üstte. Bu sıra varsayılandır. |
| “Yaş” | Yaşı büyük olan üstte. |
| “Basamak” | Basamağı yüksek olan üstte. |

- Seçimin üstünde “Sırala” yazar. Bu yazı seçimin adıdır.
- Üç seçenek yan yana durur. Seçim bir `radiogroup` öğesidir.
- İşletim sisteminin açılır menüsü kullanılmaz.
- Her seçeneğin dokunma yüksekliği en az `--sb-hit` olur.
- Seçili seçeneğin zemini `--sb-surface-3`, kalınlığı `--sb-fw-strong` olur.
- Seçili seçenek yalnız renkle anlatılmaz. Seçili seçenek `aria-checked="true"` taşır.
- Seçeneklerin köşesi düzdür. Bunun nedeni 8. bölümdeki odak çizgisidir.
- Seçilen sıra adres satırına yazılır. Bağlantıyı açan kişi aynı sırayı görür.
- Varsayılan sıranın kuralı Oracle tanımının 6. bölümündedir. Sırayı uç verir.

### 1.4 İndirme bağlantıları

- Sıralama seçiminin altında iki bağlantı durur: “CSV indir” ve “Markdown indir”.
- Bağlantıların yazı boyutu `--sb-fs-sm`, rengi `--sb-link` olur.
- Bağlantıların dokunma yüksekliği en az `--sb-hit` olur.
- Bağlantılar ekrandaki süzgeçle aynı raporu indirir.
- İndirmeyi `reports` modülü yapar. Modül hazır değilse bağlantılar gösterilmez.

### 1.5 Bir liste öğesinin parçaları

Bir liste öğesi yukarıdan aşağıya beş parçadan oluşur:

1. Kök engelin adı.
2. Neden cümlesi.
3. Sekiz alan. Her alanın adı üstte, değeri altta yazar.
4. “Ayrıntıyı göster” düğmesi.
5. Ortak kökse alt kök düğmesi. Bu düğme 4. bölümdedir.

320 CSS px genişlikte bir liste öğesi şöyle görünür:

```text
ProPR: metafrappe/backend
deposuna erişim yok

ProPR bu depoya erişemiyor.

Sahibi
Team SAFe RTE

Yaşı
26 saat

Bekleyen iş
12 doğrudan, 19 dolaylı
33 ertelenmiş iş

Eskalasyon basamağı
2. basamak. 3. basamak 18:00'de.

Sınıfı
altyapı
Ayrıca: karar, takımlar arası

Aşaması
Eskale edildi

Tekrar
Bu engel 30 gün içinde 3. kez
açıldı.

Kaynak uyarısı
Uyarı yok.

Ayrıntıyı göster
25 alt kökü göster
```

Bu çizim yalnız sırayı gösterir. Ölçüler 9. bölümdeki tokenlardan gelir.

### 1.6 Liste öğesinin yüzeyi

- Liste öğesi tek bir yüzey tonudur. Yüzeyin rengi `--sb-surface` olur. Sayfanın rengi `--sb-page` olur.
- Liste öğesinin çevresinde kenarlık yoktur. Liste öğesinde gölge de yoktur.
- Liste öğesinin köşe yuvarlaklığı `--sb-radius-card` olur.
- Liste öğesinin iç boşluğu `--sb-space-4` olur.
- Liste öğesinin kenarına renkli vurgu çizgisi konmaz.
- Alanlar arasında ayırıcı çizgi yoktur. Alanları `--sb-space-3` boşluk ayırır.
- Alanın adı ile değeri arasındaki boşluk `--sb-space-1` olur.

### 1.7 Alanların listesi

- Sekiz alan bir tanım listesidir. Liste `dl`, alan adı `dt`, değer `dd` öğesidir.
- Alan adının yazı boyutu `--sb-fs-sm`, rengi `--sb-ink-2` olur.
- Değerin yazı boyutu `--sb-fs-md`, rengi `--sb-ink` olur.
- Alan adı her zaman yazar. Değer alan adı olmadan gösterilmez.
- On alan her zaman görünür. Boş alan gizlenmez.
- Uzun değer kelimeler arasından alt satıra iner. Değer üç noktayla kesilmez.

### 1.8 360, 375 ve 390 CSS px genişlikte düzen

Bu üç genişlikte düzen 320 CSS px düzeniyle aynıdır.

- 360 CSS px genişlikte her engel bir liste öğesidir. Değerler daha az alt satıra iner.
- 375 CSS px genişlikte de düzen aynıdır.
- 390 CSS px genişlikte de düzen aynıdır.
- Bu genişliklerde yazı boyutu, boşluk ve alan sırası değişmez.

### 1.9 Yan çevrilmiş telefon

- Telefon yan çevrilince genişlik artar, yükseklik azalır.
- Yan çevrilmiş telefonda rapor liste olarak kalır. Tabloya dönmez.
- Bunun kuralı 2.1 bölümündedir.
- Yön değişince açık ayrıntı açık kalır. Klavye odağı aynı öğede kalır.

## 2. Tablet ve masaüstü görünümü

### 2.1 Tablo ne zaman görünür?

Rapor iki koşul birlikte tutunca tablo olur:

1. Kullanılabilir genişlik en az 768 CSS px olur.
2. Kullanılabilir yükseklik en az 480 CSS px olur.

- İki koşuldan biri tutmazsa rapor liste olarak kalır.
- Ekran cihaz adına bakmaz. Düzeni yalnız kullanılabilir alan belirler.
- Liste ile tablo aynı veriyi gösterir. Ekran ikisini birlikte indirmez ve gizlemez.

### 2.2 Tablonun kutusu

- Rapor tablodur. Tablo `table` öğesidir.
- Tablo kendi kutusunda yatay kayar. Sayfa yatay taşmaz.
- Kutu, sayfanın kullanılabilir genişliğini kaplar.
- Kutunun köşesi düzdür. Bunun nedeni 8. bölümdeki odak çizgisidir.
- Kutunun çevresinde kenarlık ve gölge yoktur.
- Kutunun zemini `--sb-page` olur.
- Tablonun on sütunu vardır. Sütunların sırası 3. bölümdeki sıradır.
- Tablo sütunları sıkıştırmaz. Sütunlar sığmazsa kutu yana kayar.
- Dar ekranda yazı küçülmez.
- Tablonun görünmeyen bir başlığı vardır. Başlık `caption` öğesidir ve “Engel raporu” yazar.

### 2.3 Yapışkan ilk sütun

- İlk sütun yapışkandır. İlk sütun “Kök engel” sütunudur.
- Kullanıcı tabloyu yana kaydırınca ilk sütun yerinde durur.
- İlk sütunun hücreleri satır başlığıdır. Hücre `th` öğesidir ve `scope="row"` taşır.
- Yapışkan hücrenin zemini saydam değildir. Zemin, satırın zeminiyle aynı tondur.
- Tablo yana kayınca ilk sütunun sağ kenarında düz bir ayırıcı çizgi görünür.
- Çizginin rengi `--sb-ring`, kalınlığı `--sb-line-w` olur.
- Tablo en baştayken bu çizgi görünmez.
- Bu çizgi süs değildir. Çizgi, kayan sütunların nerede başladığını gösterir.
- Çizginin değdiği hücrenin köşesi düzdür.
- Başlık satırı yukarıya yapışmaz. Yalnız ilk sütun yapışır.

### 2.4 Başlık satırı

- Her sütunun başlığı `th` öğesidir ve `scope="col"` taşır.
- Başlığın yazı boyutu `--sb-fs-sm`, kalınlığı `--sb-fw-medium`, rengi `--sb-ink-2` olur.
- Başlık satırının zemini `--sb-page` olur.
- Başlık hücresinin iç boşluğu `--sb-space-3` olur.
- Üç başlık sıralama düğmesidir: “Yaşı”, “Bekleyen iş” ve “Eskalasyon basamağı”.
- Sıralama düğmesinin dokunma yüksekliği en az `--sb-hit` olur.
- Seçili sıranın başlığı `aria-sort` değeri taşır.
- Seçili sıranın başlığında “azalan sıra” yazısı ekran okuyucuya okunur.
- Seçili sıranın başlığının kalınlığı `--sb-fw-strong`, rengi `--sb-ink` olur.
- Tabloda 1.3 bölümündeki sıralama seçimi gösterilmez. Sırayı başlıklar değiştirir.

### 2.5 Tablonun satırları

- Satırlar kart ve kenarlık yığını olmaz. Ayrımı boşluk ve yüzey tonu yapar.
- Satırın zemini `--sb-surface` olur.
- İki satır arasında `--sb-space-1` boşluk kalır. Bu boşlukta `--sb-page` tonu görünür.
- Satırlar arasında ayırıcı çizgi yoktur. Sütunlar arasında da çizgi yoktur.
- Hücrenin iç boşluğu `--sb-space-3` olur.
- Hücredeki metin üste hizalanır.
- Hücredeki yazının boyutu `--sb-fs-sm` olur. Kök engelin adı `--sb-fs-md` olur.
- Satırın köşesi düzdür.
- Fare satırın üstüne gelince satırın zemini `--sb-surface-2` olur.
- Fareyle üstüne gelme, hiçbir bilginin tek erişim yolu değildir.
- Sayılar eşit genişlikli rakamla yazar. Böylece sayılar alt alta hizalı durur.

### 2.6 Masaüstünde düzen

- Masaüstünde de rapor aynı tablodur. Sütun sırası değişmez.
- On sütunun en küçük genişliklerinin toplamı çoğu ekrandan geniştir.
- Bu yüzden tablo 1280 CSS px genişlikte de kendi kutusunda yana kayar.
- Ekran yeterince genişse tablo kaymaz. Kalan alanı “Nedeni” ve “Kaynak uyarısı” sütunları paylaşır.
- Bu kural 7. bölümdedir.

## 3. Satırdaki on alan

Her engel on alan gösterir. Alanların sırası listede ve tabloda aynıdır.

### 3.1 On alan ve ekran yazıları

| Sıra | Alan | Ekranda nasıl yazar? |
| --- | --- | --- |
| 1 | Kök engel | Kökün adı. Örneğin “ProPR: metafrappe/backend deposuna erişim yok”. |
| 2 | Sahibi | Ajan adı, rol ya da insan. Örneğin “Team SAFe RTE”. Sahip yoksa “Kimse üstlenmedi.” |
| 3 | Yaşı | “26 saat” ya da “3 gün”. |
| 4 | Bekleyen iş | “12 doğrudan, 19 dolaylı”. Alt satırda “33 ertelenmiş iş”. |
| 5 | Eskalasyon basamağı | “2. basamak. 3. basamak 18:00'de.” |
| 6 | Nedeni | Sözlükteki cümle. Örneğin “ProPR bu depoya erişemiyor.” |
| 7 | Sınıfı | Birincil sınıf. Örneğin “altyapı”. Alt satırda “Ayrıca: karar, takımlar arası”. |
| 8 | Aşaması | Son aşama. Örneğin “Eskale edildi”. |
| 9 | Tekrar | “Bu engel 30 gün içinde 3. kez açıldı.” |
| 10 | Kaynak uyarısı | Örneğin “Kök, Paperclip özetinden farklı.” |

Listede 1. ve 6. alan öğenin başında durur. Kalan sekiz alan tanım listesinde durur.

### 3.2 Kök engel

- Kök engelin adı satırın en belirgin yazısıdır.
- Adın yazı boyutu `--sb-fs-md`, kalınlığı `--sb-fw-strong` olur.
- İş düzeyi kökün adı bir bağlantıdır. Bağlantı kökün Paperclip işini açar.
- İş düzeyi kök şöyle yazar: “AJA-1978 ProPR kurulum kararı”.
- Bağlantının rengi `--sb-link` olur. Bağlantı aynı sekmede açılır.
- Ortak kökün adı düz yazıdır. Rengi `--sb-ink` olur.
- Ortak kök şöyle yazar: “ProPR: metafrappe/backend deposuna erişim yok”.
- Ortak kökün kaynak bağlantıları satır ayrıntısındaki düğmelerdedir.
- Uzun ad kelimeler arasından alt satıra iner. Ad kısaltılmaz.

### 3.3 Sahibi

- Sahip ajansa ajanın adı yazar. Örneğin “Team B UX Developer”.
- Sahip rolse rolün adı yazar. Örneğin “Team SAFe RTE”.
- Sahip insansa “İnsan” yazar. Kişinin adı ve e-posta adresi yazmaz.
- Sahip yoksa “Kimse üstlenmedi.” yazar.
- “Kimse üstlenmedi.” bir uyarıdır. Uyarı metinle anlatılır, yalnız renkle anlatılmaz.
- Uyarı küçük bir ton kutusu içinde durur. Kutunun zemini `--sb-warn-bg`, yazısı `--sb-warn` olur.
- Kutunun köşe yuvarlaklığı `--sb-radius-pill`, yan iç boşluğu `--sb-space-2` olur.
- Kutunun kenarlığı ve kenar çizgisi yoktur.

### 3.4 Yaşı

- Yaş, engelin kesintisiz sürdüğü süredir.
- Yaş şöyle yazar: “26 saat” ya da “3 gün”.
- Birimi uç verir. Ekran yaşı yeniden hesaplamaz.
- Yaş, widget'taki yaşla aynı sayıyı gösterir.
- Yaş renkle uyarı vermez. Uyarıyı 5. alandaki basamak verir.

### 3.5 Bekleyen iş

- İlk satırda “12 doğrudan, 19 dolaylı” yazar.
- Doğrudan bekleyen iş, kök engele bir adım uzaktaki iştir.
- Dolaylı bekleyen iş, kök engele başka bir iş üzerinden bağlı iştir.
- Her iş bir kez sayılır. Kök engelin kendisi sayılmaz.
- Ertelenmiş işler bu iki sayıya girmez. Ertelenmiş iş, `backlog` durumundaki iştir.
- Ertelenmiş iş varsa alt satırda sayısı yazar. Örneğin “33 ertelenmiş iş”.
- Ertelenmiş iş yoksa alt satır yazmaz.
- Bekleyen iş yoksa “Bekleyen iş yok.” yazar.
- İlk satırın rengi `--sb-ink`, alt satırın rengi `--sb-ink-2` olur.
- Ekran okuyucu sayıları cümleyle okur. Örneğin “12 iş doğrudan bekliyor, 19 iş dolaylı bekliyor” diye okur.
- Kullanıcı “`backlog` işlerini sayıya kat” süzgecini açabilir.
- Süzgeç açıkken ertelenmiş işler iki sayıya girer. Alt satır “33 ertelenmiş iş sayıya katıldı.” yazar.

### 3.6 Eskalasyon basamağı

Eskalasyon, çözülmeyen engelin bir üst kişiye bildirilmesidir. Dört basamak vardır.

| Durum | Ekran yazısı |
| --- | --- |
| Basamağa ulaşıldı ve sonraki basamak bugün | “2. basamak. 3. basamak 18:00'de.” |
| Basamağa ulaşıldı ve sonraki basamak başka gün | “2. basamak. 3. basamak 30 Kasım 2026 Pazartesi günü 18:00'de.” |
| Henüz basamağa ulaşılmadı | “Basamak yok. 1. basamak 14:30'da.” |
| Son basamağa ulaşıldı | “4. basamak. Bu son basamaktır.” |

- Basamağı ve sonraki saati uç verir. Ekran saati hesaplamaz.
- Tarih gün, ay adı, yıl ve gün adıyla yazar.
- Basamak renkle anlatılmaz. Basamağın sayısı her zaman yazar.

### 3.7 Nedeni

- Neden, sözlükteki cümledir. Örneğin “ProPR bu depoya erişemiyor.”
- Kök neden kodu satırda gösterilmez.
- Neden cümlesi kısaltılmaz ve üç noktayla kesilmez. Uzun cümle alt satıra iner.
- Listede neden cümlesi kök engelin adının hemen altında durur.
- Listede cümlenin yazı boyutu `--sb-fs-md`, rengi `--sb-ink` olur.

### 3.8 Sınıfı

- Her engelin tek bir birincil sınıfı vardır. Sınıf ilk satırda yazar.
- Sekiz sınıf vardır: “karar”, “altyapı”, “kota”, “test”, “bağımlılık”, “belirsiz tanım”, “kapasite” ve “süreç”.
- İkincil etiket varsa alt satırda yazar. Örneğin “Ayrıca: karar, takımlar arası”.
- İkincil etiket yoksa alt satır yazmaz.
- Sınıflar renkli rozetle gösterilmez. Sınıf düz metindir.
- İlk satırın rengi `--sb-ink`, alt satırın rengi `--sb-ink-2` olur.

### 3.9 Aşaması

- Aşama, engelin yaşam döngüsündeki yeridir.
- Beş aşama vardır: “Açıldı”, “Sahiplendi”, “Eskale edildi”, “Çözüldü” ve “Doğrulandı”.
- Satır son aşamayı gösterir. Son aşama, zamanı en yeni olan aşamadır.
- Bütün aşamalar satır ayrıntısındaki aşama geçmişinde görünür.
- Aşama renkle anlatılmaz. Aşamanın adı her zaman yazar.

### 3.10 Tekrar

- Engel yeniden açıldıysa şu cümle yazar: “Bu engel 30 gün içinde 3. kez açıldı.”
- Gün sayısını ve açılış sayısını uç verir. Ekran “30” sayısını kendisi yazmaz.
- Engel ilk kez açıldıysa “İlk kez açıldı.” yazar. Bu yazının rengi `--sb-ink-2` olur.
- Tekrar cümlesinin rengi `--sb-ink` olur.

### 3.11 Kaynak uyarısı

Kaynak, verinin okunduğu yerdir. Örneğin Paperclip ve GitHub birer kaynaktır.

Kaynak uyarısı, bu engelin verisinde görülen bir tutarsızlığı anlatır.

| Durum | Ekran yazısı |
| --- | --- |
| Pano ile Paperclip farklı kök buldu | “Kök, Paperclip özetinden farklı.” |
| Sorun çözüldü ama kart açık kaldı | “Kart hâlâ açık. Sorun çözüldüyse kartı kapatın.” |
| Engel doğrulandı ama kök nedeni bilinmiyor | “Kök neden kaydı eksik.” |
| ProPR kurulumu okunamadı | “ProPR kurulumu doğrulanamadı.” |
| Uyarı yok | “Uyarı yok.” |

- Uyarının metnini uç verir. Ekran yeni uyarı metni uydurmaz.
- Uyarı bir ton kutusu içinde durur. Kutunun zemini `--sb-warn-bg`, yazısı `--sb-warn` olur.
- Kutunun köşe yuvarlaklığı `--sb-radius-inner`, iç boşluğu `--sb-space-2` olur.
- Kutunun kenarlığı ve kenar çizgisi yoktur.
- Uyarı yalnız renkle anlatılmaz. Uyarının metni her zaman yazar.
- Birden çok uyarı varsa uyarılar alt alta yazar.
- “Uyarı yok.” yazısı kutu içinde durmaz. Bu yazının rengi `--sb-ink-2` olur.

## 4. Ortak köke göre gruplama

Ortak kök, birden çok iş kökünün takıldığı aynı dış nedendir. Örneğin ProPR sorunu bir ortak köktür.

Alt kök, bir ortak köke bağlı iş köküdür.

### 4.1 Varsayılan görünüm

- Rapor açılınca engeller ortak köke göre gruplanır.
- Ortak kök tek satırdır. Alt kökler başta kapalıdır.
- Ortak köke bağlı olmayan iş kökü kendi satırında durur.
- Ortak kök satırı on alanı ortak kökün kendi değerleriyle gösterir.
- Ortak kökün bekleyen iş sayısı bütün alt köklerin işlerini kapsar.
- Kullanıcı “Yalnız ortak kökler” süzgecini açabilir. O zaman bağımsız iş kökleri görünmez.

### 4.2 Alt kök düğmesi

- Ortak kök satırında bir alt kök düğmesi vardır.
- Kapalıyken düğme “25 alt kökü göster” yazar.
- Açıkken düğme “25 alt kökü gizle” yazar.
- Sayı, o ortak köke bağlı alt köklerin sayısıdır.
- Düğme `button` öğesidir. Düğme `aria-expanded` ve `aria-controls` taşır.
- Düğmenin yazı boyutu `--sb-fs-sm`, rengi `--sb-link` olur.
- Düğmenin dokunma yüksekliği en az `--sb-hit` olur.
- Düğmenin köşesi düzdür.
- Listede düğme “Ayrıntıyı göster” düğmesinin altında durur.
- Tabloda düğme ilk sütunda, kökün adının altında durur.
- Bağımsız iş kökünde alt kök düğmesi yoktur.

### 4.3 Alt kökler listede nasıl görünür?

- Kullanıcı düğmeye basınca alt kökler ortak kökün liste öğesinin içinde açılır.
- Alt kökler iç içe bir listedir. Liste `ul` öğesidir.
- Her alt kök, aynı on alanı gösteren bir liste öğesidir.
- Alt kökün zemini `--sb-surface-2` olur. Köşe yuvarlaklığı `--sb-radius-inner` olur.
- Alt kökün iç boşluğu `--sb-space-3` olur. İki alt kök arasındaki boşluk `--sb-space-2` olur.
- Alt kökün kenarlığı ve kenar çizgisi yoktur.
- Alt köklerin üstünde “25 alt kök” yazar. Bu yazı `h3` öğesidir.

### 4.4 Alt kökler tabloda nasıl görünür?

- Kullanıcı düğmeye basınca alt kökler ortak kök satırının hemen altında açılır.
- Her alt kök bir tablo satırıdır. Satır aynı on sütunu doldurur.
- Alt kök satırının zemini `--sb-surface-2` olur.
- Alt kök satırının ilk hücresi içeriden başlar. İç boşluğu `--sb-space-5` olur.
- Fare alt kök satırının üstüne gelince satırın zemini `--sb-surface-3` olur.
- Ekran okuyucu alt kök satırını ortak kökün adıyla okur.

### 4.5 Açma ve kapama kuralları

- Alt kökler yalnız kullanıcı isteyince açılır.
- Kullanıcı birden çok ortak kökü aynı anda açık tutabilir.
- Veri yenilenince açık ortak kökler açık kalır.
- Açık ortak kökler adres satırına yazılmaz.
- Bağlantı belirli bir engeli gösterebilir. O engel bir alt kökse ortak kökü açık gelir.
- Sıralama ortak kökleri ve bağımsız kökleri birlikte dizer.
- Alt kökler ortak kökün içinde aynı sırayla dizilir.

## 5. Satır ayrıntısı

Satır ayrıntısı, tek bir engelin bütün bilgisini gösteren açılır bölümdür.

### 5.1 Ayrıntı nasıl açılır?

- Her satırda “Ayrıntıyı göster” düğmesi vardır.
- Açıkken düğme “Ayrıntıyı gizle” yazar.
- Düğme `button` öğesidir. Düğme `aria-expanded` ve `aria-controls` taşır.
- Düğmenin yazı boyutu `--sb-fs-sm`, rengi `--sb-link` olur.
- Düğmenin dokunma yüksekliği en az `--sb-hit` olur. Düğmenin köşesi düzdür.
- Kullanıcı satırın boş yerine dokununca da ayrıntı açılır.
- Satırdaki bağlantıya ya da başka düğmeye dokunmak ayrıntıyı açmaz.
- Ekran okuyucu düğmeyi kökün adıyla okur. Örneğin “AJA-1978, ayrıntıyı göster” diye okur.
- Ortak kök satırında iki düğme vardır. Üstte “Ayrıntıyı göster”, altta alt kök düğmesi durur.
- Alt kök satırının da kendi “Ayrıntıyı göster” düğmesi vardır.

### 5.2 Ayrıntının yeri

- Listede ayrıntı, liste öğesinin içinde düğmenin altında açılır.
- Tabloda ayrıntı, satırın hemen altında açılır.
- Tabloda ayrıntı, tablo kutusunun görünen genişliğini kaplar.
- Kullanıcı tabloyu yana kaydırınca ayrıntı yerinde durur. Ayrıntı yana kaymaz.
- Ayrıntının zemini `--sb-surface-2` olur. İç boşluğu `--sb-space-4` olur.
- Ayrıntının köşesi tabloda düzdür. Listede köşe yuvarlaklığı `--sb-radius-inner` olur.
- Ayrıntının kenarlığı ve kenar çizgisi yoktur.
- Ayrıntı dört parçadan oluşur. Parçalar arasındaki boşluk `--sb-space-5` olur.
- Her parçanın başlığı `h3` öğesidir.
- Parça başlığının yazı boyutu `--sb-fs-md`, kalınlığı `--sb-fw-strong`, rengi `--sb-ink` olur.
- Telefonda dört parça alt alta durur.
- Tabloda dört parça iki sütunda durur. İlk üç parça solda, düğmeler sağda durur.
- Ayrıntı açılınca odak “Ayrıntıyı gizle” düğmesinde kalır.

### 5.3 Bekleyen işler

Bu parça, bu engel yüzünden bekleyen işleri gösterir.

- Parçanın başlığı “Bekleyen işler” olur.
- Liste ikiye ayrılır. Her yarının kendi alt başlığı vardır.
- İlk alt başlık “Doğrudan bekleyen işler (12)” yazar.
- İkinci alt başlık “Dolaylı bekleyen işler (19)” yazar.
- Ertelenmiş iş varsa üçüncü alt başlık “Ertelenmiş işler (33)” yazar.
- Alt başlığın yazı boyutu `--sb-fs-sm`, kalınlığı `--sb-fw-strong`, rengi `--sb-ink-2` olur.
- Her iş bir liste öğesidir. Öğe işin numarasını ve adını yazar.
- Örneğin “AJA-2297 Engel raporu ekranı” yazar.
- İşin numarası bir bağlantıdır. Bağlantı işi Paperclip'te açar.
- İşin yazı boyutu `--sb-fs-sm` olur. İki iş arasındaki boşluk `--sb-space-2` olur.
- Bir yarıda iş yoksa o yarının altında “İş yok.” yazar.
- Bir yarıda 10 işten çok iş olabilir. O zaman ilk 10 iş görünür.
- Kalan işler için “Tümünü göster (19)” düğmesi görünür.
- Düğmeye basınca o yarının bütün işleri görünür.

### 5.4 Aşama geçmişi

Bu parça, engelin geçtiği aşamaları zaman sırasıyla gösterir.

- Parçanın başlığı “Aşama geçmişi” olur.
- Geçmiş sıralı bir listedir. Liste `ol` öğesidir.
- En eski aşama üstte, en yeni aşama altta durur.
- Her satır üç bilgi yazar: aşamanın adı, saati ve yapanı.
- Saat gün, ay adı, yıl ve gün adıyla yazar.
- Aşamanın adı `--sb-fw-strong`, rengi `--sb-ink` olur. Saat ve yapan `--sb-ink-2` olur.
- Satırın yazı boyutu `--sb-fs-sm` olur. İki satır arasındaki boşluk `--sb-space-3` olur.
- Aşamalar arasında bağlayan dikey çizgi çizilmez.

Örnek geçmiş şöyledir:

```text
1. Açıldı
   28 Kasım 2026 Cumartesi, 14:05
   Kural açtı.

2. Sahiplendi
   28 Kasım 2026 Cumartesi, 15:20
   Team SAFe RTE

3. Eskale edildi, 2. basamak
   29 Kasım 2026 Pazar, 14:05
   Sistem
```

- Engel yeniden “Açıldı” aşamasına dönebilir. Bu dönüş geçmişte ayrı bir satırdır.
- Bu satır “Yeniden açıldı” yazar.
- Engelin eski dönemleri varsa geçmişin altında “Önceki dönemler (2)” düğmesi görünür.

### 5.5 Kök neden kaydı

Bu parça, engelin nedenini ve nedeni kimin yazdığını gösterir.

- Parçanın başlığı “Kök neden kaydı” olur.
- İlk satırda sözlükteki neden cümlesi yazar.
- İkinci satırda nedenin kaynağı yazar.
- Nedeni kural verdiyse “Bu nedeni kural verdi.” yazar.
- Nedeni insan yazdıysa “Bu nedeni bir insan kaydetti.” yazar.
- İnsan nedeni değiştirdiyse üçüncü satır kuralın nedenini yazar.
- Örneğin “Kuralın verdiği neden: CI denetimi kırmızı kaldı.” yazar.
- Dördüncü satırda kök neden kodu yazar. Örneğin “Kod: `gate.missing_propr_workflow`”.
- Kod yalnız bu parçada görünür. Satırda görünmez.
- Kodun yazı boyutu `--sb-fs-sm`, rengi `--sb-ink-2` olur. Kod sabit genişlikli yazı tipiyle yazar.
- Neden bilinmiyorsa “Kök neden kaydı eksik.” uyarısı yazar.
- Uyarı kutusunun zemini `--sb-warn-bg`, yazısı `--sb-warn` olur. Köşe yuvarlaklığı `--sb-radius-inner` olur.

### 5.6 Düğmeler

Bu parça, kullanıcının bu engel için yapabileceği işleri gösterir.

- Parçanın başlığı “Düğmeler” olur.
- Düğmelerin listesi AJA-2145 tasarım belgesinin 4.2 bölümündedir.
- Düğmelerin sırası o bölümdeki tablonun sırasıdır.
- Ekran bir düğmeyi yalnız geçerliyse gösterir. Geçerli düğmeleri uç verir.
- Telefonda düğmeler alt alta durur. Her düğme satırın tamamını kaplar.
- Tabloda düğmeler alt alta, sağ sütunda durur.
- İki düğme arasındaki boşluk `--sb-space-2` olur.
- Düğmenin dokunma yüksekliği en az `--sb-hit` olur.
- Bu belge düğmelerin yalnız yerini verir.
- Düğmelerin görünümü ve dört durumu `docs/design/engel-eylemleri.md` dosyasındadır.
- O dosyayı AJA-2311 işi yazar.

### 5.7 Ayrıntı yüklenirken

- Ayrıntı ayrı bir uçtan gelir. Veri gelene kadar ayrıntıda “Ayrıntı yükleniyor.” yazar.
- Yükleme sırasında ayrıntı `aria-busy="true"` taşır.
- Ayrıntı okunamazsa “Ayrıntı okunamadı.” yazar.
- Bu yazının altında “Yeniden dene” düğmesi durur.
- “Yeniden dene” düğmesi yalnız okuma ucunu çağırır.
- Bu durumda satırdaki on alan görünmeye devam eder.

## 6. Boş rapor ve kaynak hatası görünümü

### 6.1 Hiç açık engel yokken

- Başlık yerinde durur. Toplam cümlesi “0 açık engel.” yazar.
- Listenin ya da tablonun yerinde şu cümle yazar: “Açık engel yok.”
- Cümlenin yazı boyutu `--sb-fs-md`, rengi `--sb-ink-2` olur.
- Cümlenin üstündeki ve altındaki boşluk `--sb-space-6` olur.
- Cümle yeşil renkle ya da onay işaretiyle süslenmez. Düz metin yeter.
- Boş tablo çizilmez. Başlık satırı da gösterilmez.
- Sıralama seçimi ve indirme bağlantıları gösterilmez.

### 6.2 Süzgece uyan engel yokken

- Listenin ya da tablonun yerinde şu cümle yazar: “Bu süzgeçlere uyan engel yok.”
- Cümlenin altında “Süzgeçleri temizle” bağlantısı durur.
- Bağlantı raporu süzgeçsiz açar. Bağlantının adresi `/blockers` olur.
- Bağlantının rengi `--sb-link`, dokunma yüksekliği en az `--sb-hit` olur.
- Toplam cümlesi “0 açık engel.” yazar.
- Süzgeç çubuğu yerinde durur.

320 CSS px genişlikte bu durum şöyle görünür:

```text
Engel raporu
0 açık engel.

Bu süzgeçlere uyan engel yok.

Süzgeçleri temizle
```

### 6.3 Bir kaynak okunamadıysa

Bir kaynak okunamazsa rapor eksik olabilir. Rapor bunu açıkça söyler.

- Raporun başında, engellerin üstünde bir uyarı kutusu durur.
- Kutu şu cümleyi yazar: “Veri eksik olabilir.”
- Uç kaynağın adını verirse kutu kaynağı da yazar. Örneğin “GitHub okunamadı. Veri eksik olabilir.”
- Kutunun zemini `--sb-warn-bg`, yazısı `--sb-warn` olur.
- Kutunun köşe yuvarlaklığı `--sb-radius-inner` olur.
- Kutunun iç boşluğu üstte ve altta `--sb-space-3`, yanlarda `--sb-space-4` olur.
- Kutunun kenarlığı ve kenar çizgisi yoktur.
- Uyarının yazı boyutu `--sb-fs-sm` olur.
- Uyarı yalnız renkle anlatılmaz. Uyarının metni her zaman yazar.
- Kutu `role="status"` taşır. Ekran okuyucu uyarıyı kullanıcının işini kesmeden okur.
- Okunabilen engeller kutunun altında görünür.
- Toplam cümlesi okunabilen engellerin sayısını gösterir.
- Okunabilen engel yoksa “Açık engel yok.” cümlesi yazmaz. Çünkü veri eksiktir ve engel olabilir.
- Bu durumda toplam cümlesi de yazmaz. Ekran yanlış bir “0” göstermez.

Bu uyarı bütün rapor içindir. 3.11 bölümündeki kaynak uyarısı ise tek bir engel içindir.

### 6.4 Rapor hiç okunamadıysa

- Listenin ya da tablonun yerinde şu cümle yazar: “Engel raporu okunamadı.”
- Cümle bir ton kutusu içinde durur. Kutunun zemini `--sb-bad-bg`, yazısı `--sb-bad` olur.
- Kutunun köşe yuvarlaklığı `--sb-radius-inner`, iç boşluğu `--sb-space-4` olur.
- Kutunun kenarlığı ve kenar çizgisi yoktur.
- Kutu `role="alert"` taşır.
- Kutunun altında “Yeniden dene” düğmesi durur.
- “Yeniden dene” düğmesi yalnız okuma ucunu çağırır.
- Düğmenin dokunma yüksekliği en az `--sb-hit` olur.
- Ekranda daha önce okunmuş engeller varsa bu engeller yerinde kalır.
- O zaman kutu şunu yazar: “Engel raporu yenilenemedi. Ekrandaki veri eski olabilir.”
- Toplam cümlesi yazmaz.

320 CSS px genişlikte bu durum şöyle görünür:

```text
Engel raporu

Engel raporu okunamadı.

Yeniden dene
```

### 6.5 Rapor ilk kez yüklenirken

- Veri gelene kadar engellerin yerinde boş ton blokları durur. Blokların rengi `--sb-surface-2` olur.
- Blokların köşe yuvarlaklığı listede `--sb-radius-card` olur. Tabloda bloklar düz köşelidir.
- Bloklar gerçek satırların yerini tutar. Veri gelince sayfa zıplamaz.
- Bloklar hareket etmez ve yanıp sönmez.
- Yükleme sırasında rapor `aria-busy="true"` taşır.

## 7. Sütun genişlikleri

### 7.1 Her sütunun en küçük genişliği

Her sütunun bir en küçük genişliği vardır. Sütun bu genişliğin altına inmez.

| Sütun | En küçük genişlik | Kalan alanı alır mı? |
| --- | --- | --- |
| Kök engel | `--sb-col-min-root` | Hayır. |
| Sahibi | `--sb-col-min-owner` | Hayır. |
| Yaşı | `--sb-col-min-age` | Hayır. |
| Bekleyen iş | `--sb-col-min-waiting` | Hayır. |
| Eskalasyon basamağı | `--sb-col-min-step` | Hayır. |
| Nedeni | `--sb-col-min-reason` | Evet. |
| Sınıfı | `--sb-col-min-class` | Hayır. |
| Aşaması | `--sb-col-min-stage` | Hayır. |
| Tekrar | `--sb-col-min-repeat` | Hayır. |
| Kaynak uyarısı | `--sb-col-min-source` | Evet. |

Tokenların başlangıç değerleri 9.2 bölümündedir.

### 7.2 Genişlik kuralları

- Sütun, en küçük genişliğinin altına inmez. Ekran daralınca tablo yana kayar.
- Ekran daralınca yazı küçülmez.
- Tablo kutudan genişse kalan alanı “Nedeni” ve “Kaynak uyarısı” sütunları paylaşır.
- Diğer sütunlar en küçük genişliğinde kalır.
- Yapışkan ilk sütun tablo kutusunun yarısından geniş olmaz.
- En küçük genişlik, sütunun en uzun tek kelimesinden dar olamaz.
- UX Developer genişlikleri gerçek uzun içerikle dener. Kelime sığmazsa token değerini büyütür.

### 7.3 Başlıklar ve metin sarımı

- Sütun başlıkları kelime ortasından bölünmez.
- Başlık yalnız kelimeler arasından alt satıra iner. Örneğin “Eskalasyon basamağı” iki satır olabilir.
- “Eskalasyon” kelimesi tek satırda kalır.
- Hücredeki metin de yalnız kelimeler arasından alt satıra iner.
- İş numarası bölünmez. Örneğin “AJA-1978” tek satırda kalır.
- Depo adı eğik çizgiden sonra alt satıra inebilir. Örneğin “metafrappe/backend” böyledir.
- Hiçbir sütunda `word-break: break-all` ya da `overflow-wrap: anywhere` kullanılmaz.
- Hiçbir hücrede metin üç noktayla kesilmez.

## 8. Klavye odağı ve tablo kaydırması

Klavye odağı, klavyeyle gezen kullanıcının o an üstünde durduğu öğedir.

### 8.1 Odak nasıl görünür?

- Çevreleyen odak halkası kullanılmaz. Öğenin çevresine çerçeve çizilmez.
- Odaktaki düğmenin alt kenarında düz bir çizgi görünür.
- Çizginin rengi `--sb-accent`, kalınlığı `--sb-focus-width` olur.
- Çizgi öğenin içine çizilir. Çizgi öğenin yüksekliğini değiştirmez.
- Çizginin değdiği köşeler yuvarlak değildir. Bu yüzden düğmelerin köşesi düzdür.
- Odaktaki bağlantının metninin altı çizilir.
- Alt çizginin rengi `--sb-accent`, kalınlığı `--sb-focus-width` olur.
- Çizgi ile zemin arasındaki renk farkı en az 3'e 1 olur.
- Odak, seçili durumdan ayrıdır. Seçili sıralama seçeneği odak çizgisi taşımaz.

### 8.2 Odak ne zaman görünür?

- Odak göstergesi başta kapalıdır.
- Kullanıcı Tab ya da Shift+Tab tuşuna basınca gösterge açılır.
- Kullanıcı fareyle ya da parmakla dokununca gösterge kapanır.
- Sayfada bu davranış zaten vardır. Rapor aynı davranışı kullanır ve yeni ayar eklemez.
- Odak ile fare üstünde durma aynı şey değildir. Çizgi yalnız klavye odağında görünür.

### 8.3 Tablo klavyeyle nasıl kaydırılır?

- Tablonun kutusu klavye odağı alır. Kutu `tabindex="0"` taşır.
- Kutu `role="region"` taşır. Kutunun adı “Engel raporu tablosu” olur.
- Kutu odaktayken Sağ ok tuşu tabloyu sağa kaydırır.
- Kutu odaktayken Sol ok tuşu tabloyu sola kaydırır.
- Home tuşu tablonun başına gider. End tuşu tablonun sonuna gider.
- Yukarı ok ve Aşağı ok tuşları sayfayı kaydırır. Tablo kutusu dikey kaymaz.
- Odaktaki kutunun alt kenarında düz bir çizgi görünür.
- Çizginin rengi `--sb-accent`, kalınlığı `--sb-focus-width` olur.
- Kutunun köşesi düzdür. Çünkü çizgi kutunun alt köşelerine değer.
- Tablo kutuya sığıyorsa kutu odak almaz. O zaman kaydırılacak bir şey yoktur.

### 8.4 Odak yapışkan sütunun altında kalmaz

- Tab tuşu kayan bir hücredeki bağlantıya gidebilir.
- O zaman tablo kendiliğinden kayar. Bağlantı görünür alana gelir.
- Bağlantı yapışkan ilk sütunun altında kalmaz.
- Bunun için kutunun kaydırma boşluğu ilk sütunun genişliği kadar olur.

### 8.5 Klavyeyle gezinme sırası

Tabloda sıra şöyledir:

1. Tab tuşu önce tablonun kutusuna gider.
2. Tab tuşu sonra sıralama başlıklarına gider.
3. Tab tuşu sonra ilk satırdaki kök bağlantısına gider.
4. Tab tuşu sonra “Ayrıntıyı göster” düğmesine gider.
5. Tab tuşu sonra varsa alt kök düğmesine gider.
6. Tab tuşu sonra satırdaki diğer bağlantılara gider.
7. Tab tuşu sonra sıradaki satıra geçer.

- Listede sıra aynıdır. Listede tablo kutusu adımı yoktur.
- Listede sıralama seçimi tek bir Tab durağıdır.
- Sıralama seçiminde Sol ok ve Sağ ok tuşları seçeneği değiştirir.
- Enter ve Boşluk tuşları odaktaki düğmeyi çalıştırır.
- Ayrıntı açıksa Tab tuşu düğmeden sonra ayrıntının içine girer.
- Kapalı ayrıntının içindeki öğeler odak almaz.
- Escape tuşu, odak içindeyken açık ayrıntıyı kapatır. Odak “Ayrıntıyı göster” düğmesine döner.
- Gezinme sırası ekrandaki sırayla aynıdır.

### 8.6 Veri yenilenince odak

- Veri yenilenince odak aynı engelin aynı öğesinde kalır.
- Bunun için her satır engelin sabit anahtarını `data-key` değeriyle taşır.
- Odaktaki engel rapordan çıkarsa odak sıradaki satırın ilk öğesine geçer.
- Rapor boşaldıysa odak raporun başlığına geçer.
- Veri yenilenince tablonun yatay kaydırma yeri değişmez.
- Veri yenilenince açık ayrıntılar açık kalır.

### 8.7 Zorlanmış renk modu

Zorlanmış renk modu, işletim sisteminin renkleri kendi seçtiği yüksek karşıtlık modudur.

- Bu modda sayfanın var olan kuralı geçerlidir. Kural `forced-colors: active` sorgusuna bağlıdır.
- Rapor bu mod için yeni kural eklemez.
- Uyarı kutuları bu modda da metniyle anlaşılır.

## 9. Tasarım tokenları

Token, bir renge ya da ölçüye verilen addır. Kod değeri değil bu adı kullanır.

Bu belgede sabit renk ve sabit boşluk yazmaz. Bütün değerler aşağıdaki tokenlardan gelir.

### 9.1 Var olan tokenlar

Bu tokenlar `frontend/src/shell/tokens.css` dosyasında tanımlıdır. UX Developer bu tokenları aynen kullanır.

| Token | Ne için kullanılır? |
| --- | --- |
| `--sb-page` | Sayfanın, tablo kutusunun ve başlık satırının zemini. Satırlar arası boşluğun tonu. |
| `--sb-surface` | Liste öğesinin ve tablo satırının zemini. |
| `--sb-surface-2` | Alt kökün ve ayrıntının zemini. Fare altındaki satır. Yükleme blokları. |
| `--sb-surface-3` | Seçili sıralama seçeneği. Fare altındaki alt kök satırı. |
| `--sb-ink` | Başlık, kök engelin adı, değerler ve neden cümlesi. |
| `--sb-ink-2` | Alan adları, sütun başlıkları, alt satırlar ve toplam cümlesi. “İlk kez açıldı.” ve “Uyarı yok.” yazıları. |
| `--sb-link` | Bağlantılar ve metin düğmeleri. |
| `--sb-accent` | Odak çizgisi. |
| `--sb-focus-width` | Odak çizgisinin ve odak alt çizgisinin kalınlığı. |
| `--sb-warn` | Uyarı yazısı. |
| `--sb-warn-bg` | Uyarı kutusunun zemini. |
| `--sb-bad` | “Engel raporu okunamadı.” yazısı. |
| `--sb-bad-bg` | Okunamama kutusunun zemini. |
| `--sb-ring` | Yapışkan sütunun ayırıcı çizgisi. |
| `--sb-space-1` | Alan adı ile değerin arası. Tablo satırlarının arası. |
| `--sb-space-2` | Uyarı kutusunun iç boşluğu. Düğmelerin ve işlerin arası. |
| `--sb-space-3` | Alanların arası. Liste öğelerinin arası. Hücrenin iç boşluğu. |
| `--sb-space-4` | Liste öğesinin ve ayrıntının iç boşluğu. Sayfanın yan boşluğu. |
| `--sb-space-5` | Ayrıntı parçalarının arası. Alt kök satırının ilk hücre boşluğu. |
| `--sb-space-6` | Boş rapor cümlesinin üst ve alt boşluğu. |
| `--sb-radius-card` | Liste öğesinin köşe yuvarlaklığı. |
| `--sb-radius-inner` | Alt kökün, uyarı kutusunun ve listedeki ayrıntının köşesi. |
| `--sb-radius-pill` | “Kimse üstlenmedi.” kutusunun köşesi. |
| `--sb-hit` | Düğmenin ve bağlantının en az dokunma yüksekliği. |
| `--sb-fs-sm` | Alan adları, tablo hücreleri, düğmeler ve uyarılar. |
| `--sb-fs-md` | Kök engelin adı, listedeki değerler ve parça başlıkları. |
| `--sb-fs-xl` | Raporun başlığı. |
| `--sb-dur` | Zemin tonu ve ayrıntı geçişinin süresi. |
| `--sb-ease` | Zemin tonu ve ayrıntı geçişinin eğrisi. |

### 9.2 Yeni tokenlar

Bu tokenlar `frontend/src/shell/tokens.css` dosyasında henüz yoktur. UX Developer bu tokenları bu dosyanın kök token listesine ekler.

İlk üç token ortak tokendır. Başka ekranlar da bu üç tokenı kullanabilir.

Kalan on token yalnız bu raporun sütunları içindir.

| Token | Ne için kullanılır? | Başlangıç değeri |
| --- | --- | --- |
| `--sb-fw-medium` | Sütun başlığının yazı kalınlığı. | Sayfadaki bugünkü orta kalınlık. |
| `--sb-fw-strong` | Başlığın, kök adının ve seçili seçeneğin yazı kalınlığı. | Sayfadaki bugünkü başlık kalınlığı. |
| `--sb-line-w` | Yapışkan sütunun ayırıcı çizgisinin kalınlığı. | Sayfadaki bugünkü ince çizginin kalınlığı. |
| `--sb-col-min-root` | “Kök engel” sütununun en küçük genişliği. | 220 CSS px |
| `--sb-col-min-owner` | “Sahibi” sütununun en küçük genişliği. | 160 CSS px |
| `--sb-col-min-age` | “Yaşı” sütununun en küçük genişliği. | 96 CSS px |
| `--sb-col-min-waiting` | “Bekleyen iş” sütununun en küçük genişliği. | 184 CSS px |
| `--sb-col-min-step` | “Eskalasyon basamağı” sütununun en küçük genişliği. | 200 CSS px |
| `--sb-col-min-reason` | “Nedeni” sütununun en küçük genişliği. | 240 CSS px |
| `--sb-col-min-class` | “Sınıfı” sütununun en küçük genişliği. | 168 CSS px |
| `--sb-col-min-stage` | “Aşaması” sütununun en küçük genişliği. | 136 CSS px |
| `--sb-col-min-repeat` | “Tekrar” sütununun en küçük genişliği. | 176 CSS px |
| `--sb-col-min-source` | “Kaynak uyarısı” sütununun en küçük genişliği. | 200 CSS px |

Sütun değerleri başlangıç değeridir. UX Developer değerleri gerçek içerikle dener ve gerekirse büyütür.

### 9.3 Token kuralları

- Raporun kodunda sabit renk, sabit boşluk ve sabit yazı boyutu yazmaz.
- Koyu tema aynı token adlarını kullanır. Rapor koyu tema için ayrı kural yazmaz.
- Görünen düğme boyutu ile dokunma alanı ayrıdır. Dokunma alanını `--sb-hit` tokenı verir.
- En küçük yazı boyutu tokenı `--sb-fs-sm` tokenıdır. Rapor bundan küçük yazı kullanmaz.
- Renk çiftleri WCAG 2.2 AA karşıtlık ölçüsünü tutar. UX Developer bunu iki temada ölçer.

## 10. Raporun verdiği süzgeçler

Süzgeç çubuğu bu belgede çizilmez. Rapor AJA-2083 ortak kabuğunun süzgeç çubuğunu kullanır.

Rapor ortak kabuğa şu yedi süzgeci verir:

| Süzgeç | Türü | Seçenekleri |
| --- | --- | --- |
| Sınıf | Çoklu seçim | Sekiz sınıf. Sınıflar 3.8 bölümündedir. |
| Takım | Çoklu seçim | Bekleyen işlerin takımları. Listeyi uç verir. |
| Aşama | Çoklu seçim | Beş aşama. Aşamalar 3.9 bölümündedir. |
| Sahip türü | Çoklu seçim | “Ajan”, “İnsan”, “Rol” ve “Sahipsiz”. |
| Proje | Çoklu seçim | Bekleyen işlerin projeleri. Listeyi uç verir. |
| Yalnız ortak kökler | Aç ya da kapa | Başta kapalıdır. |
| `backlog` işlerini sayıya kat | Aç ya da kapa | Başta kapalıdır. |

- Süzgeçlerin sırası bu tablodaki sıradır.
- Süzgeç yokken rapor bütün projeleri ve bütün açık engelleri gösterir.
- Her süzgeç adres satırına yazılır. Bağlantıyı açan kişi aynı görünümü görür.
- Sıralama seçimi de adres satırına yazılır.
- Süzgecin ekrandaki adı “Ertelenmiş işleri sayıya kat” olur.
- Süzgeç değişince liste ya da tablo yenilenir. Sayfa yeniden yüklenmez.
- Süzgeç değişince toplam cümlesi yeni sayıyı yazar.

## 11. Hareket

- Raporda iki hareket vardır: satır zemininin ton geçişi ve ayrıntının açılması.
- İki hareketin süresi `--sb-dur`, eğrisi `--sb-ease` olur.
- Açılma ve kapanma aynı süreyi kullanır.
- Düğmenin yazısı ve `aria-expanded` değeri hemen değişir. Bu değişim hareketi beklemez.
- Kullanıcı az hareket isterse sayfa `--sb-dur` değerini sıfırlar. Bu kural sayfada vardır.
- Odak çizgisi geçişsiz, hemen görünür.
- Veri yenilenince satırlar kayarak yer değiştirmez. Yeni sıra hemen görünür.
- Sayı değişince sayı sayarak artmaz. Yeni sayı hemen yazar.

## 12. Denenecek ekranlar

Team B QA bu ekranları sahte veriyle dener. Canlı veri kullanılmaz.

| Genişlik | Beklenen düzen |
| --- | --- |
| 320 CSS px | Liste. Sayfa yatay taşmaz. |
| 360 CSS px | Liste. Sayfa yatay taşmaz. |
| 375 CSS px | Liste. Sayfa yatay taşmaz. |
| 390 CSS px | Liste. Sayfa yatay taşmaz. |
| 767 CSS px | Liste. |
| 768 CSS px | Tablo. Tablo kendi kutusunda kayar. |
| 769 CSS px | Tablo. Tablo kendi kutusunda kayar. |
| 1280 CSS px | Tablo. İlk sütun yapışkandır. Sayfa yatay taşmaz. |

Yan çevrilmiş telefon da denenir. Yükseklik 480 CSS px altındaysa rapor liste olur.

Her genişlikte şu altı durum denenir:

1. Dolu rapor, ortak kökler kapalı.
2. Bir ortak kök açık, alt kökler görünüyor.
3. Bir satırın ayrıntısı açık.
4. Boş rapor ve süzgece uyan engel yok.
5. Bir kaynak okunamadı ve okunabilen satırlar var.
6. Rapor hiç okunamadı.

Denemede şu içerikler de kullanılır:

- uzun kök adı ve uzun neden cümlesi,
- uzun sahip adı,
- sahibi olmayan engel,
- ertelenmiş işi olan engel,
- iki kaynak uyarısı taşıyan engel,
- 25 alt kökü olan ortak kök.

## 13. Bu belgede verilen tasarım kararları

Kaynak tasarım şu konuları açık bırakmıştı. Bu belge bu konularda karar verdi.

1. Tablo 768 CSS px genişlikte ve 480 CSS px yükseklikte başlar. Yan çevrilmiş telefon liste olarak kalır.
2. Her satırda “Ayrıntıyı göster” düğmesi vardır. Ortak kökte ayrıca alt kök düğmesi vardır.
3. Kaynak tasarım iki ayrı açılma anlatır: alt kökler ve ayrıntı. Bu belge ikisini iki ayrı düğmeye böldü.
4. Listede on alan her zaman görünür. Boş alan “İlk kez açıldı.” ya da “Uyarı yok.” yazar.
5. Telefonda sıralama üç seçenekli bir seçimdir. Tabloda sıralamayı sütun başlıkları yapar.
6. Eskalasyon basamağının üç ek yazısı bu belgede yazıldı. Bu yazılar 3.6 bölümündedir.
7. Kök neden kodu yalnız satır ayrıntısında görünür.
8. Bekleyen işler listesi her yarıda ilk 10 işi gösterir. Kalanı düğme açar.
9. Sahip insansa satır “İnsan” yazar. Kişinin adı yazmaz.
10. Başlık satırı yukarıya yapışmaz. Yalnız ilk sütun yapışır.
11. Okunabilen engel yokken ve veri eksikken ekran “0” ve “Açık engel yok.” yazmaz.
12. “İlk kez açıldı.” ve “Uyarı yok.” yazılarının rengi `--sb-ink-2` olur. Bu renk iki temada da yeterince koyudur. Karşıtlık her zeminde en az 4,5'e 1 olur.

Team B PO bu kararları değiştirebilir.

Arayüzün varsayılan dili en-GB dilidir. Bu belge yalnız Türkçe yazıları verir. en-GB yazılarını kimin yazacağı bu işte belli değildir.
