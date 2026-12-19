# Global Express Kargo ve Takip Sistemi

📌 **Projenin Amacı:** Uluslararası lojistik süreçlerini dijitalleştiren web tabanlı bir operasyon yönetim sistemidir. Kargoların ülkeler arası aktarma merkezlerinden (Hub) geçişi gerçek dünya verileri kullanılarak takip edilir.

## 🗄️ Veri Tabanı Mimarisi (8 Tablo)
Sistem, gereksiz veri tekrarını önleyecek şekilde (normalize) tasarlanmıştır:
1. `Laender`: Gerçek ülke ISO kodları (Örn: DE, PL).
2. `Hubs`: Gerçek operasyon merkezleri (Örn: Leipzig Hub).
3. `Kunden`: Gönderici ve alıcı profilleri.
4. `Sendungen`: Ana kargo operasyonları tablosu.
5. `Sendungsarten`: Document, Parcel gibi kargo türleri sözlüğü.
6. `Statuscodes`: Gümrük ve transit geçiş durum sözlüğü.
7. `Tracking_Logs`: Kargoların zaman damgalı hareket geçmişi.
8. `Kuriere`: Sahada dağıtım yapan personeller.

## 📅 Haftalık İlerleme Raporu
- **1. Hafta:** "SQL tablolari eklendi"
- **2. Hafta:** "SQL Python baglantisi"
- **3. Hafta:** "ornek veriler ve kargo listeleme ekrani eklendi  127.0.0.1:5000"
- **4. Hafta:** "yeni kargo ekleme ve durum güncelleme özellikleri eklendi"
- **5. Hafta:** "Müşteri ve kurye yönetimi, raporlama ve hareket geçmişi sayfaları eklendi"
- **6. Hafta:** "SQL View, Trigger, kargo silme prosedürü ve dokümantasyon tamamlandı"
- **7. Hafta:** "SQL View, Trigger, kargo silme prosedürü, Hub & Ülkeler sayfası ve dokümantasyon tamamlandı aktualisierlendi"
- **8. Hafta:** 
- **9. Hafta:** 
- **10. Hafta:** 
- **11. Hafta:** 
- **12. Hafta:** 
- **13. Hafta:** 
- **14. Hafta:**
