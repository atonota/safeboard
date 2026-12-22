# "claude_auth_required" alarmları için sahte kayıt

Bu klasörde oturum alarmı testlerinin sahte kayıtları durur.
Veri uydurmadır. Hiçbir kayıt gerçek bir işten alınmadı.
Ajan adları `agent-ornek-` ile başlar. Veride gizli bilgi yoktur.

| Dosya | İçeriği | Beklenen sonuç |
| --- | --- | --- |
| `success_sigterm.log` | Claude sonucu `success`. İşlem SIGTERM ile kapandı. Oturum hatası yazısı yok. | Yanlış alarm |
| `not_logged_in.log` | Claude "Not logged in" yazdı. Sonuç `success` değil. | Gerçek alarm |

Kayıt biçimi Paperclip'in çalışma kaydı biçimidir. Her satır bir JSON nesnesidir.
`chunk` alanında Claude'un `stream-json` çıktısı yazar.
