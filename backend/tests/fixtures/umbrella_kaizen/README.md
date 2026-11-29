# Şemsiye Kaizen kuralı için sahte veri

Bu klasör AJA-2884 işinde yazıldı. Özellik AJA-2845 işidir.

Şemsiye iş, altında başka işler olan üst iştir. Koşu, ajanın bir kez uyanıp çalışmasıdır. Kaizen, sürekli iyileştirme demektir. Kaizen adayı, iyileştirme için önerilen bir kayıttır.

Bu veri sahtedir. Veri gerçek kayıttan alınmadı. Veride gerçek iş numarası, gerçek ajan adı, e-posta ve gizli bilgi yoktur.

Bu klasörde kural kodu yoktur. Kural kodunu sonraki iş yazar ve bu veriyle dener.

## Sahte eşik sayıları müşterinin eşiği değildir

Eşik, kuralın karşılaştırdığı sınır sayıdır. Gerçek eşiği müşteri belirler. Müşteri değeri henüz vermedi.

Sahte ayar dosyalarındaki sayılar yalnız test içindir. Bu sayılar müşterinin eşiği değildir. Bu sayıları gerçek ayara kopyalamayın.

## Dosyalar

| Dosya | İçinde ne var? |
| --- | --- |
| `issues.json` | 12 sahte şemsiye iş ve 12 sahte alt iş. |
| `runs.json` | 439 sahte koşu. 437 koşu bitmiştir. 2 koşu bitmemiştir. |
| `activity.json` | Koşuların bıraktığı izler. |
| `cases.json` | On bir durumun hangi işi ve hangi günü kullandığını gösterir. |
| `expected.json` | Beklenen sonuçlar. |
| `thresholds_1_both_set.json` | Birinci sahte ayar dosyası. İki eşik de doludur. |
| `thresholds_2_no_key.json` | İkinci sahte ayar dosyası. Kuralın anahtarı yoktur. |
| `thresholds_3_one_null.json` | Üçüncü sahte ayar dosyası. Koşu eşiği doludur, oran eşiği `null` değeridir. |
| `thresholds_4_other_numbers.json` | Dördüncü sahte ayar dosyası. İki eşik de doludur ama sayılar farklıdır. |

Kayıt alanları `backend/tests/fixtures/umbrella_runs/` klasöründeki alanlarla aynıdır. Veri `calculate_umbrella_runs` işlevine olduğu gibi verilir.

`calculate_umbrella_runs` işlevi bugün günün koşu sayısını verir. İşlev günün yeni sonuç sayısını vermez. Günün yeni sonuç sayısını sonraki iş ekler.

Test bugün şu yolu kullanır: test işleve yalnız bir işin bir gününün koşularını verir. O zaman işlevin toplamı o günün sayısı olur.

Testi `backend/tests/test_umbrella_kaizen_fixtures.py` dosyası koşar.

## Sahte ayar dosyasının biçimi

Kuralın anahtarı `umbrella_overrun` olur. Anahtar `kaizenRules.rules` altında durur. Kuralın iki ayarı vardır.

| Ayar | Anlamı | Birinci dosya | Dördüncü dosya |
| --- | --- | --- | --- |
| `runsPerDayOver` | Koşu eşiği. Günün koşu sayısı bu sayıdan büyük olmalıdır. | 20 | 24 |
| `newResultRatePercentUnder` | Oran eşiği. Günün oranı bu yüzdeden küçük olmalıdır. | 10 | 30 |

Bu ayar adlarını bu iş seçti. Gerçek ayar dosyasındaki adı sonraki iş kesinleştirir.

## Test saati

Test saati dışarıdan verilir. Değerler `expected.json` dosyasındadır.

| Alan | Değer | Anlamı |
| --- | --- | --- |
| `now` | 10 Mart 2026 Salı günü, saat 12:00:00 UTC | Testteki "şimdi" anıdır. |
| `currentDay` | 10 Mart 2026 Salı günü | Süren gündür. Kural bu güne bakmaz. |
| `firstReadDay` | 1 Mart 2026 Pazar günü | Okunan ilk gündür. Bu gün eksiktir. Kural bu güne bakmaz. |
| `firstFullDay` | 2 Mart 2026 Pazartesi günü | İlk tam gündür. Kural bu günden başlar. |

En eski sahte koşu 1 Mart 2026 Pazar günü saat 14:00:00 UTC anında başlar. Bu yüzden okunan ilk gün 1 Mart 2026 Pazar günüdür.

Kuralın baktığı ilk gün 2 Mart 2026 Pazartesi günüdür. Kuralın baktığı son gün 9 Mart 2026 Pazartesi günüdür.

## Kural

Kural her şemsiye işe ve her UTC gününe ayrı bakar. Kural şu dört koşulun hepsi doğruysa tutar.

1. Günün koşu sayısı koşu eşiğinden büyüktür. Eşit sayı yetmez.
2. Günün oranı oran eşiğinden küçüktür. Eşit oran yetmez.
3. Gün bitmiştir. Gün `currentDay` değerinden öncedir.
4. Gün tamdır. Gün `firstFullDay` değerinden önce değildir.

İki eşikten biri boşsa kural çalışmaz. O zaman durum "eşik ayarlanmadı" olur ve liste boş kalır.

## Günün oranı nasıl hesaplanır?

1. O gün "Yeni sonuç üretti" grubuna giren koşuları sayın.
2. Bu sayıyı 100 ile çarpın.
3. Sonucu günün toplam koşu sayısına bölün.
4. Sonucu tam yüzdeye yuvarlayın. Yarım değer yukarı yuvarlanır. Bu, AJA-2849 işindeki yuvarlamadır.

Bu veride yeni sonuç üreten her koşu şemsiye işe bir belge yazar. İzin türü `issue.document_created` olur. Hata veren koşunun durumu `failed` olur. Öteki koşular yalnız yorum yazar ya da iz bırakmaz.

Koşunun günü, koşunun başlama anının UTC günüdür. Bitiş anı günü değiştirmez. Örneğin 23:59:59 anında başlayan koşu ertesi gün biter ama başladığı güne sayılır.

Bitmemiş koşu sayılmaz. Bitmemiş koşunun durumu `running` ya da `queued` olur.

Kural yuvarlanmış oranı karşılaştırır. Bu veride yuvarlama iki günde vardır.

- 1 bölü 126 oranı yüzde 0,79 eder. Yuvarlanınca yüzde 1 olur. Yuvarlama bu günün sonucunu değiştirmez.
- 2 bölü 21 oranı yüzde 9,52 eder. Yuvarlanınca yüzde 10 olur. Yuvarlama bu günün sonucunu değiştirir. Bu gün 5. durumdadır.

## Günlerin hesabı

Her satır bir şemsiye işin bir günüdür. "Hata" sütunu "Koşu bitmedi" grubudur. "Yorum" sütunu "Yalnız yorum yazdı" grubudur.

| Durum | İş | Gün | Yeni sonuç | Yorum | Hata | Toplam koşu | Oran hesabı | Oran |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `ORN-1010` | 2026-03-03 | 1 | 12 | 113 | 126 | 1 bölü 126, yüzde 0,79 eder | yüzde 1 |
| 2 | `ORN-1020` | 2026-03-03 | 6 | 20 | 4 | 30 | 6 bölü 30, yüzde 20 eder | yüzde 20 |
| 3 | `ORN-1030` | 2026-03-03 | 0 | 8 | 2 | 10 | 0 bölü 10, yüzde 0 eder | yüzde 0 |
| 4 | `ORN-1040` | 2026-03-04 | 1 | 15 | 4 | 20 | 1 bölü 20, yüzde 5 eder | yüzde 5 |
| 5 | `ORN-1050` | 2026-03-04 | 4 | 30 | 6 | 40 | 4 bölü 40, yüzde 10 eder | yüzde 10 |
| 5 | `ORN-1050` | 2026-03-05 | 2 | 15 | 4 | 21 | 2 bölü 21, yüzde 9,52 eder | yüzde 10 |
| 6 | `ORN-1060` | 2026-03-02 | 1 | 14 | 10 | 25 | 1 bölü 25, yüzde 4 eder | yüzde 4 |
| 6 | `ORN-1060` | 2026-03-09 | 0 | 12 | 10 | 22 | 0 bölü 22, yüzde 0 eder | yüzde 0 |
| 7 | `ORN-1070` | 2026-03-10 | 0 | 20 | 10 | 30 | 0 bölü 30, yüzde 0 eder | yüzde 0 |
| 8 | `ORN-1081` | 2026-03-05 | 2 | 18 | 5 | 25 | 2 bölü 25, yüzde 8 eder | yüzde 8 |
| 8 | `ORN-1086` | 2026-03-05 | 0 | 20 | 8 | 28 | 0 bölü 28, yüzde 0 eder | yüzde 0 |
| 10 | `ORN-1100` | 2026-03-06 | 0 | 12 | 3 | 15 | 0 bölü 15, yüzde 0 eder | yüzde 0 |
| 10 | `ORN-1100` | 2026-03-07 | 0 | 12 | 3 | 15 | 0 bölü 15, yüzde 0 eder | yüzde 0 |
| 11 | `ORN-1110` | 2026-03-01 | 0 | 20 | 10 | 30 | 0 bölü 30, yüzde 0 eder | yüzde 0 |

9\. durumdaki `ORN-1090` işinin hiç koşusu yoktur. Bu yüzden bu işin tabloda satırı yoktur.

4\. durumdaki `ORN-1040` işinin 2026-03-04 gününde 2 bitmemiş koşusu daha vardır. Bu 2 koşu sayılmaz. Sayılsaydı toplam 22 olurdu ve gün kuralı tuttururdu.

## On bir durum ve birinci dosyanın sonucu

Birinci dosyada koşu eşiği 20, oran eşiği yüzde 10 olur.

| No | Durum neyi dener? | Hesap | Aday olur mu? |
| --- | --- | --- | --- |
| 1 | İş bir günde 126 kez koşar. 1 koşu yeni sonuç üretir. | 126 sayısı 20 sayısından büyüktür. Yüzde 1, yüzde 10 değerinden küçüktür. | Evet |
| 2 | Koşu sayısı eşiği aşar ama oran eşikten yüksektir. | 30 sayısı 20 sayısından büyüktür. Yüzde 20, yüzde 10 değerinden küçük değildir. | Hayır |
| 3 | Oran eşiğin altındadır ama koşu sayısı eşiği aşmaz. | 10 sayısı 20 sayısından büyük değildir. | Hayır |
| 4 | Koşu sayısı koşu eşiğine tam eşittir. | 20 sayısı 20 sayısına eşittir. Eşit sayı yetmez. Bitmemiş 2 koşu sayılmaz. | Hayır |
| 5 | Oran oran eşiğine tam eşittir. | Birinci gün 40 koşu ve yüzde 10 olur. İkinci gün 21 koşu ve yüzde 10 olur. Yüzde 10, yüzde 10 değerine eşittir. Eşit oran yetmez. | Hayır |
| 6 | Aynı iş iki ayrı bitmiş günde kuralı tutturur. | Birinci gün 25 koşu ve yüzde 4 olur. İkinci gün 22 koşu ve yüzde 0 olur. İki gün de tutar. | Evet, iki gün |
| 7 | İş süren günde kuralı tutturur. | 30 koşu ve yüzde 0 kuralı tutturur. Ama gün `currentDay` günüdür. | Hayır |
| 8 | İki ayrı iş aynı günde kuralı tutturur. | Birinci iş 25 koşu ve yüzde 8 olur. İkinci iş 28 koşu ve yüzde 0 olur. İkisi de tutar. | Evet, iki iş |
| 9 | İşin hiç koşusu yoktur. | Bakılacak gün yoktur. Bölme yapılmaz. Hata çıkmaz. | Hayır |
| 10 | Koşular gece yarısının iki yanına dağılır. | İki günün toplamı 15 artı 15, yani 30 koşudur. Ama her gün 15 koşudur. 15 sayısı 20 sayısından büyük değildir. | Hayır |
| 11 | Okunan ilk gün eksiktir. | 30 koşu ve yüzde 0 kuralı tutturur. Ama gün `firstFullDay` gününden öncedir. | Hayır |

6\. durumun birinci günü `firstFullDay` günüdür. İkinci günü süren günden önceki gündür. Böylece kuralın baktığı ilk gün ve son gün de denenir.

10\. durumda birinci günün son koşusu 23:59:59 UTC anında başlar. İkinci günün ilk koşusu 00:00:00 UTC anında başlar.

Birinci dosyanın listesinde beş satır vardır.

1. `ORN-1010`, 2026-03-03, 126 koşu, yüzde 1.
2. `ORN-1060`, 2026-03-02, 25 koşu, yüzde 4.
3. `ORN-1060`, 2026-03-09, 22 koşu, yüzde 0.
4. `ORN-1081`, 2026-03-05, 25 koşu, yüzde 8.
5. `ORN-1086`, 2026-03-05, 28 koşu, yüzde 0.

## İkinci ve üçüncü dosyanın sonucu

İkinci dosyada kuralın anahtarı yoktur. Üçüncü dosyada oran eşiği `null` değeridir.

İki dosyada da kural çalışmaz. Durum "eşik ayarlanmadı" olur. İki eşik değeri `null` olur. Liste boştur.

Üçüncü dosyada koşu eşiği doludur. Yine de sonuçta koşu eşiği `null` olur. Çünkü kural çalışmadıysa hiçbir eşik kullanılmamıştır.

## Dördüncü dosyanın sonucu

Dördüncü dosyada koşu eşiği 24, oran eşiği yüzde 30 olur.

| İş | Gün | Koşu | Oran | Hesap | Aday olur mu? |
| --- | --- | --- | --- | --- | --- |
| `ORN-1010` | 2026-03-03 | 126 | yüzde 1 | 126 sayısı 24 sayısından büyüktür. Yüzde 1, yüzde 30 değerinden küçüktür. | Evet |
| `ORN-1020` | 2026-03-03 | 30 | yüzde 20 | 30 sayısı 24 sayısından büyüktür. Yüzde 20, yüzde 30 değerinden küçüktür. | Evet |
| `ORN-1030` | 2026-03-03 | 10 | yüzde 0 | 10 sayısı 24 sayısından büyük değildir. | Hayır |
| `ORN-1040` | 2026-03-04 | 20 | yüzde 5 | 20 sayısı 24 sayısından büyük değildir. | Hayır |
| `ORN-1050` | 2026-03-04 | 40 | yüzde 10 | 40 sayısı 24 sayısından büyüktür. Yüzde 10, yüzde 30 değerinden küçüktür. | Evet |
| `ORN-1050` | 2026-03-05 | 21 | yüzde 10 | 21 sayısı 24 sayısından büyük değildir. | Hayır |
| `ORN-1060` | 2026-03-02 | 25 | yüzde 4 | 25 sayısı 24 sayısından büyüktür. Yüzde 4, yüzde 30 değerinden küçüktür. | Evet |
| `ORN-1060` | 2026-03-09 | 22 | yüzde 0 | 22 sayısı 24 sayısından büyük değildir. | Hayır |
| `ORN-1070` | 2026-03-10 | 30 | yüzde 0 | Gün süren gündür. | Hayır |
| `ORN-1081` | 2026-03-05 | 25 | yüzde 8 | 25 sayısı 24 sayısından büyüktür. Yüzde 8, yüzde 30 değerinden küçüktür. | Evet |
| `ORN-1086` | 2026-03-05 | 28 | yüzde 0 | 28 sayısı 24 sayısından büyüktür. Yüzde 0, yüzde 30 değerinden küçüktür. | Evet |
| `ORN-1100` | 2026-03-06 | 15 | yüzde 0 | 15 sayısı 24 sayısından büyük değildir. | Hayır |
| `ORN-1100` | 2026-03-07 | 15 | yüzde 0 | 15 sayısı 24 sayısından büyük değildir. | Hayır |
| `ORN-1110` | 2026-03-01 | 30 | yüzde 0 | Gün okunan ilk gündür. Gün eksiktir. | Hayır |

Dördüncü dosyanın listesinde altı satır vardır.

## Birinci ve dördüncü dosyanın farkı

Eşik değişince liste de değişir. Kod değişmez.

- `ORN-1060` işinin 2026-03-09 günü birinci dosyada adaydır. Bu gün dördüncü dosyada aday değildir. Çünkü 22 sayısı 20 sayısından büyüktür ama 24 sayısından büyük değildir.
- `ORN-1020` işinin 2026-03-03 günü birinci dosyada aday değildir. Bu gün dördüncü dosyada adaydır. Çünkü yüzde 20, yüzde 10 değerinden küçük değildir ama yüzde 30 değerinden küçüktür.
- `ORN-1050` işinin 2026-03-04 günü de birinci dosyada aday değildir. Bu gün dördüncü dosyada adaydır.

## Beklenen sonuç nasıl okunur?

`expected.json` dosyasında şu bölümler vardır.

- `rule` alanı kuralın anahtarıdır.
- `now`, `currentDay`, `firstReadDay` ve `firstFullDay` alanları test saatini verir.
- `days` bölümü her şemsiye işin her gününü verir. Satır `runs`, `newResult` ve `ratePercent` alanlarını taşır. `case` alanı durumun numarasıdır.
- `results` bölümü her sahte ayar dosyası için ayrı sonuç taşır. Anahtar dosyanın adıdır.

Her sonuçta şu alanlar vardır.

- `thresholdState` alanı eşik durumudur. Değer "eşik ayarlı" ya da "eşik ayarlanmadı" olur.
- `runsPerDayOver` alanı kullanılan koşu eşiğidir.
- `newResultRatePercentUnder` alanı kullanılan oran eşiğidir.
- `matches` alanı kuralı tutturan günlerin listesidir.

Listedeki her satırda şu alanlar vardır.

- `issueId` alanı şemsiye işin kimliğidir.
- `identifier` alanı şemsiye işin numarasıdır.
- `day` alanı UTC günüdür.
- `runs` alanı günün koşu sayısıdır.
- `ratePercent` alanı günün oranıdır.

Liste önce işe göre sıralanır. İşlerin sırası `issues.json` dosyasındaki sıradır. Aynı işin günleri eskiden yeniye sıralanır.

## Test nasıl koşulur?

Komutu deponun kök klasöründe çalıştırın.

```bash
python3 -I -m unittest discover -s backend/tests -t backend
```

Test canlı Paperclip'e bağlanmaz. Test gerçek ayar dosyasını okumaz.
