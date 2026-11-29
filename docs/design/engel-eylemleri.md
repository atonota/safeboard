# Engel eylem düğmelerinin ekran tasarımı

Bu belgeyi Team B UX Designer 29 Kasım 2026 Pazar günü yazdı.

Team B Architect aynı gün sekiz arayüz sorusunu cevapladı. Belge o kararlara göre güncellendi. Kararlar AJA-2793 işinin karar belgesindedir.

Belge AJA-2311 işinin çıktısıdır. Belge AJA-2145 tasarım belgesinin 4.2, 4.4 ve 4.6 bölümünü ekrana çevirir.

Müşteri 29 Kasım 2026 Pazar günü yeni bir karar verdi. İki bağlantının basışı da denetim kaydına yazılır. Karar AJA-2997 işindedir. Belge bu karara göre 2.4, 2.5 ve 2.6 bölümünde güncellendi.

Bu belgeyi Team B UX Developer okur. UX Developer düğmeleri bu belgeye göre kodlar.

## Bu belgede ne var?

Engel, bir işin ilerlemesini durduran şeydir. Kök engel, zincirin en altındaki asıl engeldir.

Engel raporunda her satırın bir ayrıntısı vardır. Ayrıntının dördüncü parçası “Düğmeler” parçasıdır.

Bu belge o parçayı çizer. Parçanın yeri `docs/design/engel-raporu.md` dosyasının 5.6 bölümündedir.

Belge sırayla şunları verir:

1. Telefondaki düzen.
2. Dokuz düğme.
3. Bir düğmenin dört durumu.
4. Her düğmenin dört durumunun çizimi.
5. Dört sonucun ekran yazısı.
6. Soru kutusu, kod seçme kutusu ve ajan seçme kutusu.
7. Tablet ve masaüstü düzeni.
8. Klavye odağı, tokenlar ve hareket.

Düğmeye basınca ekran `POST /api/blockers/{blocker_id}/actions` ucuna istek atar. Eylemi ekran yapmaz.

Eylemi Team SAFe RTE ajanı yapar. Bu yüzden sonuç hemen gelmez.

Ekran yalnız Türkçe kodlanır. Sayfa `lang="tr"` taşır. Yazı tipi Outfit'tir. Okunan her metin en az 14 CSS px olur.

## 1. Telefon görünümü

Tasarım önce 320 CSS px genişliğe göre kurulur. 320 CSS px en dar telefon ekranıdır.

### 1.1 320 CSS px genişlikte düzen

- “Düğmeler” parçası ayrıntının en altında durur.
- Düğmeler bir listedir. Liste `ul`, her düğme bir `li` öğesidir.
- Düğmeler alt alta durur. Her satırda tek düğme vardır.
- Her düğme satırın tamamını kaplar.
- Düğmenin durum yazısı düğmenin hemen altında durur.
- Kutular düğmenin hemen altında açılır. Kutu ekranın üstüne binen bir pencere değildir.
- Sayfa yatay taşmaz. Düğmeler yan yana dizilmez ve yana kaydırılmaz.
- İki düğme arasındaki boşluk `--sb-space-2` olur.
- Düğme ile kendi durum yazısı arasındaki boşluk `--sb-space-1` olur.
- İki bağlantı yedi düğmenin altında durur. Aradaki boşluk `--sb-space-4` olur.

### 1.2 320 CSS px genişlikte çizim

Bu çizimde bütün düğmeler etkindir. Kullanıcı henüz hiçbir düğmeye basmamıştır.

```text
Düğmeler

[ Eskalasyonu başlat       ]

[ Sahibine ver             ]

[ Başka ajana ver          ]

[ Ajanı uyandır            ]

[ Müşteriye sor            ]

[ Kaizen adayı yap         ]

[ Kök nedeni kaydet        ]


Paperclip'te aç

GitHub'da aç
```

Bu çizim yalnız sırayı gösterir. Ölçüler 11. bölümdeki tokenlardan gelir.

### 1.3 Dar ekranda taşmayı önleyen kurallar

- Düğmenin yazısı tek satıra sığmazsa kelimeler arasından alt satıra iner.
- Düğmenin yazısı üç noktayla kesilmez.
- Durum yazısı ve neden yazısı kelimeler arasından alt satıra iner.
- Kök neden kodu uzundur. Kod yalnız nokta ve alt çizgiden sonra bölünür.
- Bunun için UX Developer her noktadan ve alt çizgiden sonra `wbr` öğesi koyar.
- Hiçbir öğeye sabit genişlik verilmez.
- Dar ekrana sığdırmak için yazı küçültülmez.
- Kutunun içindeki iki düğme yan yana sığmazsa alt alta iner.

### 1.4 360, 375 ve 390 CSS px genişlikte düzen

Bu üç genişlikte düzen 320 CSS px düzeniyle aynıdır.

- 360 CSS px genişlikte düğmeler alt alta durur. Yazılar daha az alt satıra iner.
- 375 CSS px genişlikte de düzen aynıdır.
- 390 CSS px genişlikte de düzen aynıdır.
- Bu genişliklerde yazı boyutu, boşluk ve düğme sırası değişmez.

### 1.5 Yan çevrilmiş telefon ve geniş liste

- Yan çevrilmiş telefonda rapor liste olarak kalır. Düğmeler yine alt alta durur.
- Liste 767 CSS px genişliğe kadar sürer. Bu genişlikte satır çok uzundur.
- Bu yüzden düğmenin genişliği `--sb-action-max-w` değerini geçmez.
- Kutunun genişliği de `--sb-action-max-w` değerini geçmez.
- Düğmeler ve kutular satırın başına yaslanır.
- Yön değişince açık kutu açık kalır. Yazılan soru silinmez.
- Yön değişince klavye odağı aynı öğede kalır.
- Ekran klavyesi açılınca yazı alanı görünür yere kayar.

## 2. Dokuz düğme

Düğmelerin listesi AJA-2145 tasarım belgesinin 4.2 bölümündeki tablodur. Sıra o tablonun sırasıdır.

### 2.1 Dokuz düğmenin listesi

| Düğme | Eylem türü | Basınca ne olur? |
| --- | --- | --- |
| “Eskalasyonu başlat” | `escalate_next` | Ekran uca istek atar. |
| “Sahibine ver” | `assign_owner` | Ekran uca istek atar. |
| “Başka ajana ver” | `assign_agent` | Ajan seçme kutusu açılır. Kutu 8. bölümdedir. |
| “Ajanı uyandır” | `wake_agent` | Ekran uca istek atar. |
| “Müşteriye sor” | `customer_question` | Soru kutusu açılır. Kutu 6. bölümdedir. |
| “Kaizen adayı yap” | `kaizen_candidate` | Ekran uca istek atar. |
| “Kök nedeni kaydet” | `root_cause_record` | Kod seçme kutusu açılır. Kutu 7. bölümdedir. |
| “Paperclip'te aç” | Bağlantı | Kök iş Paperclip'te açılır. |
| “GitHub'da aç” | Bağlantı | Kök PR ya da kök depo GitHub'da açılır. |

- İlk yedi düğme eylem düğmesidir. Eylem düğmesi `button` öğesidir.
- Son iki düğme bağlantıdır. Bağlantı `a` öğesidir.
- Düğmenin adı her durumda aynı kalır. Ad duruma göre değişmez.
- “Eskalasyonu başlat” düğmesi AJA-2033 epiğindeki düğmedir. UX Developer bu düğmeyi yeniden yazmaz.
- UX Developer var olan düğmeyi engel satırına koyar. Düğme bu belgedeki görünümü ve dört durumu kullanır.

### 2.2 Geçerli olmayan düğme görünmez

- Ekran bir düğmeyi yalnız geçerliyse gösterir.
- Geçerli olmayan düğme hiç görünmez. Düğmenin yerinde boşluk da kalmaz.
- Geçerli olmayan düğme pasif olarak da gösterilmez.
- Örneğin kökü GitHub'da olmayan engelde “GitHub'da aç” görünmez.
- Örneğin ajanın açık işi yoksa “Ajanı uyandır” görünmez.
- Geçerli düğmeleri uç verir. Ekran bu kararı kendisi vermez.
- Hiçbir düğme geçerli değilse parçada “Bu engel için yapılacak eylem yok.” yazar.
- Bu yazının yazı boyutu `--sb-fs-sm`, rengi `--sb-muted` olur.

Görünmeyen düğme ile pasif düğme ayrıdır. Görünmeyen düğme bu engelde anlamsızdır. Pasif düğme anlamlıdır ama bu kullanıcı kullanamaz.

### 2.3 Eylem düğmesinin görünümü

- Düğmenin zemini `--sb-surface` olur. Ayrıntının zemini `--sb-surface-2` olduğu için düğme seçilir.
- Düğmenin yazı boyutu `--sb-fs-sm`, kalınlığı `--sb-fw-medium`, rengi `--sb-ink` olur.
- Düğmenin dokunma yüksekliği en az `--sb-hit` olur.
- Düğmenin iç yan boşluğu `--sb-space-3` olur.
- Düğmenin yazısı sola yaslanır.
- Düğmenin köşesi düzdür. Bunun nedeni 10. bölümdeki odak çizgisidir.
- Düğmenin çevresinde kenarlık yoktur. Düğmede gölge de yoktur.
- Düğmenin kenarına renkli vurgu çizgisi konmaz.
- Fare düğmenin üstündeyken zemin `--sb-surface-3` olur.
- Düğmeye basılıyken de zemin `--sb-surface-3` olur.
- Düğmede simge yoktur. Düğmeyi yazısı anlatır.

### 2.4 Bağlantının görünümü

- Bağlantının yazı boyutu `--sb-fs-sm`, rengi `--sb-link` olur.
- Bağlantının zemini yoktur. Böylece bağlantı eylem düğmesinden ayrılır.
- Bağlantının dokunma yüksekliği en az `--sb-hit` olur.
- Bağlantı yeni sekmede açılır. Böylece pano sayfası açık kalır.
- Bağlantı `a` öğesidir. Öğede `target="_blank"` ve `rel="noopener noreferrer"` vardır.
- Her basış kayıt isteği gönderir. Kayıt 2.5 bölümündedir.
- Kayıt yazılamazsa bağlantının altında bir uyarı çıkar. Uyarı 2.6 bölümündedir.
- Bağlantı hiçbir şeyi değiştirmez. Bu yüzden bağlantı yetki istemez.
- Ekran okuyucu bağlantıyı kökün adıyla okur. Örneğin “AJA-1978, Paperclip'te aç” diye okur.
- Ekran okuyucu bağlantının yeni sekmede açıldığını da söyler. Bunun için bağlantının adına “yeni sekmede açılır” sözü eklenir. Bu söz ekranda görünmez.

### 2.5 Bağlantı basışının kaydı

Bu bölüm AJA-2145 tasarım belgesinin 4.6 bölümünü ekrana çevirir. Kayıt yolunu Team SAFe System Architect AJA-2996 işinde kararlaştırdı.

Her basış denetim kaydına yazılır. Kayıt yalnız basışı gösterir. Kayıt sayfanın açıldığını kanıtlamaz.

Ekran şu sırayla çalışır:

1. Ekran bağlantının adresini `GET /api/blockers/{blocker_id}` yanıtından alır.
2. Kullanıcı bağlantıya basar.
3. Ekran bu basış için yeni bir `client_request_id` üretir. Bu değer rastgele bir UUID olur.
4. Ekran kayıt isteğini `POST /api/blockers/{blocker_id}/link-opens` ucuna gönderir.
5. İstek `fetch` ile ve `keepalive: true` ile gider.
6. Tarayıcı bağlantıyı yeni sekmede hemen açar.
7. Kayıt başarısız olursa ekran uyarıyı gösterir. Uyarı 2.6 bölümündedir.

İsteğin gövdesinde iki alan vardır:

| Alan | Değer |
| --- | --- |
| `link_kind` | `paperclip` ya da `github` |
| `client_request_id` | Ekranın bu basış için ürettiği UUID |

- Ekran kayıt yanıtını beklemez. Kayıt yazılamasa da bağlantı açılır.
- Kayıt isteği tarayıcının açılışını durdurmaz. Böylece açılır pencere engelleyicisi bağlantıyı kesmez.
- Bağlantının bekleme durumu yoktur. Bağlantının yazısı ve görünümü basınca değişmez.
- Her basış yeni bir `client_request_id` taşır. Bu yüzden ikinci basış da kayda yazılır.
- Ekran hedef adresi istekte göndermez. Hedefi backend engelden kendisi bulur.

Ekran üç basış yolunu da kaydeder:

- fare ile tıklama ya da parmakla dokunma,
- klavyede Enter tuşu,
- orta tuş ya da Ctrl ile yeni sekmede açma.

Sağ tıklayıp adresi kopyalamak basış sayılmaz. Bu durumda ekran kayıt isteği göndermez.

### 2.6 Kayıt uyarısı

Kayıt yazılamazsa ekran kısa bir uyarı gösterir. Uyarı şunu yazar: “Bu basış kayda yazılamadı.”

320 CSS px genişlikte uyarı şöyle görünür:

```text
Paperclip'te aç
Bu basış kayda yazılamadı.

GitHub'da aç
```

Ekran uyarıyı yalnız şu durumlarda gösterir:

| Backend yanıtı | Ne demek? | Ekran ne yapar? |
| --- | --- | --- |
| `201` | Kayıt yazıldı. | Uyarı göstermez. |
| `403` | Kayıt isteği reddedildi. | Uyarıyı gösterir. |
| `422` | Engelin bu türde bağlantısı yok. | Uyarıyı gösterir. |
| `5xx` ya da yanıt yok | Veritabanı ya da ağ hatası. | Uyarıyı gösterir. |

Her durumda bağlantı yeni sekmede açılmıştır. Uyarı yalnız kaydın durumunu söyler.

Uyarının yeri ve görünümü:

- Uyarı basılan bağlantının hemen altında durur. Aradaki boşluk `--sb-space-1` olur.
- Uyarının yazı boyutu `--sb-fs-sm`, rengi `--sb-bad` olur. Bu boyut 14 CSS px altına inmez.
- Uyarının zemini ve kenarlığı yoktur. Uyarının kenarına renkli vurgu çizgisi konmaz.
- Uyarı bir cümledir. Uyarıyı renk değil cümle anlatır.
- Uyarının yazısı kelimeler arasından alt satıra iner. Uyarı 320 CSS px genişlikte yatay taşmaz.
- Uyarıda düğme ve simge yoktur.

Uyarının kapanışı:

- Uyarı birkaç saniye sonra kendiliğinden kapanır. Bu sürenin tokenı `--sb-notice-hold` olur.
- Uyarı kapanınca yerinde boşluk kalmaz.
- Aynı bağlantıya yeniden basılırsa eski uyarı kapanır. Yeni kayıt da yazılamazsa uyarı yeniden çıkar.
- Uyarı odağı başka yere taşımaz. Odak basılan bağlantıda kalır.
- Uyarı sayfanın başka bir parçasını kaydırmaz.

Ekran okuyucu:

- Her bağlantının altında boş bir uyarı alanı hep durur. Alan `role="status"` taşır.
- Ekran uyarı metnini bu alanın içine yazar. Böylece ekran okuyucu uyarıyı okur.
- `role="status"` okumayı bölmez. Ekran okuyucu önceki sözü bitirince uyarıyı okur.
- Uyarı kapanınca alan boşalır. Alan sayfadan silinmez.

## 3. Düğmenin dört durumu

Bir eylem düğmesi dört durumdan birinde olur. Durumlar sırayla şunlardır:

1. Etkin. Kullanıcı düğmeye basabilir.
2. Pasif. Kullanıcı düğmeye basamaz. Yanında nedeni yazar.
3. İstek gönderildi. Ekran sonucu bekler.
4. Sonuç geldi. Ekran sonucu yazar.

Aşağıdaki dört çizim örnek olarak “Ajanı uyandır” düğmesini kullanır.

### 3.1 Etkin

Etkin düğme, kullanıcının basabildiği düğmedir.

```text
[ Ajanı uyandır            ]
```

- Düğmenin görünümü 2.3 bölümündeki görünümdür.
- Düğmenin altında yazı yoktur.
- Kullanıcı düğmeye basınca durum “İstek gönderildi” olur.
- Ekran onay sorusu sormaz. Aynı düğmeye iki basış zaten tek istek açar.

### 3.2 Pasif

Pasif düğme, görünen ama basılamayan düğmedir.

```text
[ Ajanı uyandır            ]  soluk
Bu eylem için yetkiniz yok.
```

- Pasif düğmenin yanında nedeni yazar. Neden düğmenin hemen altındadır.
- Düğme ile neden arasındaki boşluk `--sb-space-1` olur.
- Neden yazısı her genişlikte düğmenin altında durur. Böylece dar ekranda sıkışmaz.
- Nedenin yazı boyutu `--sb-fs-sm`, rengi `--sb-ink-2` olur.
- Pasif düğmenin zemini yoktur. Yazısının rengi `--sb-muted` olur.
- Pasif düğme yalnız renkle anlatılmaz. Düğmeyi neden yazısı da anlatır.
- Pasif düğme `aria-disabled="true"` taşır. Düğme `disabled` özelliği taşımaz.
- Böylece klavye odağı pasif düğmeye de gelir.
- Düğme `aria-describedby` ile neden yazısına bağlanır. Ekran okuyucu nedeni okur.
- Pasif düğmeye basmak hiçbir şey yapmaz. Ekran uca istek atmaz.
- Fare pasif düğmenin üstündeyken zemin değişmez.

Neden yazıları şunlardır:

| `disabled_reason` değeri | Ekran yazısı | Anlamı |
| --- | --- | --- |
| `not_authorized` | “Bu eylem için yetkiniz yok.” | Kullanıcının bu eylem için yetkisi yok. |
| `open_question_card` | “Bu engel için açık bir soru kartı var.” | Bu engel için açık bir soru kartı var. |
| Ekranın tanımadığı bir değer | “Bu eylem şu an kullanılamıyor.” | Uç yeni bir neden vermiştir. |

- İkinci neden yalnız “Müşteriye sor” düğmesinde görünür.
- Nedeni uç `disabled_reason` alanıyla verir. Ekran yetkiyi kendisi hesaplamaz.
- İki neden birden varsa uç `not_authorized` değerini verir. Ekran yalnız o yazıyı yazar.
- Tailscale ile bağlanan kullanıcı başta yalnız okur. Bu kullanıcı yedi eylem düğmesini pasif görür.
- Her pasif düğmenin altında kendi neden yazısı durur. Neden yazısı tek yerde toplanmaz.

### 3.3 İstek gönderildi

Bu durumda istek uca ulaşmıştır. Team SAFe RTE ajanı isteği henüz sonuçlandırmamıştır.

```text
[ Ajanı uyandır            ]  soluk
İstek gönderildi. Sonuç bekleniyor.
```

- Düğmenin altında “İstek gönderildi. Sonuç bekleniyor.” yazar.
- Yazının yazı boyutu `--sb-fs-sm`, rengi `--sb-ink-2` olur.
- Düğme ikinci basışı kabul etmez. Düğme `aria-disabled="true"` taşır.
- Düğmenin görünümü pasif düğmenin görünümüyle aynıdır.
- Durum yazısı `role="status"` taşıyan bir öğededir. Ekran okuyucu yazıyı kendiliğinden okur.
- Ekranda dönen simge ve ilerleme çubuğu yoktur. Ekran sahte ilerleme göstermez.
- Klavye odağı düğmede kalır.
- Kullanıcı sayfayı yenilerse durum kaybolmaz. Açık isteği uç bildirir.
- İstek uca giderken yazı kısa bir an “İstek gönderiliyor.” olur.
- İstek uca ulaşamazsa yazı “İstek gönderilemedi. Yeniden deneyin.” olur.
- İstek uca ulaşamazsa düğme yeniden etkin olur. Yazının rengi `--sb-bad` olur.

### 3.4 Sonuç geldi

Bu durumda Team SAFe RTE ajanı sonucu bildirmiştir.

```text
[ Ajanı uyandır            ]
Ajan uyandırıldı.
29 Kasım 2026 Pazar, 14:05
```

- Düğmenin altında sonuç kutusu görünür. Kutu sonucun yazısını taşır.
- Dört sonucun yazısı 5. bölümdedir.
- Sonuç yazısının altında sonucun saati yazar.
- Saat gün, ay adı, yıl ve gün adıyla yazar.
- Düğme yeniden etkin olur. Kullanıcı yeni bir istek açabilir.
- Kullanıcı düğmeye yeniden basınca eski sonuç kutusu kalkar.
- Sonuç kutusu `role="status"` taşıyan öğenin içindedir. Ekran okuyucu sonucu okur.
- Sonuç gelince klavye odağı yer değiştirmez.
- Sonuç, ayrıntı kapanıp açılınca da görünür. Bunun koşulu 3.5 bölümündedir.

### 3.5 Ekran durumu nereden öğrenir?

- Düğmelerin listesini `GET /api/blockers/{blocker_id}` ucu verir.
- Düğmeler yanıtta `actions` listesinde gelir. Liste yalnız geçerli düğmeleri taşır.
- Ekran her eylem düğmesi için dört alan okur.

| Alan | Ekran bu alanla ne yapar? |
| --- | --- |
| `action_type` | Düğmenin adını seçer. Örneğin `wake_agent` değeri “Ajanı uyandır” düğmesidir. |
| `enabled` | Değer `true` ise düğmeyi etkin çizer. Değer `false` ise düğmeyi pasif çizer. |
| `disabled_reason` | Neden yazısını seçer. Yazılar 3.2 bölümündedir. |
| `last_request` | Durum yazısını ya da sonuç kutusunu çizer. |

`last_request` alanı düğmenin son isteğidir. Hiç istek yoksa değer `null` olur. O zaman düğmenin altında yazı durmaz.

Ekran `last_request` içinde şu alanları okur:

| Alan | Ekran bu alanla ne yapar? |
| --- | --- |
| `state` | Değer `pending` ise “İstek gönderildi. Sonuç bekleniyor.” yazar. Değer `completed` ise sonuç kutusunu çizer. |
| `outcome` | Dört sonuçtan birini seçer. Yazılar 5. bölümdedir. |
| `completed_at` | Sonucun saatini yazar. |
| `reason_code` | `denied` sonucunun cümlesini seçer. Cümleler 5.3 bölümündedir. |
| `reason` | `failed` sonucunun neden satırını yazar. Kural 5.4 bölümündedir. |

- Sonuç, ayrıntı verisi yenilenince gelir.
- Ekran yeni bir zamanlayıcı kurmaz. Ekran sayfanın var olan yenilemesini kullanır.
- Kullanıcı sayfayı yenileyince de son istek görünür. Çünkü son isteği uç verir.
- Yetkisiz kullanıcının kendi basışı `last_request` alanına girmez. Ekran o reddi basış anında yazar.

## 4. Her düğmenin dört durumu

Bu bölüm dokuz düğmenin her birini dört durumda çizer. Çizimler 320 CSS px genişliğe göredir.

Köşeli ayraç bir düğmeyi gösterir. “soluk” sözü pasif görünümü anlatır.

### 4.1 Eskalasyonu başlat

Bu düğme eskalasyonu bir sonraki basamağa taşır. Eskalasyon, engeli bir üst sorumluya bildirmektir.

```text
Etkin:
[ Eskalasyonu başlat       ]

Pasif:
[ Eskalasyonu başlat       ]  soluk
Bu eylem için yetkiniz yok.

İstek gönderildi:
[ Eskalasyonu başlat       ]  soluk
İstek gönderildi. Sonuç bekleniyor.

Sonuç geldi:
[ Eskalasyonu başlat       ]
Eskalasyon bir sonraki
basamağa geçti.
29 Kasım 2026 Pazar, 14:05
```

- Bu düğme basamak atlamaz. Aynı basamak ikinci kez gitmez.
- Sonuç gelince satırdaki “Eskalasyon basamağı” alanı da yenilenir.

### 4.2 Sahibine ver

Bu düğme kök işi engelin sahibine verir.

```text
Etkin:
[ Sahibine ver             ]

Pasif:
[ Sahibine ver             ]  soluk
Bu eylem için yetkiniz yok.

İstek gönderildi:
[ Sahibine ver             ]  soluk
İstek gönderildi. Sonuç bekleniyor.

Sonuç geldi:
[ Sahibine ver             ]
Kök iş sahibine verildi.
29 Kasım 2026 Pazar, 14:05
```

- Sahip durdurulmuşsa sonuç `denied` olur. O zaman 5.3 bölümündeki yazı görünür.

### 4.3 Başka ajana ver

Bu düğme kök işi kullanıcının seçtiği ajana verir.

```text
Etkin:
[ Başka ajana ver          ]

Pasif:
[ Başka ajana ver          ]  soluk
Bu eylem için yetkiniz yok.

İstek gönderildi:
[ Başka ajana ver          ]  soluk
İstek gönderildi. Sonuç bekleniyor.

Sonuç geldi:
[ Başka ajana ver          ]
Kök iş verildi.
29 Kasım 2026 Pazar, 14:05
```

- Etkin düğmeye basınca ajan seçme kutusu açılır. Kutu 8. bölümdedir.
- İstek, kullanıcı kutuda “İşi ver” düğmesine basınca gider.
- Kutu açıkken düğme `aria-expanded="true"` taşır.

### 4.4 Ajanı uyandır

Bu düğme ajanın çalışmasını bir kez başlatır.

```text
Etkin:
[ Ajanı uyandır            ]

Pasif:
[ Ajanı uyandır            ]  soluk
Bu eylem için yetkiniz yok.

İstek gönderildi:
[ Ajanı uyandır            ]  soluk
İstek gönderildi. Sonuç bekleniyor.

Sonuç geldi:
[ Ajanı uyandır            ]
Ajan uyandırıldı.
29 Kasım 2026 Pazar, 14:05
```

- Ajan o an çalışıyorsa sonuç `skipped_state_changed` olur.
- Ajan durdurulmuşsa sonuç `denied` olur.
- Bu iki sonucun yazısı 5. bölümdedir.

### 4.5 Müşteriye sor

Bu düğme orkestratör için bir soru kartı açtırır. Düğme müşteriye mesaj göndermez.

```text
Etkin:
[ Müşteriye sor            ]

Pasif:
[ Müşteriye sor            ]  soluk
Bu eylem için yetkiniz yok.

İstek gönderildi:
[ Müşteriye sor            ]  soluk
İstek gönderildi. Sonuç bekleniyor.

Sonuç geldi:
[ Müşteriye sor            ]  soluk
Soru kartı açıldı. Soruyu
müşteriye orkestratör iletir.
29 Kasım 2026 Pazar, 14:05
Bu engel için açık bir soru
kartı var.
```

- Etkin düğmeye basınca soru kutusu açılır. Kutu 6. bölümdedir.
- İstek, kullanıcı kutuda “Soruyu gönder” düğmesine basınca gider.
- Soru kartı açıkken düğme pasif kalır. Çünkü aynı engel için ikinci kart açılmaz.
- Kartın açık olduğunu uç bildirir. Ayrıntı yanıtındaki `open_question_card` alanı o zaman doludur.
- Alan doluyken düğmenin `enabled` değeri `false` olur. `disabled_reason` değeri `open_question_card` olur.
- Ekran kartın açık olup olmadığını kendisi hesaplamaz.
- Soru kartı kapanınca alan `null` olur. Düğme yeniden etkin olur.
- Sonuç `done` değilse düğme hemen etkin olur.

### 4.6 Kaizen adayı yap

Bu düğme engeli Kaizen adayı yapar. Kaizen, tekrar eden sorunu kalıcı çözme çalışmasıdır.

```text
Etkin:
[ Kaizen adayı yap         ]

Pasif:
[ Kaizen adayı yap         ]  soluk
Bu eylem için yetkiniz yok.

İstek gönderildi:
[ Kaizen adayı yap         ]  soluk
İstek gönderildi. Sonuç bekleniyor.

Sonuç geldi:
[ Kaizen adayı yap         ]
Engel Kaizen adayına eklendi.
29 Kasım 2026 Pazar, 14:05
```

- Aynı konuda açık bir aday olabilir. O zaman yeni aday açılmaz, yalnız kanıt eklenir.
- Sonuç yazısı iki durumda da aynıdır.

### 4.7 Kök nedeni kaydet

Bu düğmeyle kullanıcı engelin kök neden kodunu kaydeder.

```text
Etkin:
[ Kök nedeni kaydet        ]

Pasif:
[ Kök nedeni kaydet        ]  soluk
Bu eylem için yetkiniz yok.

İstek gönderildi:
[ Kök nedeni kaydet        ]  soluk
Kaydediliyor.

Sonuç geldi:
[ Kök nedeni kaydet        ]
Kök neden kaydedildi.
29 Kasım 2026 Pazar, 14:05
```

- Etkin düğmeye basınca kod seçme kutusu açılır. Kutu 7. bölümdedir.
- İstek, kullanıcı kutuda “Kaydet” düğmesine basınca gider.
- Bu eylemde Team SAFe RTE ajanı çalışmaz. Kaydı backend kendisi yazar.
- Bu yüzden “İstek gönderildi” durumu çok kısa sürer. Yazı “Kaydediliyor.” olur.
- Sonuç gelince ayrıntıdaki “Kök neden kaydı” parçası da yenilenir.

### 4.8 Paperclip'te aç

Bu bağlantı kök işi Paperclip'te açar.

```text
Etkin:
Paperclip'te aç

Pasif:
Bu durum yoktur.

İstek gönderildi:
Bu durum yoktur.

Sonuç geldi:
Bu basış kayda yazılamadı.
```

- Bağlantı yetki istemez. Bu yüzden pasif durumu yoktur.
- Bağlantı yeni sekmede açılır. Her basış kayıt isteği gönderir.
- Bekleme durumu yoktur. Bağlantı kayıt yanıtını beklemez.
- Kayıt yazılamazsa uyarı çıkar. Uyarı 2.6 bölümündedir.
- Kayıt yazıldıysa ekranda bir şey değişmez.
- Kökün Paperclip işi yoksa bağlantı hiç görünmez.

### 4.9 GitHub'da aç

Bu bağlantı kök PR'ı ya da kök depoyu GitHub'da açar.

```text
Etkin:
GitHub'da aç

Pasif:
Bu durum yoktur.

İstek gönderildi:
Bu durum yoktur.

Sonuç geldi:
Bu basış kayda yazılamadı.
```

- Bağlantı yetki istemez. Bu yüzden pasif durumu yoktur.
- Bağlantı yeni sekmede açılır. Her basış kayıt isteği gönderir.
- Bekleme durumu yoktur. Bağlantı kayıt yanıtını beklemez.
- Kayıt yazılamazsa uyarı çıkar. Uyarı 2.6 bölümündedir.
- Kayıt yazıldıysa ekranda bir şey değişmez.
- Kökü GitHub'da olmayan engelde bağlantı hiç görünmez.

## 5. Dört sonucun ekran metni

Sonuç, Team SAFe RTE ajanının isteğe verdiği yanıttır. Dört sonuç vardır.

### 5.1 Dört sonuç

| Sonuç | Ekran yazısı | Kutunun rengi |
| --- | --- | --- |
| `done` | Eyleme göre değişir. Örneğin “Ajan uyandırıldı.” Yazılar 5.2 bölümündedir. | Zemin `--sb-good-bg`, yazı `--sb-good`. |
| `skipped_state_changed` | “Eylem yapılmadı. Durum siz bastıktan sonra değişti. Bu eylem artık gerekli değil.” | Zemin `--sb-surface-3`, yazı `--sb-ink-2`. |
| `denied` | “İstek reddedildi. Paperclip ya da bir kural bu eylemi yasakladı.” Altında ret kodunun cümlesi yazar. Cümleler 5.3 bölümündedir. | Zemin `--sb-warn-bg`, yazı `--sb-warn`. |
| `failed` | “Eylem hata verdi.” Altında nedeni yazar. | Zemin `--sb-bad-bg`, yazı `--sb-bad`. |

- Sonuç yalnız renkle anlatılmaz. Her sonucun ilk cümlesi farklıdır.
- Her sonucun altında sonucun saati yazar.
- Dört sonuçta da düğme yeniden etkin olur. Tek istisna 4.5 bölümündedir.

### 5.2 `done` sonucunun yazıları

| Düğme | `done` sonucunda ekran yazısı |
| --- | --- |
| “Eskalasyonu başlat” | “Eskalasyon bir sonraki basamağa geçti.” |
| “Sahibine ver” | “Kök iş sahibine verildi.” |
| “Başka ajana ver” | “Kök iş verildi.” |
| “Ajanı uyandır” | “Ajan uyandırıldı.” |
| “Müşteriye sor” | “Soru kartı açıldı. Soruyu müşteriye orkestratör iletir.” |
| “Kaizen adayı yap” | “Engel Kaizen adayına eklendi.” |
| “Kök nedeni kaydet” | “Kök neden kaydedildi.” |

“Başka ajana ver” düğmesinde iş başka takımın PO ajanına gitmiş olabilir. O zaman yazı değişir.

- Ekran bunu son istekteki `redirect_reason` alanından anlar.
- `redirect_reason` değeri `cross_team_po` ise iş PO ajanına gitmiştir.
- İşi alan ajanın adı `effective_target_agent_name` alanındadır.
- O zaman ekran iki cümle yazar. Örneğin “Kök iş Team A PO ajanına verildi.”
- İkinci cümle “Çünkü seçtiğiniz ajan başka takımda.” cümlesidir.
- Ajan adı gelmezse genel yazı kalır. Genel yazı “Kök iş verildi.” yazısıdır.
- `redirect_reason` değeri `null` ise de genel yazı kalır.
- Ekran ajan adını olduğu gibi yazar. Ekran ada ek getirmez.

320 CSS px genişlikte bu sonuç şöyle görünür:

```text
[ Başka ajana ver          ]
Kök iş Team A PO ajanına
verildi.
Çünkü seçtiğiniz ajan başka
takımda.
29 Kasım 2026 Pazar, 14:05
```

### 5.3 `denied` sonucunun beş ret kodu

Ret kodu, isteğin neden reddedildiğini anlatan kısa addır. Kod son istekteki `reason_code` alanında gelir.

Ekran yazıyı koda göre seçer. Beş kod vardır.

| `reason_code` | Ekran cümlesi | Reddeden |
| --- | --- | --- |
| `not_authorized` | “İstek reddedildi. Bu eylem için yetkiniz yok.” | Backend |
| `target_paused` | “Ajan durdurulmuş.” | Team SAFe RTE ajanı |
| `target_not_found` | “Ajan bu şirkette bulunamadı.” | Team SAFe RTE ajanı |
| `paperclip_rejected` | “Paperclip bu isteği kabul etmedi.” | Team SAFe RTE ajanı |
| `rule_forbidden` | “Bir takım kuralı bu eyleme izin vermiyor.” | Team SAFe RTE ajanı |

- `not_authorized` kodunda kutuda yalnız tablodaki yazı yazar.
- Öbür dört kodda ilk satır genel ret yazısıdır.
- Genel ret yazısı “İstek reddedildi. Paperclip ya da bir kural bu eylemi yasakladı.” yazısıdır.
- İkinci satırda kodun cümlesi yazar. Cümlenin başında “Neden:” yazar.
- Üçüncü satırda “Yasak kalkınca yeni bir istek açabilirsiniz.” yazar.
- Ekran tanımadığı kodda yalnız genel ret yazısını yazar. Kod hiç gelmezse de böyle yapar.
- Ekran kodun kendisini göstermez. Örneğin ekranda `target_paused` yazmaz.
- Reddedilen istek kendiliğinden yeniden denenmez.
- Örneğin durdurulmuş ajanı uyandırma isteği reddedilir. Ajanı yeniden başlatmayı bir insan yapar.

320 CSS px genişlikte `target_paused` kodu şöyle görünür:

```text
[ Ajanı uyandır            ]
İstek reddedildi. Paperclip
ya da bir kural bu eylemi
yasakladı.
Neden: Ajan durdurulmuş.
Yasak kalkınca yeni bir
istek açabilirsiniz.
29 Kasım 2026 Pazar, 14:05
```

### 5.4 `failed` sonucunun nedeni

- İlk satırda “Eylem hata verdi.” yazar.
- İkinci satırda neden yazar. Örneğin “Neden: Paperclip yanıt vermedi.”
- Nedeni Team SAFe RTE ajanı yazar. Neden son istekteki `reason` alanında gelir.
- Ekran nedeni olduğu gibi gösterir. Neden en çok 500 karakter olur.
- Neden gelmediyse ikinci satırda “Neden yazılmadı.” yazar.
- Üçüncü satırda “Yeni bir istek açabilirsiniz.” yazar.
- Uzun neden kelimeler arasından alt satıra iner.

320 CSS px genişlikte `failed` sonucu şöyle görünür:

```text
[ Sahibine ver             ]
Eylem hata verdi.
Neden: Paperclip yanıt
vermedi.
Yeni bir istek açabilirsiniz.
29 Kasım 2026 Pazar, 14:05
```

### 5.5 Sonuç kutusunun görünümü

- Sonuç kutusu düğmenin hemen altında durur. Aradaki boşluk `--sb-space-1` olur.
- Kutunun iç boşluğu `--sb-space-2` olur. Köşe yuvarlaklığı `--sb-radius-inner` olur.
- Kutunun çevresinde kenarlık yoktur.
- Kutunun kenarına renkli vurgu çizgisi konmaz. Sonucu zemin tonu ve yazı anlatır.
- Sonuç yazısının yazı boyutu `--sb-fs-sm` olur.
- Saatin yazı boyutu `--sb-fs-sm` olur. Saat kutunun yazı rengini kullanır.
- Kutu düğmeyle aynı genişliktedir.

### 5.6 “İstek gönderilemedi” bir sonuç değildir

- İstek uca hiç ulaşmayabilir. Örneğin ağ bağlantısı kopmuştur.
- Bu durumda istek açılmamıştır. Deftere de bir şey yazılmamıştır.
- Ekran “İstek gönderilemedi. Yeniden deneyin.” yazar.
- Bu yazı sonuç kutusu değildir. Yazı düğmenin altında, `--sb-bad` renginde durur.
- Düğme hemen yeniden etkin olur.

## 6. “Müşteriye sor” soru kutusu

Soru kutusu, kullanıcının sorusunu yazdığı küçük formdur.

Bu düğme müşteriye doğrudan mesaj atmaz. Düğme orkestratöre bir soru kartı açtırır. Orkestratör, müşteriyle konuşan ana ajandır.

### 6.1 Kutu nasıl açılır?

- Kullanıcı “Müşteriye sor” düğmesine basar. Kutu düğmenin hemen altında açılır.
- Kutu açıkken düğme `aria-expanded="true"` taşır. Düğme `aria-controls` ile kutuya bağlanır.
- Kutu açılınca klavye odağı yazı alanına geçer.
- Aynı anda yalnız bir kutu açık olur. Yeni kutu açılınca eski kutu kapanır.
- Kapanan kutudaki yazı silinmez. Kullanıcı kutuyu yeniden açınca yazıyı görür.

### 6.2 Kutunun parçaları

Kutu yukarıdan aşağıya altı parçadan oluşur:

1. Yazı alanının adı. Ad “Sorunuz” olur.
2. Yazı alanı.
3. Yazı alanının altındaki not. Notun metni 6.4 bölümündedir.
4. Sayaç. Sayaç kalan karakteri yazar. Kuralı 6.5 bölümündedir.
5. “Soruyu gönder” düğmesi.
6. “Vazgeç” düğmesi.

320 CSS px genişlikte kutu şöyle görünür:

```text
[ Müşteriye sor            ]

  Sorunuz
  +----------------------+
  |                      |
  |                      |
  |                      |
  |                      |
  +----------------------+
  Soru müşteriye gitmez.
  Orkestratöre soru kartı
  açılır.
  1000 karakter kaldı.

  [ Soruyu gönder        ]
  [ Vazgeç               ]
```

### 6.3 Yazı alanı

- Yazı alanı `textarea` öğesidir. Alan dört satır yüksekliğinde başlar.
- Alanın adı `label` öğesidir. Ad alana bağlıdır.
- Adın yazı boyutu `--sb-fs-sm`, rengi `--sb-ink-2` olur.
- Alandaki yazının boyutu `--sb-fs-md`, rengi `--sb-ink` olur.
- Alanın zemini `--sb-surface` olur.
- Alanın çevresinde ince bir çizgi vardır. Bu çizgi form alanının sınırıdır.
- Çizginin rengi `--sb-axis`, kalınlığı `--sb-line-w` olur.
- Alanın köşesi düzdür. Çünkü odak çizgisi alanın alt köşelerine değer.
- Alanın iç boşluğu `--sb-space-3` olur.
- Alan kutunun bütün genişliğini kaplar.
- Alanda örnek yazı durmaz. Açıklamayı alanın adı ve not verir.
- Kullanıcı alanı yalnız aşağıya doğru büyütebilir.

### 6.4 Not

- Not her zaman görünür. Not yazı alanının hemen altındadır.
- Notun metni şudur: “Soru müşteriye gitmez. Orkestratöre soru kartı açılır.”
- Notun yazı boyutu `--sb-fs-sm`, rengi `--sb-ink-2` olur.
- Yazı alanı `aria-describedby` ile nota bağlanır. Ekran okuyucu notu okur.
- Not ile yazı alanı arasındaki boşluk `--sb-space-2` olur.

### 6.5 Sayaç

Sayaç, kullanıcının daha kaç karakter yazabileceğini gösteren yazıdır.

- Soru en çok 1000 karakter olabilir. Sınırı backend koyar.
- Sınır ayrıntı yanıtında gelir. “Müşteriye sor” düğmesi `question_max_chars` alanını taşır.
- Ekran sayacı bu alandan kurar. Ekran 1000 sayısını kendi koduna yazmaz.
- Sayaç notun hemen altında durur. Aradaki boşluk `--sb-space-1` olur.
- Sayaç kalan karakteri yazar. Örneğin “880 karakter kaldı.”
- Kutu boşken sayaç “1000 karakter kaldı.” yazar.
- Sayacın yazı boyutu `--sb-fs-sm`, rengi `--sb-ink-2` olur.
- Sayaç 320 CSS px genişlikte taşmaz. Sayaç tek kısa cümledir ve gerekirse alt satıra iner.
- Sayaç kutunun bütün genişliğini kullanır. Sayaç yazı alanının içine binmez.
- Ekran baştaki ve sondaki boşluğu saymaz. Backend de böyle sayar.
- Yazı alanı `aria-describedby` ile sayaca da bağlanır. Ekran okuyucu alana gelince sayacı okur.
- Ekran okuyucu her harfte sayacı okumaz. Böylece yazarken ses kesilmez.
- Kalan karakter 0 olunca sayaç “Yer kalmadı.” yazar.
- Sınır aşılınca sayaç fazla karakteri yazar. Örneğin “Sorunuz 12 karakter uzun.”
- O zaman sayacın rengi `--sb-bad` olur. Sayaç yalnız renkle anlatılmaz, yazısı da değişir.
- Ekran fazla yazıyı kendiliğinden kesmez. Çünkü kullanıcı yazısının silindiğini fark etmeyebilir.
- Uç `question_max_chars` alanını vermezse sayaç görünmez. O zaman sınırı yalnız backend denetler.

Sınır aşılınca kutu şöyle görünür:

```text
  Soru müşteriye gitmez.
  Orkestratöre soru kartı
  açılır.
  Sorunuz 12 karakter uzun.

  [ Soruyu gönder        ]
  [ Vazgeç               ]
```

### 6.6 Kutunun düğmeleri

- “Soruyu gönder” asıl düğmedir. Zemini `--sb-ink`, yazısı `--sb-page` olur.
- “Vazgeç” ikinci düğmedir. Zemini yoktur, yazısı `--sb-link` olur.
- İki düğmenin dokunma yüksekliği en az `--sb-hit` olur. Köşeleri düzdür.
- Telefonda iki düğme alt alta durur. “Soruyu gönder” üstte durur.
- Geniş kutuda iki düğme yan yana durur. Sığmazsa alt alta iner.
- İki düğme arasındaki boşluk `--sb-space-2` olur.

### 6.7 Boş soru

- Kullanıcı boş soruyla “Soruyu gönder” düğmesine basabilir.
- O zaman ekran uca istek atmaz. Yazı alanının altında “Soruyu yazın.” yazar.
- Bu yazının rengi `--sb-bad`, yazı boyutu `--sb-fs-sm` olur.
- Yazı alanı `aria-invalid="true"` taşır. Alanın çizgisinin rengi `--sb-bad` olur.
- Klavye odağı yazı alanına döner.
- Kullanıcı yazmaya başlayınca hata yazısı kalkar.
- “Soruyu gönder” düğmesi boş soruda pasif yapılmaz. Çünkü nedensiz pasif düğme anlaşılmaz.

### 6.8 Uzun soru

- Kullanıcı sınırı aşan soruyla “Soruyu gönder” düğmesine basabilir.
- O zaman ekran uca istek atmaz.
- Yazı alanının altında “Soru en çok 1000 karakter olabilir. Soruyu kısaltın.” yazar.
- Cümledeki sayı `question_max_chars` alanından gelir.
- Bu yazının rengi `--sb-bad`, yazı boyutu `--sb-fs-sm` olur.
- Yazı alanı `aria-invalid="true"` taşır. Alanın çizgisinin rengi `--sb-bad` olur.
- Klavye odağı yazı alanına döner. Yazılan soru silinmez.
- Soru sınırın altına inince hata yazısı kalkar.
- Son kararı backend verir. Ekranın sayımı ile backend'in sayımı farklı çıkabilir.
- Backend uzun soruyu reddederse yanıtta `question_too_long` değeri gelir. Ekran yine aynı hata cümlesini yazar.
- Backend boş soruyu reddederse yanıtta `question_empty` değeri gelir. Ekran “Soruyu yazın.” yazar.
- Bu iki rette kutu açık kalır. İstek açılmamıştır ve sonuç kutusu görünmez.

### 6.9 Gönderince ne olur?

1. Kullanıcı “Soruyu gönder” düğmesine basar.
2. Ekran uca tek istek atar. Soru isteğin `question_text` alanında gider.
3. Kutu kapanır.
4. Odak kutuyu açan düğmeye döner.
5. Düğmenin altında “İstek gönderildi. Sonuç bekleniyor.” yazar.
6. Sonuç gelince 4.5 bölümündeki yazı görünür.

- İstek uca ulaşamazsa kutu açık kalır. Yazılan soru silinmez.
- O zaman kutunun düğmelerinin üstünde “İstek gönderilemedi. Yeniden deneyin.” yazar.
- Uç yeni kart açmayıp ilk isteği dönebilir. O zaman ekran ilk isteğin durumunu gösterir.
- Sorunun metni deftere yazılmaz. Ekran metni tarayıcıda da saklamaz.

### 6.10 Kutu nasıl kapanır?

- “Vazgeç” düğmesi kutuyu kapatır.
- Escape tuşu kutuyu kapatır.
- Kullanıcı “Müşteriye sor” düğmesine yeniden basınca da kutu kapanır.
- Odak kutuyu açan düğmeye döner.
- Kutu kapanınca uca istek gitmez.

### 6.11 Kutunun yüzeyi

- Kutunun zemini `--sb-surface` olur. İç boşluğu `--sb-space-3` olur.
- Kutunun köşe yuvarlaklığı `--sb-radius-inner` olur.
- Kutunun çevresinde kenarlık yoktur. Kutuda gölge de yoktur.
- Kutunun kenarına renkli vurgu çizgisi konmaz.
- Kutu ile açan düğme arasındaki boşluk `--sb-space-2` olur.
- Bu yüzey kuralları üç kutu için de aynıdır.

## 7. “Kök nedeni kaydet” kod seçme kutusu

Kök neden kodu, engelin nedenini anlatan kısa addır. Örneğin `gate.propr_access` kodu “ProPR bu depoya erişemiyor.” demektir.

Kod yalnız sözlükten seçilir. Sözlük, izin verilen kodların listesidir.

### 7.1 Kutu nasıl açılır?

- Kullanıcı “Kök nedeni kaydet” düğmesine basar. Kutu düğmenin hemen altında açılır.
- Kutu açıkken düğme `aria-expanded="true"` taşır.
- Kutu açılınca klavye odağı kod listesine geçer.
- Sözlüğü `GET /api/root-causes` ucu verir. Bu ucu AJA-2710 işi yazar.
- Engel özelliği ikinci bir sözlük ucu yazmaz. Ekran kod listesini kendisi tutmaz.
- Sözlük gelene kadar kutuda “Kodlar yükleniyor.” yazar.
- Sözlük okunamazsa kutuda “Kodlar okunamadı.” yazar. Altında “Yeniden dene” düğmesi durur.

### 7.2 Kutunun parçaları

Kutu yukarıdan aşağıya beş parçadan oluşur:

1. Listenin adı. Ad “Kök neden kodu” olur.
2. Kod listesi.
3. Listenin altındaki not. Notun metni 7.6 bölümündedir.
4. “Kaydet” düğmesi.
5. “Vazgeç” düğmesi.

320 CSS px genişlikte kutu şöyle görünür:

```text
[ Kök nedeni kaydet        ]

  Kök neden kodu
  +----------------------+
  | Kapı                 |
  |                      |
  | ProPR bu depoya      |
  | erişemiyor.          |
  | gate.propr_access    |
  | Şimdiki kod, seçili  |
  |                      |
  | PR birleşmeye hazır  |
  | ama ProPR            |
  | birleştirmedi.       |
  | gate.propr_merge_    |
  | stalled              |
  |                      |
  | Bağımlılık           |
  |                      |
  | Beklenen iş iptal    |
  | edildi.              |
  | dep.broken_cancelled |
  +----------------------+
  Kod yalnız bu listeden
  seçilir. Ayrıntıyı
  Paperclip işinde yoruma
  yazın.

  [ Kaydet               ]
  [ Vazgeç               ]
```

### 7.3 Kod listesi

- İşletim sisteminin açılır menüsü kullanılmaz.
- Liste kutunun içinde açık durur. Liste ayrı bir açılır panel değildir.
- Liste `role="listbox"` taşır. Her kod `role="option"` taşır.
- Listenin adı “Kök neden kodu” olur. Liste `aria-labelledby` ile ada bağlanır.
- Listede tek kod seçilir.
- Serbest metin alanı yoktur. Kullanıcı kod yazamaz, yalnız seçer.
- Liste kendi içinde dikey kayar. Listenin yüksekliği `--sb-picker-max-h` değerini geçmez.
- Listenin çevresinde ince bir çizgi vardır. Rengi `--sb-axis`, kalınlığı `--sb-line-w` olur.
- Listenin zemini `--sb-surface` olur. Listenin köşesi düzdür.

### 7.4 Bir seçeneğin görünümü

- Her seçenek iki satırdır. Üstte kodun cümlesi, altta kod yazar.
- Cümlenin yazı boyutu `--sb-fs-sm`, rengi `--sb-ink` olur.
- Kodun yazı boyutu `--sb-fs-sm`, rengi `--sb-ink-2` olur. Kod sabit genişlikli yazı tipiyle yazar.
- Seçeneğin dokunma yüksekliği en az `--sb-hit` olur. İç boşluğu `--sb-space-3` olur.
- Seçeneğin köşesi düzdür.
- Seçili seçeneğin zemini `--sb-surface-3`, cümlesinin kalınlığı `--sb-fw-strong` olur.
- Seçili seçenek yalnız renkle anlatılmaz. Seçeneğin altında “Seçili” yazar.
- Seçili seçenek `aria-selected="true"` taşır.
- Engelin bugünkü kodu başta seçilidir. Bu seçenekte “Şimdiki kod” yazar.
- Fare seçeneğin üstündeyken zemin `--sb-surface-2` olur.
- Uzun kod yalnız nokta ve alt çizgiden sonra bölünür.

### 7.5 Kod grupları

- Kodlar gruba göre gruplanır. Grup, kodun noktadan önceki parçasıdır.
- Her kod grubunu `family` alanında taşır. Örneğin `gate.propr_access` kodunun grubu `gate` olur.
- Her grubun bir başlığı vardır. Grup `role="group"` taşır ve başlığıyla adlanır.
- Grup başlığının yazı boyutu `--sb-fs-sm`, kalınlığı `--sb-fw-strong`, rengi `--sb-ink-2` olur.
- Grup başlığı seçilemez.
- Grupları sözlük yanıtındaki `groups` listesi verir.
- Grubun Türkçe adı `label` alanından gelir. Örneğin `gate` grubunun adı “Kapı” olur.
- `groups` listesi ekrandaki sırayla gelir. Ekran grupları yeniden sıralamaz.
- Kodlar da ekrandaki sırayla gelir. Ekran kodları da yeniden sıralamaz.
- `label` alanı boş gelirse başlıkta `family` değeri yazar. Örneğin `gate` yazar.
- İki grup arasındaki boşluk `--sb-space-3` olur.

### 7.6 Kaydetme

1. Kullanıcı listeden bir kod seçer.
2. Kullanıcı “Kaydet” düğmesine basar.
3. Ekran uca tek istek atar.
4. Kutu kapanır.
5. Odak kutuyu açan düğmeye döner.
6. Düğmenin altında önce “Kaydediliyor.” yazar.
7. Sonra “Kök neden kaydedildi.” yazar.

- Kod seçmek tek başına kaydetmez. Kaydı “Kaydet” düğmesi yapar.
- Listenin altındaki notta iki cümle yazar.
- İlk cümle “Kod yalnız bu listeden seçilir.” cümlesidir.
- İkinci cümle “Ayrıntıyı Paperclip işinde yoruma yazın.” cümlesidir.
- Notun yazı boyutu `--sb-fs-sm`, rengi `--sb-ink-2` olur.
- Kullanıcı kod seçmeden “Kaydet” düğmesine basarsa “Bir kod seçin.” yazar.
- Bu yazının rengi `--sb-bad`, yazı boyutu `--sb-fs-sm` olur.
- Kullanıcı aynı kodu yeniden kaydedebilir. Bu yeni bir kayıt açar.
- Kaydedince ayrıntıdaki “Kök neden kaydı” parçası yeni kodu gösterir.
- “Kaydet” ve “Vazgeç” düğmelerinin görünümü 6.6 bölümündeki görünümdür.

### 7.7 Kutu nasıl kapanır?

- “Vazgeç” düğmesi kutuyu kapatır.
- Escape tuşu kutuyu kapatır.
- Odak kutuyu açan düğmeye döner.
- Kutu kaydetmeden kapanırsa kod değişmez.

## 8. “Başka ajana ver” ajan seçme kutusu

Bu düğme kök işi seçilen ajana verir. Bu yüzden kullanıcı önce bir ajan seçer.

Kaynak tasarım bu kutuyu çizmedi. Bu belge kutuyu kod seçme kutusuyla aynı kalıpta çizer.

Ajan listesini `GET /api/blockers/{blocker_id}/assignable-agents` ucu verir. Ekran ajan listesini kendisi tutmaz.

### 8.1 Kutunun parçaları

Kutu yukarıdan aşağıya beş parçadan oluşur:

1. Listenin adı. Ad “İşi alacak ajan” olur.
2. Ajan listesi.
3. Listenin altındaki not. Notun metni 8.3 bölümündedir.
4. “İşi ver” düğmesi.
5. “Vazgeç” düğmesi.

320 CSS px genişlikte kutu şöyle görünür:

```text
[ Başka ajana ver          ]

  İşi alacak ajan
  +----------------------+
  | Team B               |
  |                      |
  | Team B Backend       |
  | Developer            |
  | Seçili               |
  |                      |
  | Team B UX Developer  |
  |                      |
  | Team A               |
  |                      |
  | Team A Backend       |
  | Developer            |
  +----------------------+
  Ajan başka takımdaysa iş
  o takımın PO ajanına
  verilir.

  [ İşi ver              ]
  [ Vazgeç               ]
```

### 8.2 Ajan listesi

- Liste `role="listbox"` taşır. Her ajan `role="option"` taşır.
- İşletim sisteminin açılır menüsü burada da kullanılmaz.
- Listenin görünümü 7.3 bölümündeki görünümdür.
- Seçeneğin görünümü 7.4 bölümündeki görünümdür. Burada seçenek yalnız ajanın adını yazar.
- Ajanlar takıma göre gruplanır. Grup başlığı takımın adıdır.
- Kök işin takımı en üstte durur.
- Sırayı uç verir. Ekran takımları ve ajanları yeniden sıralamaz.
- Durdurulmuş ajan listede görünmez. Çünkü durdurulmuş ajana iş verilmez.
- Kök işin şimdiki sahibi de listede görünmez. Çünkü iş zaten o ajandadır.
- Bu iki ajanı uç listeye koymaz. Ekran ajan elemez.
- Liste gelene kadar kutuda “Ajanlar yükleniyor.” yazar.
- Liste boş gelirse kutuda “İşi verecek başka ajan yok.” yazar. O zaman “İşi ver” düğmesi görünmez.
- Başta hiçbir ajan seçili değildir.
- Uzun ajan adı kelimeler arasından alt satıra iner.

### 8.3 İşi verme

1. Kullanıcı listeden bir ajan seçer.
2. Kullanıcı “İşi ver” düğmesine basar.
3. Ekran uca tek istek atar. Seçilen ajan isteğin `target_agent_id` alanında gider.
4. Kutu kapanır. Odak kutuyu açan düğmeye döner.
5. Düğmenin altında “İstek gönderildi. Sonuç bekleniyor.” yazar.

- Kullanıcı ajan seçmeden “İşi ver” düğmesine basarsa “Bir ajan seçin.” yazar.
- Listenin altındaki notta “Ajan başka takımdaysa iş o takımın PO ajanına verilir.” yazar.
- Notun yazı boyutu `--sb-fs-sm`, rengi `--sb-ink-2` olur.
- “Vazgeç” düğmesi ve Escape tuşu kutuyu kapatır.
- Ajan listesi okunamazsa kutuda “Ajanlar okunamadı.” yazar. Altında “Yeniden dene” düğmesi durur.
- Ajan liste açıldıktan sonra durdurulabilir. O zaman sonuç `denied` olur ve 5.3 bölümündeki yazı görünür.
- İş PO ajanına giderse sonuç yazısı değişir. Yazı 5.2 bölümündedir.

## 9. Tablet ve masaüstü görünümü

Rapor 768 CSS px genişlikte tabloya döner. Bunun kuralı `docs/design/engel-raporu.md` dosyasının 2.1 bölümündedir.

### 9.1 Düğmelerin yeri

- Tabloda ayrıntı iki sütundur. İlk üç parça solda, “Düğmeler” parçası sağda durur.
- Sağ sütunda düğmeler yine alt alta durur.
- Her düğme sağ sütunun genişliğini kaplar.
- Sol sütun iki pay, sağ sütun bir pay genişlik alır.
- Sağ sütun `--sb-actions-col-min` değerinden dar olmaz.
- Düğmenin genişliği `--sb-action-max-w` değerini geçmez.
- İki sütun arasındaki boşluk `--sb-space-5` olur.
- Durum yazısı, neden yazısı ve sonuç kutusu yine düğmenin altında durur.
- Kutular yine düğmenin altında, sağ sütunun içinde açılır.
- Kutu sayfanın üstüne binen bir pencere olmaz.

Tabloda ayrıntı şöyle görünür:

```text
Bekleyen işler                  Düğmeler

Doğrudan bekleyen işler (12)    [ Eskalasyonu başlat     ]
AJA-2297 Engel raporu ekranı    İstek gönderildi. Sonuç
                                bekleniyor.

Aşama geçmişi                   [ Sahibine ver           ]

1. Açıldı                       [ Başka ajana ver        ]
2. Sahiplendi
                                [ Ajanı uyandır          ]  soluk
Kök neden kaydı                 Bu eylem için yetkiniz yok.

ProPR bu depoya erişemiyor.     [ Müşteriye sor          ]
Bu nedeni kural verdi.
                                [ Kaizen adayı yap       ]

                                [ Kök nedeni kaydet      ]


                                Paperclip'te aç

                                GitHub'da aç
```

### 9.2 768 CSS px genişlikte düzen

- 768 CSS px genişlikte ayrıntı iki sütundur.
- Sağ sütun en dar halindedir. Yazılar alt satıra inebilir.
- Soru kutusu sağ sütuna sığar. Kutunun iki düğmesi alt alta inebilir.
- 769 CSS px genişlikte de düzen aynıdır.
- 767 CSS px genişlikte rapor listedir. Düğmeler 1. bölümdeki gibi durur.

### 9.3 1280 CSS px genişlikte düzen

- 1280 CSS px genişlikte de ayrıntı iki sütundur.
- Düğmeler genişlemez. Düğmenin genişliği `--sb-action-max-w` değerinde kalır.
- Sağ sütunda kalan boşluk boş kalır.
- Kutunun iki düğmesi yan yana durur.

### 9.4 Geniş ekranda taşma

- Ayrıntı, tablo kutusunun görünen genişliğini kaplar.
- Kullanıcı tabloyu yana kaydırınca ayrıntı ve düğmeler yerinde durur.
- Açık kutu tablo kutusunun dışına taşmaz.
- Sayfa yatay taşmaz.

## 10. Klavye odağı

Klavye odağı, klavyeyle gezen kullanıcının o an üstünde durduğu öğedir.

### 10.1 Odak nasıl görünür?

- Çevreleyen odak halkası kullanılmaz. Öğenin çevresine çerçeve çizilmez.
- Odaktaki düğmenin alt kenarında düz bir çizgi görünür.
- Çizginin rengi `--sb-accent`, kalınlığı `--sb-focus-width` olur.
- Çizgi öğenin içine çizilir. Çizgi öğenin yüksekliğini değiştirmez.
- Çizginin değdiği köşeler yuvarlak değildir. Bu yüzden düğmelerin köşesi düzdür.
- Odaktaki bağlantının metninin altı çizilir. Alt çizginin kalınlığı `--sb-focus-width` olur.
- Odaktaki yazı alanının alt kenarında aynı çizgi görünür.
- Odaktaki liste seçeneğinin alt kenarında aynı çizgi görünür.
- Çizgi ile zemin arasındaki renk farkı en az 3'e 1 olur.
- Bu kural asıl düğme için de geçerlidir. UX Developer farkı iki temada ölçer.
- Odak, seçili durumdan ayrıdır. Seçili kod zemin tonuyla, odaktaki kod çizgiyle görünür.
- Odak göstergesi başta kapalıdır. Göstergeyi Tab ve Shift+Tab tuşları açar.
- Sayfada bu davranış zaten vardır. Düğmeler yeni ayar eklemez.

### 10.2 Klavyeyle gezinme sırası

1. Tab tuşu önce ilk eylem düğmesine gider.
2. Tab tuşu sonra sıradaki eylem düğmesine gider.
3. Bir kutu açıksa Tab tuşu düğmeden sonra kutunun içine girer.
4. Tab tuşu son eylem düğmesinden sonra “Paperclip'te aç” bağlantısına gider.
5. Tab tuşu sonra “GitHub'da aç” bağlantısına gider.

- Gezinme sırası ekrandaki sırayla aynıdır.
- Pasif düğme de odak alır. Böylece klavye kullanıcısı nedeni duyar.
- Enter ve Boşluk tuşları odaktaki düğmeyi çalıştırır.
- Enter ve Boşluk tuşları pasif düğmede hiçbir şey yapmaz.
- Kapalı kutunun içindeki öğeler odak almaz.
- Yazı alanında Enter tuşu yeni satır açar. Enter tuşu soruyu göndermez.

### 10.3 Listede klavye

- Kod listesi ve ajan listesi tek bir Tab durağıdır.
- Aşağı ok tuşu sıradaki seçeneğe gider. Yukarı ok tuşu önceki seçeneğe gider.
- Home tuşu ilk seçeneğe gider. End tuşu son seçeneğe gider.
- Kullanıcı bir harf yazınca odak o harfle başlayan seçeneğe gider.
- Enter ve Boşluk tuşları odaktaki seçeneği seçer.
- Ok tuşuyla gezmek seçimi değiştirmez. Seçimi Enter ya da Boşluk tuşu değiştirir.
- Odaktaki seçenek listenin görünen alanına kendiliğinden kayar.
- Liste `aria-activedescendant` ile odaktaki seçeneği bildirir.

### 10.4 Kutuda odak

- Kutu açılınca odak kutunun ilk alanına geçer.
- Escape tuşu açık kutuyu kapatır. Odak kutuyu açan düğmeye döner.
- Kutu açıkken Escape tuşu yalnız kutuyu kapatır. Ayrıntı açık kalır.
- Kutu kapalıyken Escape tuşu ayrıntıyı kapatır. Bu kural rapor tasarımındadır.
- Kutu odağı içinde tutmaz. Tab tuşu kutudan sonra sıradaki düğmeye geçer.
- Veri yenilenince açık kutu açık kalır. Yazılan soru ve seçilen kod silinmez.
- Veri yenilenince odak aynı öğede kalır.

### 10.5 Zorlanmış renk modu

Zorlanmış renk modu, işletim sisteminin renkleri kendi seçtiği yüksek karşıtlık modudur.

- Bu modda sayfanın var olan kuralı geçerlidir. Kural `forced-colors: active` sorgusuna bağlıdır.
- Düğmeler bu mod için yeni kural eklemez.
- Pasif düğme bu modda da neden yazısıyla anlaşılır.
- Sonuç kutusu bu modda da ilk cümlesiyle anlaşılır.

## 11. Tasarım tokenları

Token, bir renge ya da ölçüye verilen addır. Kod değeri değil bu adı kullanır.

Bu belgede sabit renk ve sabit boşluk yazmaz. Bütün değerler aşağıdaki tokenlardan gelir.

### 11.1 Var olan tokenlar

Bu tokenlar `frontend/src/shell/tokens.css` dosyasında tanımlıdır. UX Developer bu tokenları aynen kullanır.

| Token | Ne için kullanılır? |
| --- | --- |
| `--sb-page` | Asıl düğmenin yazısı. |
| `--sb-surface` | Eylem düğmesinin, kutunun, yazı alanının ve listenin zemini. |
| `--sb-surface-2` | Ayrıntının zemini. Fare altındaki liste seçeneği. |
| `--sb-surface-3` | Fare altındaki düğme. Seçili seçenek. `skipped_state_changed` kutusunun zemini. |
| `--sb-ink` | Düğme yazısı, alandaki yazı, kodun cümlesi ve asıl düğmenin zemini. |
| `--sb-ink-2` | Neden yazısı, durum yazısı, not, alan adı ve kod. |
| `--sb-muted` | Pasif düğmenin yazısı. “Bu engel için yapılacak eylem yok.” yazısı. |
| `--sb-link` | İki bağlantı ve “Vazgeç” düğmesi. |
| `--sb-accent` | Odak çizgisi. |
| `--sb-focus-width` | Odak çizgisinin ve odak alt çizgisinin kalınlığı. |
| `--sb-axis` | Yazı alanının ve listenin sınır çizgisi. |
| `--sb-good` | `done` sonucunun yazısı. |
| `--sb-good-bg` | `done` kutusunun zemini. |
| `--sb-warn` | `denied` sonucunun yazısı. |
| `--sb-warn-bg` | `denied` kutusunun zemini. |
| `--sb-bad` | `failed` sonucunun yazısı. Hata yazıları. Hatalı alanın çizgisi. Kayıt uyarısı. |
| `--sb-bad-bg` | `failed` kutusunun zemini. |
| `--sb-space-1` | Düğme ile durum yazısının arası. |
| `--sb-space-2` | İki düğmenin arası. Sonuç kutusunun iç boşluğu. Kutu ile düğmenin arası. |
| `--sb-space-3` | Düğmenin, kutunun, alanın ve seçeneğin iç boşluğu. İki grubun arası. |
| `--sb-space-4` | Eylem düğmeleri ile bağlantıların arası. |
| `--sb-space-5` | Tabloda iki sütunun arası. |
| `--sb-radius-inner` | Sonuç kutusunun ve üç kutunun köşe yuvarlaklığı. |
| `--sb-hit` | Düğmenin, bağlantının ve seçeneğin en az dokunma yüksekliği. |
| `--sb-fs-sm` | Düğmeler, bağlantılar, durum yazıları, notlar ve seçenekler. |
| `--sb-fs-md` | Yazı alanındaki yazı. |
| `--sb-dur` | Zemin tonu ve kutu geçişinin süresi. |
| `--sb-ease` | Zemin tonu ve kutu geçişinin eğrisi. |

### 11.2 Yeni tokenlar

Bu tokenlar sayfada henüz yoktur. UX Developer bu tokenları sayfanın kök token listesine ekler.

Yeni tokenların adı `--sb-` ile başlar. Sayfadaki bütün tokenlar da böyle başlar.

İlk üç token `docs/design/engel-raporu.md` dosyasında da geçer. İki ekran aynı tokenı kullanır.

| Token | Ne için kullanılır? | Başlangıç değeri |
| --- | --- | --- |
| `--sb-fw-medium` | Düğme yazısının kalınlığı. | Sayfadaki bugünkü orta kalınlık. |
| `--sb-fw-strong` | Seçili seçeneğin ve grup başlığının kalınlığı. | Sayfadaki bugünkü başlık kalınlığı. |
| `--sb-line-w` | Yazı alanının ve listenin sınır çizgisinin kalınlığı. | Sayfadaki bugünkü ince çizginin kalınlığı. |
| `--sb-action-max-w` | Düğmenin ve kutunun en büyük genişliği. | 360 CSS px |
| `--sb-actions-col-min` | Tabloda “Düğmeler” sütununun en küçük genişliği. | 280 CSS px |
| `--sb-picker-max-h` | Kod listesinin ve ajan listesinin en büyük yüksekliği. | Altı seçeneğin yüksekliği. |
| `--sb-notice-hold` | Kayıt uyarısının ekranda kalma süresi. | 6 saniye |

Son dört değer başlangıç değeridir. UX Developer değerleri gerçek içerikle dener ve gerekirse değiştirir.

### 11.3 Token kuralları

- Düğmelerin kodunda sabit renk, sabit boşluk ve sabit yazı boyutu yazmaz.
- Koyu tema aynı token adlarını kullanır. Düğmeler koyu tema için ayrı kural yazmaz.
- Görünen düğme boyutu ile dokunma alanı ayrıdır. Dokunma alanını `--sb-hit` tokenı verir.
- En küçük yazı boyutu tokenı `--sb-fs-sm` tokenıdır. Düğmeler bundan küçük yazı kullanmaz.
- Renk çiftleri WCAG 2.2 AA karşıtlık ölçüsünü tutar. UX Developer bunu iki temada ölçer.
- Asıl düğme `--sb-accent` zemini kullanmaz. Çünkü o zeminde küçük yazı yeterince seçilmez.
- Pasif düğmenin yazısı soluktur. Bu yüzden neden yazısı `--sb-ink-2` rengiyle yazar.

## 12. Hareket

- Düğmelerde iki hareket vardır: düğme zemininin ton geçişi ve kutunun açılması.
- İki hareketin süresi `--sb-dur`, eğrisi `--sb-ease` olur.
- Kutunun açılması ve kapanması aynı süreyi kullanır.
- `aria-expanded` ve `aria-disabled` değerleri hemen değişir. Bu değişim hareketi beklemez.
- Durum yazısı ve sonuç kutusu hemen görünür. Yazı kayarak ya da solarak gelmez.
- Odak çizgisi geçişsiz, hemen görünür.
- Bekleme sırasında dönen simge ve yanıp sönen yazı yoktur.
- Kullanıcı az hareket isterse sayfa `--sb-dur` değerini sıfırlar. Bu kural sayfada vardır.
- Sonuç gelince düğmeler kayarak yer değiştirmez.
- Kayıt uyarısı hemen görünür ve hemen kapanır. Uyarı solarak gelmez.
- `--sb-notice-hold` bir hareket süresi değildir. Kullanıcı az hareket isterse bu süre sıfırlanmaz.

## 13. Denenecek ekranlar

Team B QA bu ekranları sahte veriyle dener. Canlı veri kullanılmaz.

| Genişlik | Beklenen düzen |
| --- | --- |
| 320 CSS px | Düğmeler alt alta. Sayfa yatay taşmaz. |
| 360 CSS px | Düğmeler alt alta. Sayfa yatay taşmaz. |
| 375 CSS px | Düğmeler alt alta. Sayfa yatay taşmaz. |
| 390 CSS px | Düğmeler alt alta. Sayfa yatay taşmaz. |
| 767 CSS px | Liste. Düğmeler `--sb-action-max-w` değerini geçmez. |
| 768 CSS px | Tablo. Düğmeler sağ sütunda. |
| 769 CSS px | Tablo. Düğmeler sağ sütunda. |
| 1280 CSS px | Tablo. Düğmeler sağ sütunda. Sayfa yatay taşmaz. |

Yan çevrilmiş telefon da denenir. Yükseklik 480 CSS px altındaysa rapor liste olur.

Her genişlikte şu on üç durum denenir:

1. Dokuz düğmenin hepsi etkin.
2. Yedi eylem düğmesi pasif. Her birinin altında neden yazıyor.
3. “GitHub'da aç” ve “Ajanı uyandır” görünmüyor.
4. Bir düğme “İstek gönderildi” durumunda.
5. Dört sonucun her biri bir düğmenin altında.
6. Soru kutusu açık ve boş soru hatası görünüyor.
7. Kod seçme kutusu açık ve bir kod seçili.
8. Ajan seçme kutusu açık.
9. İstek gönderilemedi yazısı görünüyor.
10. Beş ret kodunun her biri bir düğmenin altında. Tanınmayan bir kod da deneniyor.
11. “Başka ajana ver” sonucunda iş PO ajanına gitmiş.
12. Soru kutusunda sayaç görünüyor ve soru sınırdan uzun.
13. Ajan seçme kutusunda liste boş.
14. Bir bağlantının altında kayıt uyarısı görünüyor.
15. Kayıt uyarısı kendiliğinden kapandı ve odak bağlantıda kaldı.

Denemede şu içerikler de kullanılır:

- en uzun kök neden kodu,
- uzun bir ajan adı,
- uzun bir `failed` nedeni,
- çok satırlı bir soru,
- 1000 karakterden uzun bir soru,
- uzun bir PO ajanı adı,
- ekran klavyesi açıkken soru kutusu.

Her durumda şu üç şey ölçülür:

- Okunan her metin en az 14 CSS px olur.
- Odaktaki öğenin çevresinde halka yoktur. Alt kenarda çizgi vardır.
- Kutu Escape tuşuyla kapanır ve odak düğmeye döner.

İki bağlantıda şu dört şey de denenir:

- Bağlantı yeni sekmede açılır. Pano sayfası açık kalır.
- Fare, Enter ve orta tuş ile basış kayıt isteği gönderir.
- Sahte backend `403`, `422` ya da `5xx` döner. Bağlantı yine açılır ve uyarı çıkar.
- Ekran okuyucu uyarıyı okur. Odak bağlantıda kalır.

## 14. Bu belgede verilen tasarım kararları

Kaynak tasarım şu konuları açık bırakmıştı. Bu belge bu konularda karar verdi.

1. Neden yazısı her genişlikte pasif düğmenin hemen altında durur.
2. Pasif düğme `aria-disabled` taşır ve klavye odağı alır.
3. Üç kutu düğmenin altında açılır. Kutu ekranın üstüne binen pencere değildir.
4. “Başka ajana ver” için bir ajan seçme kutusu çizildi. Kaynak tasarım bu kutuyu anlatmıyordu.
5. Eylem düğmeleri onay sorusu sormaz.
6. İki bağlantının pasif ve bekleme durumu yoktur. Bağlantının tek sonucu kayıt uyarısıdır.
7. Soru kartı açıkken “Müşteriye sor” düğmesi pasiftir. Nedeni düğmenin altında yazar.
8. `denied` sonucunda beş ret kodunun her birinin kendi cümlesi vardır. Ekran tanımadığı kodda genel ret yazısını yazar.
9. Sonuç kutusunda sonucun saati yazar.
10. Kod seçmek kaydetmez. Kaydı “Kaydet” düğmesi yapar.
11. Asıl düğmenin zemini `--sb-ink` olur. `--sb-accent` zemini kullanılmaz.
12. Liste geniş ekranda `--sb-action-max-w` değerinden geniş düğme göstermez.
13. Hiçbir düğme geçerli değilse “Bu engel için yapılacak eylem yok.” yazar.
14. Tanınmayan pasif nedeni için “Bu eylem şu an kullanılamıyor.” yazar.

Mimar kararlarından sonra şu altı karar eklendi:

15. Sayaç notun altında durur ve kalan karakteri cümleyle yazar.
16. Ekran sınırı aşan yazıyı kesmez. Ekran fazla karakteri sayaçta yazar.
17. `denied` kutusunda kodun cümlesi “Neden:” sözüyle ikinci satırda yazar. Ekran kodun kendisini göstermez.
18. İş PO ajanına gittiyse ekran ikinci cümlede nedenini de yazar.
19. Ajan listesi boş gelirse “İşi verecek başka ajan yok.” yazar.
20. Ajan listesi gelene kadar “Ajanlar yükleniyor.” yazar.

Bağlantı kaydı kararından sonra şu beş karar eklendi:

21. Kayıt uyarısı basılan bağlantının hemen altında durur.
22. Kayıt uyarısında kapatma düğmesi yoktur. Uyarı kendiliğinden kapanır.
23. Uyarının ekranda kalma süresi `--sb-notice-hold` tokenıdır. Başlangıç değeri 6 saniyedir.
24. Her bağlantının altında boş bir `role="status"` alanı hep durur.
25. Ekran okuyucu bağlantının yeni sekmede açıldığını duyar.

Team B PO bu kararları değiştirebilir.

## 15. Arayüz sözleşmesinin kaynağı

Arayüz sözleşmesi, ekran ile backend arasındaki anlaşmadır. Sözleşme uç adını ve alan adını yazar.

- Bu belgedeki uç adları ve alan adları AJA-2793 işinin karar belgesinden gelir.
- Bağlantı kaydının uç adı ve alan adları AJA-2145 tasarım belgesinin 4.6 bölümünden gelir.
- Kararları Team B Architect 29 Kasım 2026 Pazar günü verdi.
- Bu belgede cevabı bekleyen sözleşme sorusu kalmadı.
- Karar belgesi ile bu belge çelişirse UX Developer işi durdurur. UX Developer çelişkiyi Team B PO'ya yazar.

| Konu | Bu belgedeki yeri |
| --- | --- |
| Düğmelerin alan adları ve son istek | 3.5 bölümü |
| Açık soru kartı | 4.5 bölümü |
| İş PO ajanına giderse yazılan cümle | 5.2 bölümü |
| Beş ret kodunun cümlesi | 5.3 bölümü |
| Soru sayacı ve uzun soru | 6.5 ve 6.8 bölümü |
| Sözlük ucu ve grup adları | 7.1 ve 7.5 bölümü |
| Ajan listesi ucu | 8. bölüm |
| Bağlantı basışının kaydı ve kayıt uyarısı | 2.5 ve 2.6 bölümü |
