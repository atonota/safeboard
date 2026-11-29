# Olay zarfı için sahte veri

Bu klasör AJA-2662 işinde yazıldı. Kaynak AJA-2140 tasarım belgesinin 1.2, 1.4, 1.6 ve 1.7 bölümüdür.

Özet biçimi `docs/decisions/0002-olay-zarfi-ozet-bicimi.md` karar notundan alındı.

Bu veri sahtedir. Veri gerçek kayıttan alınmadı. Veride gerçek ajan adı, gizli bilgi ve canlı adres yoktur.

## Dosyalar

| Dosya | İçinde ne var? |
| --- | --- |
| `events.json` | Girdi. Eski satırlar, `audit.record()` çağrıları ve bozulmuş kopyaların tarifi. |
| `expected.json` | Beklenen sonuç. Defter satırları, özet metinleri ve özetler. |

Testi `backend/tests/test_audit_envelope_fixtures.py` dosyası koşar.

## On durum

| No | Durum | Beklenen sonuç |
| --- | --- | --- |
| 1 | Sekiz satır 2. sürüm zarfla yazılır. | Her zarf alanı en az bir satırda doludur. |
| 2 | İki satır 1. sürümle yazılmıştır. | Bu satırlar zincirin başında durur ve doğrulanır. |
| 3 | Bir koşu sıraya girer, başlar ve biter. | Üç satır yazılır. `source_ref` aynıdır, `event_uid` farklıdır. |
| 4 | Aynı `event_uid` iki kez gelir. | Tek satır yazılır. |
| 5 | Bir olay bir işe, bir PR'a ve bir gereksinime bağlıdır. | Üç bağ yazılır. Gereksinim bağı `inferred` olur. |
| 6 | Bir satırın sonucu yanlış yazılmıştır. | Yanlış satır kalır. `event.corrected` satırı doğru değeri taşır. |
| 7 | Bir bağ sonradan bulunur. | Bağ `event.linked` satırıyla yazılır. Eski satırın özeti değişmez. |
| 8 | `run.finished` olayı izinsiz iki anahtarla gelir. | İki anahtar yazılmaz. |
| 9 | Pano kullanıcısı bir olay yazar. | `actor_id` değeri `kisi-3` olur. Tailscale adı yazılmaz. |
| 10 | Zincirin iki kopyası bozulmuştur. | Doğrulama değişen satırda başarısız olur. |

## Girdi nasıl okunur?

`events.json` dosyasında altı bölüm vardır.

- `allowlists` bölümü her olay türünün `payload` izin listesidir. Bu listeler yalnız bu test içindir.
- `aliases_before` bölümü testten önceki takma ad tablosudur. `kisi-2` eşleşmesi silinmiştir.
- `legacy_rows` bölümü 1. sürümle yazılmış iki eski satırdır.
- `calls` bölümü `audit.record()` çağrılarını sırayla verir.
- `tampered_copies` bölümü iki bozulmuş kopyayı tarif eder.
- `fake` alanı verinin sahte olduğunu söyler.

Her çağrının şu alanları vardır.

- `event` alanı çağıranın verdiği zarf alanlarıdır.
- `objects` alanı çağıranın verdiği bağlardır.
- `recorded_at` alanı sahte saattir. `audit.record()` satıra bu zamanı yazar.
- `board_user` alanı pano kullanıcısının sahte Tailscale adını taşır.
- `cases` alanı çağrının hangi durumlara ait olduğunu söyler.

`audit.record()` dört alanı kendisi belirler. Bu alanlar `id`, `recorded_at`, `prev_hash` ve `schema_version` alanlarıdır.

`event.corrected` ve `event.linked` çağrısında `event_uid` boş gelir. `audit.record()` bu değeri satırın `id` değeriyle kurar.

## Beklenen sonuç nasıl okunur?

`expected.json` dosyasında şu bölümler vardır.

- `cases` bölümü on durumun beklenen sonucunu yazıyla anlatır.
- `calls` bölümü her çağrının sonucudur. `written` değeri satırın yazılıp yazılmadığını söyler.
- `ledger` bölümü testten sonraki on defter satırıdır.
- `hash_examples` bölümü iki örnek satırın numarasını verir. 1. satır 1. sürümdür. 5. satır bağlı bir 2. sürüm satırıdır.
- `note_examples` bölümü karar notundaki iki örneği aynen taşır.
- `corrected_view` bölümü 6. satırın düzeltilmiş değerlerini verir.
- `links_view` bölümü 5. satırın bütün bağlarını verir.
- `aliases_after` bölümü testten sonraki takma ad tablosudur.
- `tampered` bölümü iki bozulmuş kopyanın doğrulama sonucudur.

Her defter satırında iki ek alan vardır.

- `hash_text` alanı satırın özet metnidir.
- `row_hash` alanı bu metnin SHA-256 değeridir.

## Bozulmuş kopyalar

Test, `ledger` bölümünü kopyalar ve tarifteki tek değeri değiştirir.

1. `row_field_changed` kopyasında 6. satırın `outcome` alanı değişir.
2. `link_changed` kopyasında 5. satırın gereksinim bağı değişir.

İki kopyada da saklanan özet ile yeniden hesaplanan özet farklı çıkar.

## Bilinen sınırlar

- `run.finished` izin listesinde sayaç anahtarları yoktur. Karar notu bu adları koşu olaylarını getiren özelliğe bırakır.
- `quota.account_full` ve `action.requested` izin listeleri sahtedir. Gerçek listeyi o olay türünü getiren özellik yazar.
- `note_examples` bölümündeki hesap ve model adı karar notundan gelir. Gizlilik testi bu bölümü atlar.
