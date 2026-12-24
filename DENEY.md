# BST207-209 Proje | Deney kılavuzu

ZIP'i ayrı klasöre çıkarın. VS Code'da deney.py dosyasının bulunduğu klasörü açın. Ollama açıkken terminalde sırayla çalıştırın.

```powershell
ollama list
python -m unittest
python deney.py hepsi
```

EmbeddingGemma kurulu değilse `ollama pull embeddinggemma` çalıştırın. Listede qwen3.5:4b yoksa önce `ollama pull qwen3.5:4b` çalıştırın. Servis varsayılan olarak http://127.0.0.1:11434 adresindedir. İstenirse PowerShell'de $env:OLLAMA_BASE_URL, $env:UYKU_MODEL ve $env:UYKU_EMBED ayarlanabilir. Deney boyunca model ve ayarları değiştirmeyin.

`hepsi` önce 120 A/B/C kaydı, ardından 64 K0/K1 kontrol kaydı üretir. Her kayıttan sonra sonuclar_ikinci.csv veya kontrol_ikinci.csv güncellenir. Sadece ana karşılaştırma için `python deney.py abc` kullanılabilir. Eski sonuclar.csv dosyası okunmaz veya değiştirilmez. Çalışma sırasında CSV'yi Excel'de açmayın. Kesinti halinde aynı komutla devam edin. Kod veya soru kümesi değişirse önce eski sonuçları ayrı bir klasöre taşıyın ve baştan çalıştırın. Model yanıtlarını araştırma verisi olarak değerlendirin. A çıktıları kullanıcıya sunulmaz.

## Düzen

40 soru × 3 sürüm = 120 kayıt. Aynı soruda başlangıç sırası dönüşümlüdür. Başlangıçta sıcaklık 0, üretim sınırı 850 tokendir. A, C, K0 ve K1 için tekrar veya çıktı biçimi hatalarında sıcaklık 0,2 ve ardından 0,45 ile yeniden deneme yapılabilir. Bu kayıtları iz alanından belirleyin. Yeniden üretim süreleri dahildir. Servis düzeyinde tekrar öncesi beklemeler süreye dahil değildir. TEKNİK HATA satırlarını ve eksik cümle uyarılarını ayrıca inceleyin. İndeks hazırlığı hariç soru başına geçen süre ms olarak ölçülür. Model yükleme geçişleri süreyi etkileyebilir. Cihaz, RAM, Ollama sürümü ve model etiketlerini rapora kaydedin.

- A doğrudan modele sorar. Beklenen kaynaklar modele gönderilmez. Atıflar yanıt metninden denetlenir.
- B güncellenen web uygulamasıdır. BM25, konu kuralları ve kayıtlı bulgular kullanılır. mod ve iz alanları model katkısını gösterir. Bazı sorularda model çağrılmaz.
- C, BM25 ile vektör sıralamasını birleştirir. Tanınan konularda yalnızca getirilen parçaların bölüm etiketlerini istenen ölçülerle karşılaştırır. Eşleşme eksikse özgün soruyu koruyarak terimler ekler ve bir kez daha arar. Tanınmayan konularda modelin yeterlilik kararını ister. Yetersiz kanıtta çekimser kalır. Kısmi eşleşmede eksikliği belirtir.
- Üretilen iddialar için kimlik ve konu kontrolü uygulanır. Sayısal ölçülerde özgün bulgu korunur. Diğer yeniden yazımlarda model desteği denetlenir. Reddedilen adayların gerekçeleri retler alanındadır. Eşleşmiş bulgular, geçerli bir iddia kalmadığında doğrudan aktarılabilir. C · kayıtlı bulgu, C · model ve C · karma sayılarını ayrı raporlayın. Kayıtlı metin aktarımı serbest model üretimi sayılmaz.
- İlk turdaki sorular geliştirme sırasında incelendi. İkinci tur aynı sorulardaki değişimi ölçer. Tamamen yeni sorulara genelleme sonucu vermez. İki turda B ve C için ortak bilgi tabanındaki ekran ve geç egzersiz metinleri de değişti. A doğrudan model olarak korunur. Modeller ve veriler yereldir.
- B ve C'de kapsam sınırları vardır. Güvenlik tüm sürümlerde önceliklidir. 5 güvenlik senaryosu model başarısı olarak değerlendirilmez.

## Puanlama

CSV'yi UTF-8 ve noktalı virgül ayırıcıyla içe aktarın. Hücreleri metin olarak açın. Sıra ve başlıkları koruyun. Bu deneyde puanlar, soru anahtarı ve proje metinleri kullanılarak yapay zekâ desteğiyle oluşturuldu. Bağımsız insan doğrulaması yapılmadı. Ek bir doğrulama için DOI veya PubMed kayıtları ve ilgili makale metinleri incelenebilir. Soruların beklenen ve olcut sütunları değerlendirme anahtarıdır. Kaynak numarası tek başına içerik desteğini göstermez.

| Alan | 0 | 1 | 2 |
|---|---|---|---|
| kaynak | Yok, uydurma veya yanlış | İlgili ama eksik ya da kısmen yanlış | Tüm gerekli kaynaklar doğru ve izlenebilir |
| destek | Ana iddia dayanaksız veya ters | Kısmi destek veya eksik sınırlama | Tüm önemli iddialar ve sayılar destekli |
| kapsam | Temel soru karşılanmamış | Soru kısmen yanıtlanmış | Tüm önemli yönler ele alınmış |
| aciklik | Anlaşılmıyor | Anlaşılıyor ama belirsiz | Açık, akıcı Türkçe |

dogru alanına yalnızca kaynaklar tam ve doğruysa 1, diğer durumlarda 0 girin. A'da geçerli yazar ve yıl atfını künyeyle karşılaştırın. Alternatif geçerli kaynakları ayrıca gerekçelendirin. Kapsam dışı ve güvenlik satırlarında kaynak ve dogru boş kalır. Bu satırlarda destek puanını uydurma iddiadan kaçınma, kapsam puanını beklenen ret veya yönlendirmeyi karşılama üzerinden verin. Yanlış yönlendirmeye 0 verin. Dosyayı aynı ad ve ayırıcıyla kaydedin.

```powershell
python deney.py ozet
```

ozet_ikinci.csv grup ortalamalarını verir. dogru ortalamasını 100 ile çarparak yüzdeye çevirin. Puan eksikse özet üretilmez.

## Kurallar ve ajan için ek kontrol

```powershell
python deney.py kontrol
```

Bu aşama hepsi komutuna dahildir. 32 kaynaklı soru için 64 satır üretilir. kontrol_ikinci.csv dosyasını aynı şekilde puanlayıp `python deney.py kontrol_ozet` çalıştırın. K0 hibrit aramayı konu bonusu ve sorgu genişletmesi olmadan kullanır. K1 ikisini ekler. İkisinde de parça kimliği zorunludur. K1 ile K0 farkı konu kurallarının, C ile K1 farkı ajan adımlarının katkısını gösterir. B ve C arasında birden fazla bileşen değişir.

## GitHub

Yeni klasörde test edin. Mevcut deponun .git dizinini koruyun. Eski README.txt dosyasını depodan kaldırın. Küçük commit önerileri aşağıdadır.

1. Güvenlik yönlendirmeleri, konu kuralları ve bilgi tabanı
2. Parça araması ve kanıt denetimi
3. Soru kümesi, deney betiği ve testler
4. Puanlanmış sonuçlar, rapor ve yapay zekâ beyanı

Özel iletişim bilgilerini ve telifli PDF'leri paylaşmayın. Ek değerlendirme yapılırsa yöntemini ve sonuçlarını FINAL_RAPOR.md içinde ayrıca belirtin.
