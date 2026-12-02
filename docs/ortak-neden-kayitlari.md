# Ortak nedenle duran işler

## Hangi işler görünür?

Koşu, ajanın bir kez uyanıp çalışmasıdır. Pano, açık bir işin son biten koşusu hata verirse işi duran sayar.
Son biten koşu zaman aşımına uğrarsa pano işi yine duran sayar.

Pano, son biten koşu başarılıysa veya iptal edildiyse işi göstermez.
Pano kapalı işleri ve hiç koşusu olmayan işleri de göstermez.
Pano, sırada bekleyen ve hâlâ çalışan koşuları hesaba katmaz.

## Durma anı ve hata kodu

Pano, işin durma anını son biten koşunun `finishedAt` alanından alır.
Bu alan koşunun bitiş anını gösterir. Pano bütün anları ortak saat dilimi olan UTC'ye çevirir.

Pano, hata kodunu aynı koşunun `errorCode` alanından alır.
Pano hata kodunu olduğu gibi gösterir.

## Zaman aralığı

Pano, aynı hata koduyla duran işleri eskiden yeniye sıralar.
İlk iş yeni bir kayıt açar.
Pano, sonraki işin durma anını kayıttaki ilk işin durma anıyla karşılaştırır.
Aradaki süre 600 saniye veya daha kısaysa pano sonraki işi aynı kayda ekler.
Süre 600 saniyeyi aşarsa pano yeni bir kayıt açar.
Örneğin 601 saniye sonra duran iş yeni bir kayıt açar.

Örneğin aynı hata koduna sahip üç iş 0, 8 ve 12. dakikalarda durur.
Pano 0 ve 8. dakikada duran işleri aynı kayda ekler.
Pano 12. dakikada duran iş için yeni bir kayıt açar.
İlk kaydın zaman aralığı 0. dakikada başlar ve başlangıç değişmez.

## Tek işlik kayıtlar

Pano, hata kodu boş veya eksik olan her işi ayrı kayıtta gösterir.
Pano, bitiş anı eksik olan her işi de ayrı kayıtta gösterir.
Pano, bitiş anı eksik olan kayıtları listenin sonuna koyar.
