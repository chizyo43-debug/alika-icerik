# AliKa içerik deposu

AliKa uygulamasının ders içeriği: Türkiye ortaokul **5–8. sınıf** soru bankaları ve konu anlatımları (2026–2027 öğretim yılı),
**LGS 2027 deneme** paketi, **LGS 2028 hazırlık (7. sınıf)** paketleri, **ilkokul (6–10 yaş) görsel etkinlik** paketi, **ilkokul yaş paketleri (6–9 yaş)**, **BİLSEM tarzı düşünme soruları** ve
AliKa TV oyun paketleri; ayrıca **Japonya ortaokul (中学校 1–3 = 7–9. sınıf)** ve **Güney Kore ortaokul (중학교 1–3 = 7–9. sınıf)**
soru bankaları ve konu anlatımları.
Eski Türkiye verisi ve eski ülke paketleri kaldırıldı; geçmiş sürümler git geçmişinde durur. Japonya ve Kore paketleri yeni sistemle
baştan üretildi.

## Düzen

```
turkiye/<N>-sinif/<ders-klasörü>/<paket>.jsonl   ders paketleri (Question/Note 2.2, JSON Lines)
turkiye/8-sinif/lgs-2027/lgs-2027-<ders>.jsonl    LGS 2027 deneme paketi (6 ders, deneme formları)
turkiye/7-sinif/lgs-2028/lgs-2028-<ders>.jsonl    LGS 2028 hazırlık deneme paketi, 7. sınıf (6 ders, 5 form)
turkiye/7-sinif/lgs-2028-unite-setleri/…           LGS 2028 hazırlık ünite setleri, 7. sınıf (6 ders, 43 ünite)
japonya/<N>-sinif/<ders-slug>/<slug>-<N>-<parça>.jsonl  Japonya ders paketleri, 7–9. sınıf (Japonca)
kore/<N>-sinif/<ders-slug>/<slug>-<N>-<parça>.jsonl     Güney Kore ders paketleri, 7–9. sınıf (Korece)
ilkokul/gorsel-etkinlikler/<paket>.jsonl          ilkokul görsel etkinlik paketi (dilden bağımsız, visualChoice v3)
ilkokul/yas/ilk-y<yaş>-<alan>.jsonl                ilkokul yaş paketleri, 6–9 yaş (Question/Note 2.2, Türkçe)
ilkokul/bilsem/ilk-bilsem.jsonl                   BİLSEM tarzı düşünme soruları, 6–9 yaş (Question/Note 2.2, Türkçe)
ilkokul/ses/ilk-y6-<alan>-ses.zip                 6+ yaş paketlerinin anlatım sesi (narration-assets.json + MP3)
KATALOG.json                                      paket listesi, soru sayıları, sha256
dogrulayici/                                      uygulamanın doğrulayıcısı (alika main kopyası) + kalite kapısı
games/                                            AliKa TV oyun paketleri (Çarkıfelek, İsim Şehir), bkz. games/README.md
tools/, tests/                                    oyun paketi üreticileri ve testleri
.github/workflows/icerik.yml                      CI: kalite kapısı + oyun paketleri güncel mi
```

Ders klasörleri: `turkce`, `matematik`, `fen-bilimleri`, `sosyal-bilgiler` (5–7), `inkilap-tarihi` (8), `ingilizce`,
`din-kulturu-ve-ahlak-bilgisi` (5, 7, 8), `din-kulturu` (6), `bilisim-teknolojileri` (5–6), `teknoloji-ve-tasarim` (7–8).

LGS paketi ders paketlerinden ayrıdır: kimlikler `tr.g08.<ders>.lgs2027`, başlıkta `assessment.kind: lgs-deneme`
(`examOnly`); uygulama bu soruları yalnız LGS deneme bölümünde kullanır. Yeni deneme formları aynı paketin bir üst sürümüyle gelir.

LGS 2028 hazırlık (7. sınıf, TYMM; İngilizce 2018 programı) iki parçadır:
- Deneme paketi `tr.g07.<ders>.lgs2028`: `assessment.exam: lgs-2028-hazirlik`, `examOnly`; 5 form × 90 soru. Uygulama formu
  çocuğun işlediği konulara göre kısaltır (`calendar`). 45 ünite notu yalnız ebeveyn panelinin LGS kartında görünür.
- Ünite setleri `tr.g07.<ders>.lgs2028u`: `assessment` yok, her soruda `lgsSet` bloğu (ünite, set sırası, `requires`);
  konu adı «Ünite setleri — <ünite>». 327 soru, 43 not; notlar Ders Arşivi'nde ünite altında görünür. Setler deneme
  paketinin `calendar`'ıyla açılır, bu yüzden deneme paketi de kurulmalıdır.
- AliKa Windows 1.2.15 ve sonrasını gerektirir (iki öbekli TYMM kodları ve `lgsSet`). Android'de bu kurallar bir sonraki
  Play sürümüyle gelir; o zamana kadar Android bu paketleri reddeder.
- İnceleme: `ai-verified`, insan incelemesi yapılmadı. Bağlam temelli sorular MEB Bağlam Temelli Çoktan Seçmeli Soru
  Yazım Kılavuzu'na göre yazıldı; LGS sorusu değildir.

Ders paketi başına en çok 500 soru; bir ders birden çok pakete (dönem/ünite) bölünür.

## Japonya ortaokul

`japonya/<7|8|9>-sinif/` altında 28 paket, 9.500 soru, 190 konu anlatımı notu (2026–2027 öğretim yılı):

| Ders klasörü | Ders | Sınıflar |
|---|---|---|
| `sugaku` | 数学 | 7, 8, 9 (sınıf başına 2 paket) |
| `rika` | 理科 | 7, 8, 9 (sınıf başına 2 paket) |
| `kokugo` | 国語 | 7, 8, 9 (sınıf başına 2 paket) |
| `eigo` | 英語 | 7, 8, 9 |
| `shakai-chiri` | 社会（地理的分野） | 7, 8 |
| `shakai-rekishi` | 社会（歴史的分野） | 7, 8, 9 |
| `shakai-komin` | 社会（公民的分野） | 9 (2 paket) |

- Program: 中学校学習指導要領（平成29年告示）. Kaynak PDF'in adresi ve sha256'sı paket başlığındaki `sources` alanındadır.
- Paketler: `country: "JP"`, `lang: "ja"`. Kimlikler `jp.g07.current.sugaku-1`, sorular `<paket>.q0001`.
  - 社会'nin alanları programda sınıflara bölünmez. Burada her görev tek sınıfa yerleştirildi, yani her paket tek sınıflıdır.
  - 英語 paketlerinde yönerge ve açıklamalar Japonca, ders metni İngilizcedir.
- Uygulama gereksinimi: Japonca kurallar (kural 19 dile duyarlı, gösterim denetimi paket dilinde, yabancı dil dersinde kural 23) ve Japonya sınıf ZIP'leri alika main 2f6c22c5 ve sonrasını gerektirir. Android'de gerçek cihazda içe aktarma henüz denenmedi.
- İnceleme: `ai-verified`, insan incelemesi yapılmadı (`humanReviewed: false`).

## Güney Kore ortaokul

`kore/<7|8|9>-sinif/` altında 24 paket, 8.600 soru, 172 konu anlatımı notu:

| Ders klasörü | Ders | Sınıflar |
|---|---|---|
| `suhak` | 수학 | 7, 8, 9 (sınıf başına 2 paket) |
| `gwahak` | 과학 | 7, 8, 9 (sınıf başına 2 paket) |
| `gugeo` | 국어 | 7, 8, 9 |
| `yeongeo` | 영어 | 7, 8, 9 |
| `sahoe` | 사회 | 7, 9 (sınıf başına 2 paket) |
| `yeoksa` | 역사 | 8, 9 |

- Program: 2022 개정 교육과정. Kaynak PDF'lerin adresi ve sha256'sı paket başlığındaki `sources` alanındadır.
- Paketler: `country: "KR"`, `lang: "ko"`. Kimlikler `kr.g07.current.suhak-1`, sorular `<paket>.q0001`.
  - Programda sınıf bölüşümü verilmeyen kazanımlar, en az iki yayınevinin ders kitabı içindekilerine göre tek sınıfa yerleştirildi.
  - 영어 paketlerinde yönerge ve açıklamalar Korece, ders metni İngilizcedir.
  - Hassas konularda (독도, 동해, 북한, 일제 강점기 vb.) yalnız programdaki ve 편수자료'daki resmî ifade kullanıldı.
- **9. sınıf ön hazırlıktır.** 2022 programı 중3'e Mart 2027'de (2027학년도) geçer; 2026 öğretim yılında 중3 hâlâ 2015
  programıyla okur. 9. sınıf paketlerinde `schoolYear: "2027-2028"` ve paket adının sonunda «· 2027학년도 미리 보기» vardır.
  7–8. sınıf paketleri 2026–2027 öğretim yılı içindir.
- Uygulama: alika main 95150989 ile Windows'ta (içe aktarma, kayıpsız geri okuma, şekil çizimi) ve Android'de gerçek
  cihazda (AliKa 0.3.18; sınıf ZIP'i, konu anlatımı, soru akışı, şekil) örnek paketle denendi.
- İnceleme: `ai-verified`, insan incelemesi yapılmadı (`humanReviewed: false`). Hassas konulu 25 soruyu ayrıca içerik
  sahibi onayladı; bu onay paketlerde değil karar belgelerinde kayıtlıdır. Korece anadil örneklemi yapılmadı.

## İlkokul görsel etkinlikler

`ilkokul/gorsel-etkinlikler/ilkokul-gorsel-renkli-6-10.jsonl`: 6–10 yaş (ilkokul, ortaokul öncesi) için renkli
şekil kartlarıyla 600 görsel soru. Dört tür vardır: benzerlik (325), «Sıradaki ne?» (100), «Farklı olanı bul» (100)
ve «Tabloyu tamamla» (75). Sorular 24 ailede B1–B6 basamaklarına dizilidir. Metin, okuma ya da ses gerektirmez
(`lang: zxx`); kartlar renk körü dostu Okabe-Ito tonlarıyla çizilir.

- Ders paketi değildir: Question/Note 2.2 kuralları (`pack_validate`) uygulanmaz. Kalite kapısı her sorunun yapısını
  uygulamanın visualChoice sözleşmesiyle (`dogrulayici/windows/visual_choice.py`) denetler; bu pakette bilinen bulgu
  yoktur. Sözleşme doğru şıkkın kendisini yeniden hesaplamaz; o denetim üretim tarafında yapılır (aşağıda).
- Uygulamaya paket olarak içe aktarılır. visualChoice v3 kartları AliKa Windows 1.2.12 ve sonrası ile alika main
  764bea29 sonrası Android sürümlerini gerektirir. 500'ü aşan tek dosyayı eski Android sürümleri kısaltıyordu; yeni
  sürümler dosya başına 2.000 soruya kadar alır.
- İnceleme durumu: `reviewStatus: pending`, `humanReviewed: false`. Yaş yerleşimi editoryaldir, çocuklarla henüz
  denenmedi (`agePlacement: editorial-not-child-validated`). Doğru şıklar üreticide kuraldan hesaplanır ve üretim
  tarafındaki ayrı bir doğrulayıcı her sorunun kaydındaki `semanticCase`'ten yeniden hesaplayarak denetler (o araç bu
  depoda değildir).
- Açık işler (paket başlığında `publishable: false` bu yüzden duruyor): v3 destekli Android sürümünün yayımlanması,
  Windows'ta kartların gerçek ekran denetimi, ödül akışının cihazda kabulü, çocuk denemesi (4x4 kartlar dahil).
  Paketin Android'de içe aktarımı ve çizimi bir test telefonunda denendi (600/600).
- Lisans: depodaki öteki içerik paketleri gibi CC BY-NC 4.0 (bu paketin başlığında `license` alanı yoktur).

## İlkokul yaş paketleri ve BİLSEM

`ilkokul/yas/`: 6, 7, 8 ve 9+ yaş için 46 paket, 2.299 soru. Her yaşta altı beceri alanı vardır (Sayı ve İşlem,
Şekil ve Uzay, Dikkat ve Veri, Mantık ve Örüntü, Dil ve Okuma, Hayat ve Doğa); 6+ yaşta Dil ve Okuma'ya ek olarak harf
gruplarına göre dört ilk okuma paketi (OKU1–4) vardır. Kaynak: MEB ilkokul TYMM programları (1–4. sınıf).
7+, 8+ ve 9+ yaşta her alanın 50 soruluk ikinci paketi de vardır (ör. `ilk-y7-say2`).

- Yaş seçimi uygulamada yapılır (`setup_wizard.primary_age`, 6–9; 9 = 9 yaş ve üstü). Paket başlığındaki `ageBand`
  [alt, üst) aralığıdır; `KATALOG.json`'daki `yas` [en küçük, en büyük] yaştır (ör. 6+ paketi `[6, 6]`). Her paketin
  `grade` alanı yaşın sınıfıdır (6 → 1 … 9 → 4); uygulama ilkokul profilinde yalnız o sınıfın sorularını açar.
- 6+ paketleri sesli sorudur: sorularda `narration` (kök, şıklar, açıklama) assetId'leri vardır. Sesler paket başına
  ayrı `ilkokul/ses/<paket>-ses.zip` dosyasındadır (uygulamanın ses paketi sınırı 1.000 dosya / 32 MB olduğu için tek
  zip yerine paket başına). Kalite kapısı her zip'in dosya başına sha256'sını ve eşi olan paketteki her assetId'nin
  zip'te bulunduğunu denetler.
- `ilkokul/bilsem/ilk-bilsem.jsonl`: 6–9 yaş için 200 şekilli düşünme sorusu (yaş başına 50; soru `grade`'i yaşın
  sınıfıdır, uygulama çocuğun yaşına uyan 50 soruyu açar). BİLSEM tanılama sorusu değildir; MEB ile bağlantısı yoktur.
  Resimli şıklı (visualChoice) 108 sorudaki kural 2 bulgusu bilinen yanlış alarmdır (şekil `figure`'da değil
  `visualChoice`'tadır; uygulama bu soruları çizer) ve `bilinen-bulgular.json`'dadır.
- Kimlikler: paket `tr-ilk-y6-dik`, kayıtlar `tr-ilk-y6-dik-q001` / `-n001` (eski taslak kimliği `sourceRecordId`'de).
- İnceleme: `ai-verified` (bağımsız kör AI incelemesi + Claude doğrulaması; karar belgesi hash'i `provenance`'ta),
  `humanReviewed: false`. İkinci paketler (`…2`) ayrı bir Claude oturumunda üretildi ve başka bir Claude oturumunda
  denetlendi; bağımsız kör inceleme yapılmadı (paket `disclosure` alanında yazar).
  Yaş yerleşimi editoryaldir, çocuklarla denenmedi (`agePlacement: editorial-not-child-validated`).
- Uygulama: yaş seçimi, sesli soru ve ilkokul soru süzgeci gerektirir; site kataloğu `requirements.primary` ile ister.

## Program

- 5., 6. ve 7. sınıf: Türkiye Yüzyılı Maarif Modeli (TYMM) programları.
- 8. sınıf ve 7. sınıf İngilizce: 2018/2019 programları (2026–2027'de yürürlükte); yeni program yürürlüğe girince güncellenecek.
- Her soruda `objective` (öğrenme çıktısı kodu), `topic`, `topicKey`, `unitKey`, `noteId`, `level` bulunur.

## Gösterim

Sorular MEB sınav biçimine göre yazılır (kök kalın, kökteki olumsuz sözcük altı çizili, bağlam ayrı `context` alanında,
öncüller I. II. III.). Metin işaretleri AMI biçimindedir (`__altı çizili__`); bunu kullanan paketlerin başlığında
`"textMarkup": "alika-ami/1"` vardır. Şekiller AliKa Figure Spec'e (`dogrulayici/shared/figure_spec.json`) uyar.
Bu özellikler AliKa Android 0.3.11 / Windows (alika main 2026-10-17) ve sonrasını gerektirir.

## Yeni içerik eklemek

1. Paketi `turkiye/<N>-sinif/<ders-klasörü>/` (Japonya için `japonya/…`, Kore için `kore/…`) altına `.jsonl` olarak koyun (ya da mevcut paketi güncelleyin).
   **Mevcut paketin içeriği değişiyorsa başlıktaki `version` bir artırılır**: uygulama, kurulu paketin yerine ancak
   daha yüksek sürümü kurar («sürüm N, kurulu sürüm N değerinden yeni değil» hatası).
2. Doğrulayın: `python dogrulayici/tools/pack_validate.py turkiye/<N>-sinif/<ders>/<paket>.jsonl` → **0 HATA** olmalı.
3. Kataloğu yenileyin: `python dogrulayici/kontrol.py --katalog-yaz`.
4. Kalite kapısını çalıştırın: `python dogrulayici/kontrol.py` (CI aynı komutu çalıştırır).

Kalite kapısı yeni HATA'ya izin vermez. `dogrulayici/bilinen-bulgular.json` uygulama ekibine raporlanmış yanlış alarmları
tutar (ör. Türkçe yazım öğreten sorulardaki «13.00» saat yazımı, İngilizce metindeki saat); doğrulayıcı düzeldikçe bu liste kısalır.
Listeye yalnız onaylı yanlış alarm eklenir (`--temel-yaz`).

## Doğrulayıcı

`dogrulayici/` uygulama deposundaki doğrulayıcının birebir kopyasıdır (kaynak commit `dogrulayici/KAYNAK.txt`).
Elle değiştirilmez; uygulama tarafında güncellenince yeniden kopyalanır.

## İnceleme durumu

İçerik yapay zekâ ile üretildi ve yapay zekâ ile incelendi. Her kaydın durumu kendi alanlarındadır: `reviewStatus`
(`ai-verified`), `reviewedContentSha256` (incelenen içeriğin hash'i), `reviewDecisionSha256` ve `provenance` (karar belgesinin hash'i).
Damga inceleyen modeli adlandırmaz. İnsan incelemesi yapılmadı (`humanReviewed: false`).

## Lisans

İçerik paketleri CC BY-NC 4.0 (paket başlığındaki `license` alanı).
