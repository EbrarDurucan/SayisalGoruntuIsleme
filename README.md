# Klasik Görüntü İşleme Yöntemleriyle Mikroskobik Görüntülerde Hücre Segmentasyonu, Sayımı ve Zamansal Analizi

## 1. Proje açıklaması

Bu proje, Üsküdar Üniversitesi Bilgisayar Mühendisliği Yüksek Lisans Programı Görüntü İşleme dersi ara sınav projesi kapsamında hazırlanmıştır.

Amaç, klasik görüntü işleme yöntemleriyle mikroskobik görüntülerde hücre segmentasyonu ve sayımı gerçekleştirmek, farklı algoritma ve parametreleri karşılaştırmak ve en uygun pipeline'ı belirlemektir. Çalışmada 23 deneysel konfigürasyon ve üç aday pipeline değerlendirilmiş, bağımsız test ve zamansal hücre sayımı analizleri gerçekleştirilmiştir. Derin öğrenme kullanılmamıştır.

## 2. Veri seti

Cell Tracking Challenge – Fluo-N2DH-GOWT1 eğitim veri seti kullanılmıştır.

- Resmî web sitesi: [https://celltrackingchallenge.net/](https://celltrackingchallenge.net/)
- Resmî indirme bağlantısı: [https://data.celltrackingchallenge.net/training-datasets/Fluo-N2DH-GOWT1.zip](https://data.celltrackingchallenge.net/training-datasets/Fluo-N2DH-GOWT1.zip)
- Sequence 01 ve 02: 92'şer görüntü, toplam 184 TIFF görüntüsü.
- Görüntü boyutu: 1024 × 1024 piksel; veri tipi: uint8.

Veri seti depoya dahil edilmemiştir. ZIP dosyası yukarıdaki bağlantıdan indirilmelidir.

## 3. Random seed ve deneysel tasarım

```
SEED = 9011 + 2026  # 11037
```

Seed, öğrenci numarasının son beş hanesine 2026 eklenerek hesaplanmıştır. Görüntü seçiminde NumPy rastgele sayı üreteci kullanılmıştır.

| Veri grubu    | Sekans | Kareler                                | Adet |
| ------------- | ------ | -------------------------------------- | ---- |
| Geliştirme    | 01     | 25, 50, 52, 69, 73, 76, 77, 78, 81, 91 | 10   |
| Doğrulama     | 01     | 5, 19, 32, 39, 62                      | 5    |
| Test – Blok 1 | 02     | 0–4                                    | 5    |
| Test – Blok 2 | 02     | 26–30                                  | 5    |
| Test – Blok 3 | 02     | 58–62                                  | 5    |

Geliştirme ve doğrulama kümeleri arasında en az 5 boş kare vardır. Test blokları arasında sırasıyla 21 ve 27 boş kare bulunmaktadır. Seçim `np.random.default_rng(SEED)` ile gerçekleştirilir.

Referans sayımlar TRA anotasyonlarındaki benzersiz pozitif hücre kimliklerinden elde edilmiştir. Test referansları nihai pipeline ve tahminler kilitlendikten sonra okunmaktadır.

## 4. Yazılım gereksinimleri

- Python 3
- Google Colab (önerilen)
- NumPy, Pandas, OpenCV, SciPy, scikit-image, scikit-learn, Matplotlib, tifffile, imagecodecs

Gerekli kütüphaneler `main.ipynb` dosyasının başlangıcında kurulur:

```
%pip install -q imagecodecs tifffile opencv-python-headless scikit-image scipy pandas matplotlib scikit-learn
```

| Kütüphane             | Kullanım amacı                                               |
| --------------------- | ------------------------------------------------------------ |
| NumPy                 | Rastgele seçim, dizi işlemleri, referans sayımı ve metrikler |
| Pandas                | Deney tabloları ve CSV dosyaları                             |
| OpenCV                | Filtreleme, eşikleme, morfoloji ve bağlı bileşen analizi     |
| scikit-image          | Yoğunluk dönüşümü, Watershed ve tepe noktaları               |
| SciPy                 | Görüntü ve mesafe dönüşümü işlemleri                         |
| scikit-learn          | MAE ve MSE hesaplamaları                                     |
| Matplotlib            | Histogramlar ve karşılaştırma grafikleri                     |
| tifffile, imagecodecs | TIFF görüntülerinin okunması ve kod çözme desteği            |

`requirements.txt` dosyasında kullanılan kütüphaneler ve gerçek çalışma ortamındaki sürümleri belirtilmelidir. Notebook kurulum komutunda sürümler sabitlenmemiştir.

### 4.1. Yazılım Ortamı ve Kütüphane Sürümleri

- **Çalışma ortamı:** Google Colab
- **Python sürümü:** 3.13.18
- **Bağımlılık dosyası:** `requirements.txt`

Mevcut çalışma ortamında belirlenen Python kütüphaneleri
ve sürümleri aşağıda verilmiştir.

| Kütüphane | Sürüm |
|---|---|
| NumPy | 2.4.6 |
| Pandas | 2.2.3 |
| OpenCV (opencv-python-headless) | 5.1.0.95 |
| SciPy | 1.16.3 |
| Scikit-image | 0.25.2 |
| Scikit-learn | 1.6.1 |
| Matplotlib | 3.10.0 |
| Tifffile | 2026.11.16 |
| Imagecodecs | 2026.11.11 |

### 4.2. Kütüphanelerin Kurulumu

Deneylerin tekrarlanabilirliğini desteklemek amacıyla
kütüphane sürümleri `requirements.txt` dosyasına
kaydedilmiştir.

Gerekli kütüphaneler aşağıdaki komutla yüklenebilir:

```bash
pip install -r requirements.txt
```

Google Colab ortamında ise `requirements.txt` dosyası
çalışma dizinine yerleştirildikten sonra aşağıdaki
komut çalıştırılmalıdır:

```python
%pip install -r requirements.txt
```

İşlem süreleri kullanılan donanım ve çalışma ortamına
bağlı olarak farklılık gösterebilir.

## 5. Google Colab ortamında çalıştırma

1. [Google Colab](https://colab.research.google.com/) üzerinden `main.ipynb` dosyasını açın.
2. Yeni ve temiz bir çalışma ortamı kullanın. Depodaki hazır sonuç CSV, JSON ve Python dosyalarını çalışma dizinine kopyalamak gerekli değildir.
3. Resmî veri seti ZIP dosyasını indirip Colab dosyalar bölümüne `Fluo-N2DH-GOWT1 (2).zip` adıyla yükleyin. Alternatif olarak aşağıdaki komutu ayrı bir hücrede çalıştırabilirsiniz:
   ```
   !wget -O '/content/Fluo-N2DH-GOWT1 (2).zip' https://data.celltrackingchallenge.net/training-datasets/Fluo-N2DH-GOWT1.zip
   ```
4. ZIP dosyasının `/content/Fluo-N2DH-GOWT1 (2).zip` konumunda bulunduğunu kontrol edin. Notebook arşivi otomatik olarak açar. Beklenen veri dizini:
   ```
   /content/Fluo-N2DH-GOWT1/
   ├── 01/
   ├── 01_GT/TRA/
   ├── 02/
   └── 02_GT/TRA/
   ```
5. Hücreleri baştan başlayarak Bölüm 12 (nihai pipeline kilitleme) sonuna kadar sırasıyla çalıştırın.
6. `final_pipeline_locked.py`, `final_pipeline.json`, `test_predictions_locked.csv` ve `locked_hashes.json` dosyalarını indirin. Test referanslarını okumadan önce bunları GitHub’a ayrı bir commit ile yükleyin.
7. Ardından Bölüm 13 ve 14 hücrelerini çalıştırarak bağımsız test ve zamansal analizi tamamlayın. Test değerlendirme sonuçlarını sonraki ayrı commit ile kaydedin.
8. Üretilen sonuç dosyaları çalışma dizinine kaydedilir. Notebook içerisindeki indirme hücreleriyle bilgisayara alınabilir.

**Önemli:** Kilitli test tahminlerinin ve `locked_hashes.json` dosyasının üzerine yazılması kod tarafından engellenmektedir. Deneyleri yeniden üretmek için temiz bir Colab ortamı kullanın. Önceden üretilmiş kilitli dosyaları ayrı olarak saklayın. Mevcut notebook `/content` yolları ve `google.colab` indirme fonksiyonları içerdiğinden yerel Jupyter ortamında değişiklik yapılmadan çalışması garanti edilmez.

## 6. Kodların çalıştırılma sırası

1. Kütüphanelerin kurulması, veri setinin açılması ve ön incelenmesi.
2. Geliştirme, doğrulama ve test görüntülerinin seed ile seçilmesi.
3. Geliştirme ve doğrulama referans hücre sayılarının belirlenmesi.
4. Baseline yönteminin oluşturulması.
5. Yoğunluk dönüşümlerinin karşılaştırılması.
6. Yumuşatma ve keskinleştirme filtrelerinin karşılaştırılması.
7. Segmentasyon yöntemlerinin karşılaştırılması.
8. Morfolojik işlemler ve nesne ayırmanın incelenmesi.
9. Kontrollü deneyler ve üç aday pipeline'ın oluşturulması.
10. Doğrulama ve nihai pipeline seçimi.
11. Nihai pipeline'ın kilitlenmesi ve test tahminlerinin kaydedilmesi.
12. Bağımsız test performansının ölçülmesi.
13. Ardışık görüntülerde zamansal analiz.

Test veri sızıntısını önlemek için çalışma sırası değiştirilmemelidir.

## 7. Nihai pipeline

Baseline yöntemi, orijinal görüntüye Otsu eşikleme ve bağlı bileşen analizi uygulanmasından oluşur.

Doğrulama kümesinde en düşük MAE değerini elde eden P1 (E18) nihai pipeline olarak seçilmiştir.

| Aşama             | Yöntem ve parametreler                                                   |
| ----------------- | ------------------------------------------------------------------------ |
| Yoğunluk dönüşümü | Contrast Stretching (%1–%99, 0–255, uint8)                               |
| Filtreleme        | Median 5×5                                                               |
| Segmentasyon      | Otsu, THRESH_BINARY, otomatik eşik, maksimum 255                         |
| Morfoloji         | Dilation, eliptik 5×5 kernel, 1 iterasyon                                |
| Hücre sayımı      | Connected Components, 8-komşuluk, minimum alan 1 piksel, arka plan hariç |

Watershed uygulanmamıştır. Nihai parametreler `final_pipeline.json`, kaynak kod `final_pipeline_locked.py` dosyasında saklanır. Kilitli dosyaların bütünlüğü SHA-256 ile kontrol edilir.

## 8. Üretilen dosyalar

### CSV dosyaları

| Dosya                                                          | Açıklama                                                                                                                                                                                     |
| -------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `selected_frames.csv`                                          | Seçilen 30 görüntü ve seed bilgileri                                                                                                                                                         |
| `reference_counts_dev_val.csv`                                 | Geliştirme ve doğrulama referans sayıları                                                                                                                                                    |
| `baseline_dev_results.csv`, `baseline_dev_metrics.csv`         | Baseline kare sonuçları ve performans metrikleri                                                                                                                                             |
| `intensity_dev_results.csv`, `intensity_dev_metrics.csv`       | Yoğunluk dönüşümü deneyleri                                                                                                                                                                  |
| `filter_dev_results.csv`, `filter_dev_metrics.csv`             | Filtreleme deneyleri                                                                                                                                                                         |
| `segmentation_dev_results.csv`, `segmentation_dev_metrics.csv` | Segmentasyon deneyleri                                                                                                                                                                       |
| `morphology_dev_results.csv`, `morphology_dev_metrics.csv`     | Morfolojik işlem deneyleri                                                                                                                                                                   |
| `experiments.csv`                                              | Notebook tarafından aşamalı güncellenen deney tablosu; tam çalıştırma sonunda E01–E23 olmak üzere 23 konfigürasyon içerir                                                                    |
| `experiments (1).csv` – `experiments (4).csv`                  | İndirme sırasında farklı adlarla saklanan deney tablosu sürümleri; mevcut depoda `experiments (4).csv` 23 konfigürasyonlu son tablodur. Bunlar notebook tarafından ayrı isimlerle üretilmez. |
| `controlled_comparisons.csv`                                   | Kontrollü deney karşılaştırmaları                                                                                                                                                            |
| `pipeline_configs.csv`                                         | Üç aday pipeline'ın konfigürasyonları                                                                                                                                                        |
| `pipeline_dev_results.csv`, `pipeline_dev_metrics.csv`         | Adayların geliştirme sonuçları                                                                                                                                                               |
| `pipeline_val_results.csv`                                     | Adayların kare bazlı doğrulama sonuçları                                                                                                                                                     |
| `pipeline_val_metrics.csv` / `validation_results.csv`          | Doğrulama performans özeti; depodaki kayıt `validation_results.csv` adındadır                                                                                                                |
| `test_predictions_locked.csv`                                  | Test referansları okunmadan oluşturulan kilitli tahminler                                                                                                                                    |
| `reference_counts_test.csv`                                    | Bağımsız test referans sayıları                                                                                                                                                              |
| `test_results.csv`                                             | Test tahminleri ve referansların birleştirilmiş sonuçları                                                                                                                                    |
| `test_comparison_table.csv`                                    | Gerçek sayılar, tahminler ve mutlak hatalar                                                                                                                                                  |
| `test_metrics.csv`                                             | MAE, RMSE, Bias, tam sayım doğruluğu ve işlem süresi                                                                                                                                         |
| `temporal_analysis.csv`                                        | Kare bazında zamansal sayım değişimleri                                                                                                                                                      |
| `temporal_summary.csv`                                         | Blok bazında zamansal analiz özeti                                                                                                                                                           |

### Grafik dosyaları

| Dosya                  | Açıklama                                               |
| ---------------------- | ------------------------------------------------------ |
| `temporal_block_1.png` | Kare 0–4 için gerçek, baseline ve nihai hücre sayımı   |
| `temporal_block_2.png` | Kare 26–30 için gerçek, baseline ve nihai hücre sayımı |
| `temporal_block_3.png` | Kare 58–62 için gerçek, baseline ve nihai hücre sayımı |

Yoğunluk histogramları, filtreleme, segmentasyon, morfoloji ve doğrulama karşılaştırma grafikleri notebook çalıştırıldığında ekranda gösterilir. Üç zamansal grafik 300 DPI PNG olarak kaydedilir. Veri seti görüntüleri ve anotasyonları depoya eklenmemelidir; notebook paylaşılmadan önce bu görüntüleri içeren çıktılar temizlenmelidir.

### Diğer dosyalar

| Dosya                      | Açıklama                                                                                                                       |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| `main.ipynb`               | Projenin ana deney ve analiz notebook'u                                                                                        |
| `Rapor_Gorselleri.ipynb` | Proje raporu için tamamlayıcı görselleştirme kodları |
| `final_pipeline.json`      | Nihai pipeline parametreleri                                                                                                   |
| `final_pipeline (1).json`  | Depoda bulunan ek JSON kopyası; notebook bu adla ayrı dosya üretmez. Kilitli değerlendirmede `final_pipeline.json` kullanılır. |
| `final_pipeline_locked.py` | Kilitlenen pipeline ve baseline fonksiyonları                                                                                  |
| `locked_hashes.json`       | SHA-256 bütünlük kontrol değerleri                                                                                             |

## 9. Test veri sızıntısının önlenmesi

Bölüm 12’de test referansları kullanılmadan 15 görüntü için baseline ve nihai pipeline tahminleri üretilir (toplam 30 tahmin). SHA-256 değerleri `final_pipeline_locked.py`, `final_pipeline.json` ve `test_predictions_locked.csv` için hesaplanarak `locked_hashes.json` dosyasına kaydedilir.

Bölüm 13’te bu üç dosyanın bütünlüğü doğrulandıktan sonra `02_GT/TRA` referansları okunur. Test değerlendirmesi sırasında yeni tahmin üretilmez ve test sonuçlarına göre parametreler değiştirilmez. Değerlendirme sonunda dosyaların bütünlüğü tekrar kontrol edilir.

Notebook'un yeniden çalıştırılabilirliğini sağlamak amacıyla her tam çalıştırmada `/content/reproduction_outputs` altında bağımsız bir çalışma klasörü oluşturulur. Böylece önceki çalıştırmalarda oluşturulan kilitli dosyaların üzerine yazılması önlenir.

Kilitleme commit’i ile test değerlendirme commit’i ayrı olmalıdır. SHA-256 kontrolü tek başına commit sırasını doğrulamaz.

## 10. Sonuç Özeti

Proje kapsamında klasik görüntü işleme yöntemleri kullanılarak
23 farklı deneysel konfigürasyon ve üç aday pipeline değerlendirilmiştir.
Geliştirme ve doğrulama deneyleri sonucunda P1 (E18), nihai pipeline
olarak seçilmiştir.

### 10.1. Geliştirme ve Doğrulama Sonuçları

| Veri grubu | Nihai pipeline MAE |
|------------|-------------------:|
| Geliştirme | 3,90 |
| Doğrulama | 4,40 |
| Bağımsız test | 41,20 |

Nihai pipeline, geliştirme kümesinde baseline MAE değerini
727,0'dan 3,9'a düşürerek %99,46 oranında hata azalması sağlamıştır.
Doğrulama aşamasında ise üç aday pipeline arasında en düşük MAE,
RMSE ve ortalama işlem süresi değerlerini elde etmiştir.

### 10.2. Bağımsız Test Performansı

Sequence 02 üzerinden seçilen 15 bağımsız test görüntüsünde
baseline ve nihai pipeline karşılaştırılmıştır.

| **Metrik** | **Baseline** | **Nihai pipeline** |
|------------|-------------:|-------------------:|
| Test MAE | 1804,4 | 41,2 |
| Test RMSE | 1819,6715 | 41,7213 |
| Bias | 1804,4 | 41,2 |
| Tam sayım doğruluğu (%) | 0,0 | 0,0 |
| Ortalama süre (ms) | 12,8198 | 73,0924 |

**Kaynak:** `test_metrics.csv`

### 10.3. Temel Bulgular

- Nihai pipeline, bağımsız test kümesinde MAE değerini
  **%97,72 oranında azaltmıştır.**
- 15 test görüntüsünün tamamında baseline yönteminden
  daha düşük mutlak hata elde edilmiştir.
- Gürültü kaynaklı fazla sayım önemli ölçüde azaltılmıştır.
- RMSE ve Bias değerlerinde belirgin iyileşme sağlanmıştır.
- Ortalama işlem süresi yaklaşık 5,7 kat artmıştır.
- Tam sayım doğruluğu %0 olarak kalmış ve fazla sayım
  problemi tamamen giderilememiştir.

### 10.4. Zamansal Analiz Sonuçları

Üç bağımsız test bloğunda ardışık görüntüler arasındaki
hücre sayısı değişimleri incelenmiştir.

| Test bloğu | Baseline | Nihai pipeline |
|------------|---------:|---------------:|
| Blok 1 – Kare 0–4 | 10,75 | 3,50 |
| Blok 2 – Kare 26–30 | 41,75 | 5,25 |
| Blok 3 – Kare 58–62 | 46,00 | 7,75 |

Tablodaki değerler ortalama mutlak ardışık hücre sayısı
değişimini ifade etmektedir.

Nihai pipeline, üç test bloğunun tamamında daha düşük
sayım dalgalanmaları üreterek zamansal açıdan daha kararlı
sonuçlar sağlamıştır. Ancak gerçek hücre sayıları tam olarak
yansıtılamamıştır.

**Kaynak:** `temporal_summary.csv`

### 10.5. Sınırlamalar ve Geliştirilebilecek Yönler

Doğrulama kümesinde 4,4 olan MAE değerinin bağımsız test
kümesinde 41,2'ye yükselmesi, yöntemin farklı görüntü
sekanslarına genelleme başarısının sınırlı olduğunu göstermektedir.

Bu durumun olası nedenleri:

- Sekanslar arasındaki piksel yoğunluğu farklılıkları.
- Arka plan gürültüsünün hücre olarak algılanması.
- Hücre bölgelerinin parçalı segmentasyonu.
- Minimum nesne alanının 1 piksel olarak belirlenmesi.
- Hücrelerin şekil, boyut ve parlaklık farklılıkları.

Gelecek çalışmalarda minimum nesne alanı filtrelemesi,
arka plan düzeltme, alternatif eşikleme yöntemleri ve farklı
morfolojik işlemler araştırılabilir. Daha fazla görüntü sekansı
kullanılarak genelleme performansı geliştirilebilir.

### 10.6. Genel Değerlendirme

Çalışma sonucunda klasik görüntü işleme yöntemlerinin
uygun algoritma ve parametrelerle birleştirilmesinin hücre
sayım hatalarını önemli ölçüde azaltabildiği gösterilmiştir.

Nihai pipeline, baseline yöntemine kıyasla daha düşük sayım
hatası ve daha kararlı zamansal sonuçlar üretmiştir. Bununla
birlikte, bağımsız test görüntülerindeki fazla sayım problemi
ve sınırlı genelleme performansı yöntemin geliştirilmeye
açık olduğunu göstermektedir.

Çalışmada derin öğrenme yöntemleri kullanılmamış, bütün
deneyler klasik görüntü işleme teknikleriyle gerçekleştirilmiştir.

**Not:** İşlem süreleri kullanılan donanıma ve çalışma
ortamına bağlı olarak değişiklik gösterebilir.

## 11. Ek Görselleştirme Çalışmaları

`main.ipynb` dosyasında projenin temel algoritmaları, deneysel karşılaştırmaları, doğrulama, bağımsız test ve zamansal analiz işlemleri gerçekleştirilmiştir.

Ana notebook içerisinde yer almayan ve proje raporunda ihtiyaç duyulan ek görsellerin oluşturulması amacıyla `Rapor_Gorselleri.ipynb` dosyası hazırlanmıştır.

Bu dosyada nihai pipeline değiştirilmeden mevcut deneysel sonuçlar ve sabitlenen pipeline kullanılarak rapora yönelik ek görselleştirmeler gerçekleştirilmiştir.

Bu çalışma, yeni bir yöntem veya parametre seçimi içermemekte olup mevcut sonuçların daha anlaşılır biçimde sunulmasını amaçlamaktadır.
