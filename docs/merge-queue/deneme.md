# Birleştirme kuyruğu denemesi

Bu belge AJA-3227 işinin kaydıdır. Belge 22 Aralık 2026 Salı günü yazıldı.

GitHub'ın birleştirme kuyruğu önce bu depoda denenir. Bu depo ProPR'a bağlı değildir.

## Bu PR ne yapar?

Bu PR denemenin ön koşullarını hazırlar. Kuyruğu açmaz ve hiçbir PR'ı birleştirmez.

1. CI, `merge_group` olayında da çalışır. Kuyruk bu olayla gerekli denetimi ister.
2. Gerekli denetimin adı değişmez. Ad `build-and-test` olarak kalır.
3. Bugünkü dal koruması yedeklenir. Yedek `dal-korumasi-yedek-2026-12-22.json` dosyasındadır.
4. Bir test bu üç koşulu denetler. Test `backend/tests/test_ci_merge_queue.py` dosyasındadır.

## Bugünkü dal koruması

Yedek 22 Aralık 2026 Salı günü GitHub'dan alındı. `main` dalının bugünkü ayarları şunlardır:

- Gerekli denetim `build-and-test` denetimidir.
- Dalın güncel olması zorunlu değildir.
- Onay sayısı sıfırdır.
- Zorla gönderme ve dal silme kapalıdır.
- Yöneticiler kuralın dışında kalır.
- Depoda kural seti (ruleset) yoktur.

Depoda birleşme commit'i ve squash açıktır. Rebase kapalıdır.

## Bugünkü birleşme commit'i

Kuyruk açılmadan önceki `main` commit'i şöyledir:

- Commit `580b299` bir birleşme commit'idir.
- Yazar `karacaismail` hesabıdır.
- Committer `GitHub` olur.
- Mesaj "Merge pull request #5 from atonota/feat/aja-2669-iptal-gruplari" olur.

Bu biçim I-2 ilkesindeki istisnaya uyar. Kuyruğun commit'i de bu biçimle karşılaştırılır.

## Sonraki adımlar

Bu adımlar bu PR birleştikten sonra yapılır. Adımları Team A DevOps yapar. Team SAFe SecOps onaylar.

1. Team A DevOps kuyruğu açar. Kuyruk yeni bir kural setiyle açılır. Birleşme yöntemi "Merge commit" olur.
2. Team A DevOps küçük bir deneme PR'ı açar.
3. Team A DevOps deneme PR'ını kuyruğa koyar.
4. Team A DevOps dört kanıtı AJA-3227 işine yazar.
5. Team SAFe SecOps kanıtları okur ve onayını yazar.

## Yazılacak dört kanıt

1. `main` dalına giren commit'in yazarı, committer'ı ve mesajı.
2. `gh pr merge` komutunun kuyruklu daldaki davranışı.
3. Karar betiğinin bu PR için verdiği karar.
4. Geri dönüş adımının denenmiş sonucu.

Commit biçimi I-2 istisnasına uymazsa deneme durur. Team A DevOps durumu orkestratöre yazar.

## Geri dönüş

Deneme kötü giderse Team A DevOps bu üç adımı yapar.

1. Team A DevOps kuyruğu açan kural setini siler.
2. Team A DevOps dal korumasını yedekle karşılaştırır.
3. Ayar farklıysa Team A DevOps yedekteki ayarı geri yükler.

`merge_group` satırı CI'da kalabilir. Kuyruk kapalıyken bu satır hiçbir işi tetiklemez.
