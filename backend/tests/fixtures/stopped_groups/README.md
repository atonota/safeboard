# "Ortak nedenle duran işler" için sahte veri

Bu klasörde toplama testlerinin sahte verisi ve beklenen kayıtları durur.
Toplama kodu bu klasörde yoktur. Geliştirici toplama testini bu veriye göre yazar.

Veri uydurmadır. Hiçbir kayıt gerçek bir işten alınmadı.
İş numaraları `ORN-` ile başlar. Ajan adları `agent-ornek-` ile başlar.
Veride kişi adı, e-posta ve gizli bilgi yoktur.

## Dosyalar

| Dosya | İçeriği |
| --- | --- |
| `issues.json` | Sahte işler |
| `runs.json` | Sahte koşular. Koşu, ajanın bir kez uyanıp çalışmasıdır. |
| `cases.json` | 17 durum. Her durumda durumun adı ve o durumun işleri yazar. |
| `expected.json` | Her durumun beklenen kayıtları |

Dosyaların biçimini `backend/tests/test_stopped_groups_fixtures.py` testi denetler.

## Alan adları

İş ve koşu alanlarının adları Paperclip'in kendi adlarıdır.
Okuyucu `backend/safeboard/collect/paperclip.py` bu adları değiştirmeden verir.

- İş alanları şunlardır: `id`, `identifier`, `title`, `status`, `projectId`, `assigneeAgentId`.
- Koşu alanları şunlardır: `id`, `issueId`, `agentId`, `status`, `errorCode`, `createdAt`, `startedAt`, `finishedAt`.
- Koşu, işe `issueId` alanıyla bağlanır. Bu alanda işin `id` değeri yazar.
- Veride geçen koşu durumları şunlardır: `failed`, `timed_out`, `succeeded`, `cancelled`, `running`.
- `runs.json` dosyasında yeni koşu üstte durur. Paperclip de koşuları bu sırayla verir.

## Beklenen kayıt

`expected.json` dosyasında her durumun `records` listesi vardır.
İş listeye girmiyorsa `records` listesi boştur.

Her kayıtta beş alan vardır.

| Alan | Anlamı |
| --- | --- |
| `errorCode` | Hata kodu. Kod bu değeri değiştirmeden yazar. |
| `count` | Kayıttaki iş sayısı |
| `issues` | Kayıttaki işlerin listesi |
| `firstStoppedAt` | İlk durma zamanı |
| `lastStoppedAt` | Son durma zamanı |

Listedeki her işte üç alan vardır: `identifier`, `title` ve `stoppedAt`.
`stoppedAt` alanı işin durma anıdır.

Sıra kuralları şunlardır.

- Kayıtlar son durma zamanına göre yeniden eskiye sıralıdır.
- Kayıttaki işler durma anına göre eskiden yeniye sıralıdır.

Zamanlar UTC saatiyle ve `2026-01-05T10:00:00.000Z` biçiminde yazılıdır.

## 17 durum

| No | İşler | Durum neyi dener? |
| --- | --- | --- |
| 1 | `ORN-101` ile `ORN-109` arası | Dokuz iş aynı kodla aynı 10 dakikada durur. Dokuz işlik tek kayıt beklenir. |
| 2 | `ORN-201`, `ORN-202` | İkinci iş tam 600 saniye sonra durur. İki iş tek kayıtta toplanır. |
| 3 | `ORN-301`, `ORN-302` | İkinci iş 601 saniye sonra durur. İkinci iş yeni kayıt açar. |
| 4 | `ORN-401`, `ORN-402`, `ORN-403` | İşler 0., 8. ve 12. dakikada durur. Pencere kaymaz, üçüncü iş ayrı kayıt olur. |
| 5 | `ORN-501` | İş 1. durumun penceresinde başka kodla durur. Bu iş ayrı kayıt olur. |
| 6 | `ORN-601`, `ORN-602` | Hata kodu olmayan iki iş aynı dakikada durur. İki ayrı kayıt beklenir. |
| 7 | `ORN-701` | Hata kodu boş metindir. İş tek başına bir kayıttır. |
| 8 | `ORN-801` | Kodu olan iş pencerede yalnız kalır. Bir işlik kayıt beklenir. |
| 9 | `ORN-901` | Son biten koşu zaman aşımına uğrar. Bu iş duran iştir. |
| 10 | `ORN-1001` | Önceki koşu hatalı, son biten koşu başarılıdır. İş listeye girmez. |
| 11 | `ORN-1101` | Son biten koşu iptal olur. İş listeye girmez. |
| 12 | `ORN-1201`, `ORN-1202` | Son biten koşu hatalıdır ama iş kapalıdır. Kapalı iş listeye girmez. |
| 13 | `ORN-1301` | İşin hiç koşusu yoktur. İş listeye girmez. |
| 14 | `ORN-1401` | İşin aynı kodla iki hatalı koşusu vardır. İş bir kez sayılır, durma anı son koşunun bitişidir. |
| 15 | `ORN-1501` | Son biten koşu hatalıdır ve yeni bir koşu hâlâ çalışır. İş listede kalır. |
| 16 | `ORN-1601`, `ORN-1602` | Bir durma anı `+03:00` saat farkıyla yazılıdır. İş UTC saatine göre aynı kayda girer. |
| 17 | `ORN-1701` | Hatalı koşunun bitiş anı kayıtlı değildir. İş tek başına bir kayıttır. |

## Durumlarla ilgili notlar

- 2. durumun hata kodu 1. durumun kodundan farklıdır. Böylece 1. durumdaki sayı dokuz kalır.
- 6. durumda bir koşunun `errorCode` değeri `null` değeridir. Öbür koşuda `errorCode` alanı hiç yoktur.
- 12. durumda `ORN-1201` işinin durumu "done" değeridir. `ORN-1202` işinin durumu "cancelled" değeridir.
- 16. durumda `2026-01-06T00:05:00.000+03:00` anı UTC saatiyle `2026-01-05T21:05:00.000Z` anıdır.
- 17. durumda üç zaman alanı da `null` değeridir. Bu alanlar `stoppedAt`, `firstStoppedAt` ve `lastStoppedAt` alanlarıdır.

## Bütün veri birlikte okunursa

Durumlar birbirine karışmaz. Aynı kodu kullanan durumlar arasında 10 dakikadan uzun süre vardır.
Bu yüzden bütün verinin beklenen sonucu 17 durumun kayıtlarının toplamıdır.

17. durumdaki kaydın son durma zamanı yoktur.
Bu kaydın sıradaki yeri için PO kararı yoktur. Bu yüzden klasörde bütün verinin sıralı listesi yoktur.
