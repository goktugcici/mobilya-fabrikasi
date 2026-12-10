# Mobilya Fabrikası — Koltuk Üretim Kataloğu

Mobilya fabrikası için koltuk, çekyat, tekli koltuk ve uzun koltuk üretim paftaları; malzeme ve aksesuar kütüphanesi.

> Bu paftalar **ön üretim / şablon** amaçlıdır. Kesin ölçü, kumaş, sünger, mekanizma ve tedarikçi teyidi yapılmadan üretime verilmemelidir.

## Dosyalar

| Dosya | İçerik |
|---|---|
| `01_koltuk_katalogu.dxf/.dwg` | A1 1/10; K-01 3'lü koltuk, Ç-01 çekyat, T-01 tekli, U-01 uzun koltuk; plan/ön/yan + BOM |
| `02_malzeme_aksesuar.dxf/.dwg` | A1 1/10; kumaş, deri, sünger, kontrplak, MDF, metal, nonwoven + ayak/mekanizma/fermuar detayları |
| `03_koltuk_3d.dwg` | K-01 3D katı model; yuvarlatılmış yastıklar, 10–12 mm kumaş kabuğu, sünger çekirdeği, kesit detayı |
| `04_parca_bom.dxf/.dwg` | A2 1/10; K-01 parça kırılımı, BOM ve CNC kesim listesi |
| `05_cek_yat_mekanizmasi.dxf/.dwg` | A1 1/5; çekyat click-clack kapalı/açık kinematik şema ve mekanizma parçaları |
| `06_mekanizma_3d.dwg` | 3D solid link/pim modeli; kapalı ve açık konum yan yana |
| `07_tum_modeller_3d.dwg` | K-01, Ç-01 (kapalı + açık), T-01, U-01; 77 3DSOLID tek paftada |
| `08_yeni_modeller_3d.dwg` | B-01 berjer, P-01 puf, L-01 L köşe; 43 3DSOLID |
| `09_yeni_modeller_katalog.dxf/.dwg` | A1 1/10; B-01/P-01/L-01 plan/ön/yan + model tablosu |
| `Mobilya_Uretim_Paketi.xlsx` | BOM, CNC, kumaş/sünger metrajı ve nesting; 5 sayfa |
| `Mobilya_Teklif.xlsx` | Ön maliyetten fiyat teklifi; kâr marjı ve KDV ile |
| `bom.csv`, `cnc.csv`, `nesting.csv`, `kumas_sunger.csv` | Excel paketinin makine okunur kopyaları |
| `scripts/mekanizma_hareket.lsp` | `MEKHAREKET` komutu; 0–90° arası parametrik 2D hareket |
| `onizleme_*.png` | Hızlı önizlemeler (nesting yerleşimi dahil) |
| `reference/` | Analiz için indirilen örnek CAD blokları ve kaynak notları (teslim geometrisi değildir) |
| `scripts/` | ezdxf üreticileri ve DXF→DWG dönüştürücü |

## Modeller (ön varsayılanlar)

| Kod | Model | Genişlik | Derinlik | Yükseklik | Oturma | Kol | Ayak |
|---|---|---|---|---|---|---|---|
| K-01 | 3'lü koltuk | 2200 | 900 | 850 | 420 | 620 | 100 |
| Ç-01 | Çekyat (kapalı) | 2000 | 950 | 850 | 420 | 620 | 100 |
| Ç-01 | Çekyat (açık) | 2000 | 1500 | 850 | — | — | — |
| T-01 | Tekli koltuk | 900 | 850 | 850 | 420 | 620 | 100 |
| U-01 | Uzun koltuk | 2600 | 950 | 850 | 420 | 620 | 100 |
| B-01 | Berjer | 850 | 850 | 850 | 420 | 620 | 100 |
| P-01 | Puf | 600 | 600 | 420 | 420 | — | 100 |
| L-01 | L köşe koltuk | 2800 | 2000 | 850 | 420 | 620 | 100 |

- Kumaş: polyester 320 g/m²; alternatif suni deri 1,2 mm.
- Sünger: oturma 35D, sırt 28D.
- İskelet: 18 mm kayın kontrplak; kapaklarda MDF.
- Ayak: masif 80×80×100 veya metal 40×40×100.
- Çekyat mekanizması: click-clack çift mekanizma (numune ile teyit edilmeli).

## Katmanlar ve ölçek

- Paftalar mm, 1:10 model uzayında üretilir; antet/çerçeve 10× büyütülmüştür.
- Ana çizgiler `DUVAR`, iç yastık/dikiş `MOBILYA`/`ICDUVAR`, malzeme etiketleri `KOLON` (kırmızı), ölçü `OLCU`, metin `YAZI`.
- Malzeme kodları A–F, katalog ve kütüphane paftalarında eşleşir.

## Yeniden üretme

```bash
cd ~/Desktop/Mobilya-Fabrikasi
python3 scripts/build_katalog.py
python3 scripts/build_malzeme.py
python3 scripts/dxf_to_dwg.py
python3 scripts/build_3d.py            # 03 K-01 3D
python3 scripts/build_mekanizma_3d.py  # 06 mekanizma 3D
python3 scripts/build_all_models_3d.py # 07 dört model 3D
python3 scripts/build_new_models_3d.py # 08 yeni modeller 3D
python3 scripts/build_yeni_katalog.py # 09 yeni modeller katalog paftası
python3 scripts/build_production_package.py  # Excel + CSV + nesting
python3 scripts/build_teklif.py              # fiyat teklifi
```

`dxf_to_dwg.py` AcCoreConsole ile DWG üretir; `INSUNITS=4 (mm)`, `MEASUREMENT=1`, `LTSCALE=10` ayarlarını yapar.

## GitHub yedekleme ve doğrulama

- `scripts/backup_to_github.sh ["mesaj"]` — değişiklikleri commit'leyip `origin/main`e gönderir; değişiklik yoksa atlar.
- `.github/workflows/validate.yml` — her push/PR'da `scripts/validate_repo.py` çalışır: DXF'ler ezdxf ile açılır, DWG varlık/boyut ve zorunlu çıktılar kontrol edilir.
- Yerel doğrulama: `python3 scripts/validate_repo.py`.

## 3D model, parça kırılımı ve CNC

- `03_koltuk_3d.dwg`: 22 adet 3DSOLID. Katmanlar:
  - `3D-KARKAS` gri, `3D-DOSEME` kırmızı, `3D-SUNGER` sarı, `3D-AYAK` kahverengi.
  - Oturma ve sırt yastıkları **loft** ile yuvarlatılmış; orta kesitlerde hafif şişkinlik var.
  - Her yastıkta **10–12 mm kumaş kabuğu** (hollow shell) + içinde **sünger çekirdeği** ayrı katmanda modellendi. Sağ taraftaki **kesit detayında** kabuk kalınlığı ve sünger görünür.
  - AutoCAD'de **Visual Styles → Conceptual / Shaded with edges** seçin; `ORBIT` ile döndürün. Kesit için `3D-DOSEME` ve `3D-SUNGER` katmanlarını birlikte açın.
- `04_parca_bom.dwg`: izometrik parça görünümü + 8 satır BOM + 5 satır CNC kesim listesi.
- `05_cek_yat_mekanizmasi.dwg`: A1 1/5; kapalı oturma ve açık yatak konumu, pivotlar, hareket yayı, 6 satır mekanizma parça listesi. Şematik kinematik modeldir; gerçek link boyları tedarikçiye göre güncellenmelidir.
- `06_mekanizma_3d.dwg`: 38 adet 3DSOLID; `MEK-SABIT` (taban), `MEK-LINK` (linkler), `MEK-PIM` (pimler). Kapalı ve açık mekanizma yan yana; `ORBIT` ve `Visual Styles → Conceptual` ile inceleyin.
- `07_tum_modeller_3d.dwg`: **77 adet 3DSOLID**; K-01, Ç-01 kapalı, T-01, U-01 üst sırada, Ç-01 açık (2000×1500 yatak) alt sırada. Tüm yastıklar aynı loft/kabuk/sünger hattıyla üretildi. Ölçüler `scripts/furniture_models.py` içinden gelir; bir ölçü değişince 3D + BOM/CNC + metraj birlikte güncellenir.
- `08_yeni_modeller_3d.dwg`: **43 adet 3DSOLID**; B-01 berjer, P-01 puf ve L-01 L köşe koltuk (şezlong + 3 oturma + 3 sırt yastığı). Aynı kumaş kabuğu/sünger hattı; sol üstte model açıklama bloğu.
- `09_yeni_modeller_katalog.dwg`: A1 1/10; B-01 plan/ön/yan, P-01 plan/ön/yan, L-01 plan/ön/yan + model veri tablosu. `cadkit` yazı stili **ARIAL (Arial TrueType)** kullanır; Standard/txt Türkçe karakterleri `?` yapıyordu.
- CNC listesi 18 mm kayın kontrplak varsayımıyla hazırlanmıştır; gerçek kesim payları, damar yönü ve tedarikçi ölçüleri teyit edilmelidir.
- AutoCAD'de **mekanizma animasyonu** yoktur; hareket kapalı/açık konumlar ve yörünge yayı ile modellendi.

## Üretim paketi

`Mobilya_Uretim_Paketi.xlsx` — dört model için ön üretim paketi:

| Sayfa | İçerik |
|---|---|
| Özet | Model ölçüleri, BOM/CNC/levha/kumaş/sünger/donanım/maliyet toplamları |
| BOM | 4 model × 7–8 satır parça listesi (ölçü, malzeme, adet) |
| CNC | 18 mm kontrplak kesim listesi (en × boy, adet) |
| Kumaş-Sünger | Model başına m² ve kg; %15 dikiş/fire payı dahil |
| Donanım | Ayak, keçe, kuşak, fermuar, zımba, yapıştırıcı, vida, mekanizma |
| Maliyet | Malzeme + işçilik + %10 genel gider; model ve toplam |
| Nesting | 2100×2800 levha yerleşimi; X/Y, döndürme, levha verimi + görsel |

- Nesting: **5 levha**, verim **%92 / %89 / %91 / %90 / %75**; kenar 15 mm, kerf 4 mm, döndürme serbest.
- Toplam: **60,30 m² kumaş**, **54,67 kg sünger** (7 model, 1'er adet).
- **Ön maliyet: 123.923 TL** (7 model × 1 adet, KDV hariç, fiyatlar varsayım).
- Fiyat varsayımları: kontrplak 700 TL/m², kumaş 450 TL/m², sünger 600 TL/kg, kenar bandı 25 TL/m, ayak 120 TL/adet, sarf 600 TL/model, mekanizma 2.500 TL/takım, işçilik 450 TL/saat.
- Aynı veriler `bom.csv`, `cnc.csv`, `nesting.csv`, `kumas_sunger.csv`, `donanim.csv`, `kenar_bandi.csv`, `maliyet.csv` olarak da yazılır; `onizleme_nesting.png` levha yerleşimini gösterir.
- Kaynak veri: `scripts/furniture_models.py`; üretici: `scripts/build_production_package.py`.

## Fiyat teklifi

`Mobilya_Teklif.xlsx` — ön maliyetten üretilen teklif dosyası:

| Kalem | Tutar |
|---|---|
| Maliyet (7 model × 1) | 123.922,83 TL |
| Satış (kâr marjı %35) | 167.295,81 TL |
| KDV %20 | 33.459,16 TL |
| **Genel toplam** | **200.754,97 TL** |

- Teklif no `MOB-2026-001`, geçerlilik 15 gün; teslim 4–6 hafta, ödeme %50 avans + %50 teslim.
- Kâr marjı, KDV, adetler ve teklif bilgileri `scripts/build_teklif.py` başındaki sabitlerden değiştirilir.
- `Maliyet Özeti` sayfası kalem bazında maliyeti, `Teklif` sayfası müşteri fiyatlarını gösterir.

### Parametrik hareket

`MEKHAREKET` komutu ara açıları çizer:

```lisp
(load "/Users/goktugcici/Desktop/Mobilya-Fabrikasi/scripts/mekanizma_hareket.lsp")
MEKHAREKET
;; Açı (0 = kapalı, 90 = açık): 45
```

Not: Bu bir **AutoLISP parametrik modelidir**; native AutoCAD dinamik bloğu değildir. Aynı yaklaşım 3D için `06_mekanizma_3d.dwg` kapalı/açık konumlarıyla verilmiştir.

## Referans analizi

`reference/README.md` içinde indirilen örnekler, kaynaklar ve çıkarılan dersler var. Özetle:

- sc16 (3 kişilik koltuk) plan/ön/arka/yan görünüş düzenini ve ~2,30×0,80 m oranını doğruladı.
- sc04 yan siluet varyasyonları için, sc09 L koltuk planları için, sc02 plan bağlamı için referans.
- Örnekler çoğunlukla ölçüsüz bloklar; bu paftalarda katman, ölçü, malzeme kodu ve BOM eklendi.
- Geometri kopyalanmadı; yalnızca ölçü/çizim dili analizi yapıldı.

## Sıradaki adımlar

1. Gerçek ürün ölçüleri, mekanizma tipi ve kumaş/sünger kalitelerini teyit etmek.
2. Kumaş kabuğuna dikiş/piping eklemek; mekanizmayı native dinamik blok / 3D constraint ile hareket ettirmek.
3. Maliyet tablosunu gerçek tedarikçi fiyatları ve işçilik süreleriyle güncellemek.
4. Yeni modellerin (B-01, P-01, L-01) 3D modellerini üretmek; tüm gamı fabrika onayına sunmak.
5. Plot/CTB ve pafta şablonlarını fabrika standardına göre düzenlemek.
