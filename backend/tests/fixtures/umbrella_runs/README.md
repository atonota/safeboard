# Şemsiye iş koşu ölçüsü için sahte veri

Bu klasör AJA-2848 işinde yazıldı. Özellik AJA-2843 işidir.

Şemsiye iş, altında başka işler olan üst iştir. Koşu, ajanın bir kez uyanıp çalışmasıdır.

Bu veri sahtedir. Veri gerçek kayıttan alınmadı. Veride gerçek ajan adı, gizli bilgi ve canlı iş metni yoktur.

Bu klasörde hesap kodu yoktur. Hesap kodunu sonraki iş yazar ve bu veriyle dener.

## Dosyalar

| Dosya | İçinde ne var? |
| --- | --- |
| `issues.json` | Sahte işler. Alt iş, üst işini `parentId` alanında tutar. |
| `runs.json` | Sahte koşular. |
| `activity.json` | Koşuların ve bir kullanıcının bıraktığı izler. |
| `cases.json` | On yedi durumun hangi kayıtları kullandığını gösterir. |
| `expected.json` | Beklenen sonuçlar. |

Testi `backend/tests/test_umbrella_runs_fixtures.py` dosyası koşar.

## On yedi durum

| No | Durum neyi dener? | Beklenen sonuç |
| --- | --- | --- |
| 1 | Bir koşu 23:59:59 UTC anında, bir koşu 00:00:00 UTC anında başlar. | İki koşu iki ayrı güne sayılır. |
| 2 | Koşunun başlama anı `+03:00` saat farkıyla yazılmıştır. | Koşu yazılı güne değil, bir önceki UTC gününe sayılır. |
| 3 | Koşu hiç başlamadan iptal olmuştur. | Gün kaydın açılma anından bulunur. Grup "Koşu bitmedi" olur. |
| 4 | Koşuların nedeni farklıdır, iki koşunun nedeni kayıtlı değildir. | Her neden ayrı sayılır. Nedensiz koşu `noReason` sayısına girer. |
| 5 | Koşular yeni alt iş açar, işin durumunu değiştirir ve belge yazar. | Dört koşunun hepsi "Yeni sonuç üretti" grubuna girer. |
| 6 | Bir koşu yalnız yorum yazar, bir koşu hiç iz bırakmaz. | İki koşu da "Yalnız yorum yazdı" grubuna girer. |
| 7 | Bir koşu hata verir, bir koşu iptal olur, bir koşu zaman aşımına uğrar. | Üç koşu da "Koşu bitmedi" grubuna girer. |
| 8 | Hata veren koşu yeni alt iş açmıştır. | Koşu yine "Koşu bitmedi" grubuna girer. |
| 9 | Bir koşu sırada bekler, bir koşu hâlâ çalışır. | İki koşu hiçbir sayıya girmez. |
| 10 | Şemsiye işin hiç koşusu yoktur. | Toplam koşu 0 olur. Oran boş değerdir. |
| 11 | İşin alt işi yoktur ama koşusu vardır. | İş listeye girmez. Koşu sayılmaz. |
| 12 | Kullanıcı, koşuyla aynı dakikada işin durumunu değiştirir. | İz koşuya sayılmaz. Koşu "Yalnız yorum yazdı" grubunda kalır. |
| 13 | Alt işin kendi koşusu alt işin durumunu değiştirir. | Koşu şemsiye işe sayılmaz. |
| 14 | Koşu işi alır ve iş in_progress durumunda kalır. | Koşu yeni sonuç üretmiş sayılmaz. |
| 15 | Paperclip işi iz bırakmadan in_progress yapar. Koşu işi blocked durumuna döndürür. | Koşu yeni sonuç üretmiş sayılmaz. |
| 16 | Paperclip işi alırken iz yazar. Koşu işi blocked durumuna döndürür. | Koşu yeni sonuç üretmiş sayılmaz. |
| 17 | Koşu işi done durumuna geçirir. İz yalnız details.status alanını taşır. | Koşu yeni sonuç üretmiş sayılır. |

## Sahte işler

| İş | Ne için var? | Beklenen sonuç |
| --- | --- | --- |
| `issue-u1` | Gün kurallarını dener. | 4 koşu, 0 yeni sonuç, oran yüzde 0. |
| `issue-u2` | Nedenleri ve izleri dener. | 8 koşu, 4 yeni sonuç, oran yüzde 50. |
| `issue-u3` | Bitmeyen ve bekleyen koşuları dener. | 8 koşu, 2 yeni sonuç, oran yüzde 25. |
| `issue-u4` | Hiç koşusu olmayan şemsiye iştir. | 0 koşu, oran boş değer. |
| `issue-n1` | Alt işi olmayan iştir. | Listeye girmez. |

`issue-u4` işinin tek alt işi iptal olmuştur. İş yine şemsiye iştir. Alt işin durumu önemli değildir.

Oran örneklerinde 5 bölü 8, yüzde 62,5 eder. Hesap yarım değeri yukarı yuvarlar. Sonuç yüzde 63 olur.

## Kayıt alanları

Alan adları panonun Paperclip okuyucusunun döndürdüğü kayıtlardaki adlardır. Okuyucu `backend/safeboard/collect/paperclip.py` dosyasındadır.

Koşu kaydında şu alanlar önemlidir.

- `issueId` alanı koşunun bağlı olduğu işi verir.
- `status` alanı koşunun durumudur. Değerler `queued`, `running`, `succeeded`, `failed`, `cancelled` ve `timed_out` olur.
- `startedAt` alanı başlama anıdır. Koşu hiç başlamadıysa bu alan boştur.
- `createdAt` alanı kaydın açılma anıdır.
- `contextSnapshot.wakeReason` alanı uyanma nedenidir.

Nedeni kayıtlı olmayan iki koşu vardır. `run-u2-noreason` koşusunda `wakeReason` alanı hiç yoktur. `run-u3-failed-child` koşusunda alan vardır ama değeri boştur.

İz kaydında şu alanlar önemlidir.

- `runId` alanı izi bırakan koşuyu verir. Kullanıcının bıraktığı izde bu alan boştur.
- `entityId` alanı izin bağlı olduğu işi verir.
- `action` alanı izin türüdür.

Aşağıdaki izler yeni sonuç bulmak için kullanılır.

| `action` değeri | Hangi koşulda yeni sonuçtur? |
| --- | --- |
| `issue.created` | Açılan işin `parentId` alanı şemsiye işi gösterirse. |
| `issue.updated` | Koşunun bıraktığı son durum, koşudan önceki durumdan farklıysa. Son durum `in_progress` ise iz sonuç sayılmaz. |
| `issue.document_created` veya `issue.document_updated` | İz şemsiye işe bağlıysa. |
| `issue.checked_out` | İz durum geçmişine girer. Koşu sonunda işin durumu değişmişse sonuç sayılır. |

`missingPriorStatusCount` alanı, önceki durumu bulunamayan başarılı koşuları sayar.
Koşu belge yazmış veya alt iş açmış olsa da bu sayıya girer.

`issue.comment_added` izi yeni sonuç sayılmaz.

`act-u2-comment-checkout` izi bir `issue.updated` kaydıdır ama durumu değiştirmez. Bu iz yeni sonuç sayılmaz.

## Beklenen sonuç nasıl okunur?

`expected.json` dosyasında dört bölüm vardır.

- `umbrellas` bölümü her şemsiye işin sayılarını verir.
- `notUmbrella` bölümü listeye girmeyen işleri verir.
- `runs` bölümü her koşunun tek tek sonucunu verir.
- `rateExamples` bölümü oran yuvarlama örneklerini verir. Örneğin 118 bölü 665 yüzde 18 olur.

Her şemsiye işte şu alanlar vardır.

- `days` alanı günlük koşu sayılarıdır. Anahtar UTC günüdür.
- `reasons` alanı neden sayılarıdır. `issue_blocker_stalled` burada ayrı bir sayıdır.
- `noReason` alanı "Neden kaydı yok" sayısıdır.
- `groups` alanı üç grubun sayısıdır.
- `total` alanı toplam koşudur.
- `ratePercent` alanı yeni sonuç oranıdır. Toplam koşu 0 ise değer `null` olur.

Grup adları şöyledir.

| Alan | Ekrandaki ad |
| --- | --- |
| `notFinished` | "Koşu bitmedi" |
| `newResult` | "Yeni sonuç üretti" |
| `commentOnly` | "Yalnız yorum yazdı" |

Her koşunun sonucunda şu alanlar vardır.

- `counted` alanı koşunun sayılıp sayılmadığını söyler.
- `why` alanı sayılmayan koşunun nedenidir. `run_not_finished` değeri koşunun henüz bitmediğini söyler. `issue_not_umbrella` değeri işin şemsiye iş olmadığını söyler.
- `day` alanı koşunun UTC günüdür.
- `reason` alanı uyanma nedenidir.
- `group` alanı koşunun grubudur.
- `traces` alanı koşuyu "Yeni sonuç üretti" yapan izlerin kimlikleridir.

"Koşu bitmedi" grubundaki koşuda `traces` alanı boştur. Koşu iz bırakmış olsa bile alan boş kalır. Örneğin `run-u3-failed-child` koşusu alt iş açmıştır ama `traces` alanı boştur.

## Test nasıl koşulur?

Komutu deponun kök klasöründe çalıştırın.

```bash
python3 -I -m unittest discover -s backend/tests -t backend
```

Test canlı Paperclip'e bağlanmaz.
