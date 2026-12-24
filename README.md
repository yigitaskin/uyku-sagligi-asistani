# Uyku Sağlığı Asistanı

BST207-209 Proje dersi kapsamında bir dönem projesi olarak geliştirilen bu yerel web uygulaması, uyku sağlığıyla ilgili Türkçe soruları 15 makalenin özetleri ve seçilmiş bulgularıyla eşleştirir. Yanıtın altında kullanılan çalışmaların DOI ve PubMed bağlantılarını gösterir.

[Final raporu ve yapay zekâ beyanı](FINAL_RAPOR.md) · [Ham veriler](deney_verileri/ham) · [Ön puanlar ve gerekçeler](deney_verileri/on_puanlama/inceleme.csv)

Arşivdeki ölçümler son dil ve arayüz düzenlemelerinden önce alınmıştır. Yeni çalıştırma sonuçları proje köküne yazılır. Arşivdeki puanları yeni yanıtlara aktarmayın.

**Yeni deney** için proje klasöründe `python deney.py hepsi` çalıştırın. İlk turun dosyaları gerekmez. İki CSV üretir.

**Deney için [DENEY.md](DENEY.md) dosyasını okuyun.** Web uygulaması B sürümüdür. Her sürümde güvenlik kontrolü aramadan önce çalışır. A yalnızca araştırmada kullanılır. C sürümünde hibrit arama ve ajan denetimi bulunur.


## Windows’ta Visual Studio Code ile çalıştırma

Web arayüzünü başlatan dosya **uyku_frontend.py** dosyasıdır. Uygulama bilgisayarınızda çalışır ve tarayıcıda açılır. İlk kurulumdan sonra doğrudan 5. adıma geçebilirsiniz.

### 1. Gerekli yazılımları kurun

- [Python](https://www.python.org/downloads/windows/) — 3.10 veya üzeri önerilir.
- [Visual Studio Code](https://code.visualstudio.com/download) — Proje klasörünü açmak ve uygulamayı çalıştırmak için kullanılır.
- [Ollama](https://ollama.com/download/windows) — Dil modelini bilgisayarınızda çalıştırır. Kurulumdan sonra Ollama’yı başlatın.

Uygulama Python’un standart kütüphanesini kullanır. Ek Python paketi veya API anahtarı gerekmez.

### 2. Projeyi VS Code’da açın

1. GitHub sayfasında **Code → Download ZIP** seçeneğine tıklayın. ZIP dosyası zaten elinizdeyse bu adımı atlayın.
2. ZIP dosyasına sağ tıklayın ve **Tümünü Ayıkla** seçeneğini kullanın.
3. VS Code’u açın. **File → Open Folder** menüsünden proje klasörünü seçin.
4. Soldaki **Explorer** panelinde `uyku_frontend.py`, `uyku_asistani.py` ve `uyku_bilgileri.json` dosyalarını birlikte görmelisiniz. Yalnızca bir alt klasör görünüyorsa o klasörü **Open Folder** ile açın.

### 3. Python eklentisini ve yorumlayıcıyı seçin

1. **Ctrl+Shift+X** ile eklentileri açın. [Microsoft’un Python eklentisini](https://marketplace.visualstudio.com/items?itemName=ms-python.python) bulun ve **Install** düğmesine basın.
2. **Ctrl+Shift+E** ile dosyalara dönün ve `uyku_frontend.py` dosyasını açın.
3. **Ctrl+Shift+P** ile komut paletini açın. `Python: Select Interpreter` yazıp Enter’a basın ve kurduğunuz Python sürümünü seçin.

### 4. Dil modelini indirin

VS Code’da **Terminal → New Terminal** menüsünü açın. Alttaki terminalde komutları sırayla çalıştırın. Her komutun tamamlanmasını bekleyin.

```powershell
ollama --version
ollama pull qwen3.5:4b
ollama list
```

İlk indirme için internet bağlantısı gerekir. [Qwen3.5 4B](https://ollama.com/library/qwen3.5:4b) yaklaşık 4 GB’tır. Son komutun çıktısında `qwen3.5:4b` görünüyorsa model hazırdır. Model zaten yüklüyse yeniden indirmeniz gerekmez.

### 5. Web uygulamasını başlatın

1. Ollama’nın açık olduğundan emin olun. VS Code’da proje klasörünü açın.
2. **uyku_frontend.py** sekmesi seçiliyken sağ üstteki **▶ Run Python File** düğmesine basın.
3. Terminalde aşağıdaki satırları gördüğünüzde sunucu hazırdır.

```text
Uyku Sağlığı Asistanı hazır: http://127.0.0.1:8765
15 makale özeti yüklendi. Ollama modeli: qwen3.5:4b
```

Tarayıcı otomatik açılmazsa aynı bilgisayarda [Uyku Sağlığı Asistanı’nı açın](http://127.0.0.1:8765). Sorunuzu yazıp **Yanıtı getir** düğmesine basın. İlk model yanıtı biraz sürebilir.

**Uygulamayı kullanırken terminali açık bırakın.** İşiniz bitince VS Code terminaline tıklayıp **Ctrl+C** ile sunucuyu durdurun.


## Çalıştığını doğrulama

1. [Sunucu kontrolünü açın](http://127.0.0.1:8765/health). `"ok": true` ve `"article_count": 15` görünüyorsa sunucu ve bilgi tabanı hazırdır.
2. Arayüzde “22 yaşındayım. Günde 5 saat uyuyorum. Kaç saat uyumam gerekiyor?” sorusunu sorun. S15 kaynağını görmelisiniz. Bu örnek Ollama çağrısı yapmaz.
3. Modeli sınamak için “Yapay zekâ destekli sohbet botları uyku kalitesini iyileştirmede etkili midir?” sorusunu sorun. **Model özeti** başlığı görünürse uygulama model çıktısını kabul etmiştir. Alt bölümde S02 ve S07 bulguları yer alır. Yalnızca **Kayıtlı kaynak bulguları** görünüyorsa ekrandaki açıklamayı kontrol edin.

## Sık karşılaşılan sorunlar

- **Çalıştırma düğmesi görünmüyor.** Microsoft Python eklentisini ve açık dosyanın `uyku_frontend.py` olduğunu kontrol edin. Alternatif olarak VS Code terminalinde `python uyku_frontend.py` komutunu çalıştırın. Windows’ta `python` tanınmazsa `py uyku_frontend.py` komutunu deneyin.
- **Terminalde soru yazmam isteniyor.** `uyku_asistani.py` komut satırı sürümünü açar. Web arayüzü için Ctrl+C ile durdurup `uyku_frontend.py` dosyasını çalıştırın.
- **Ollama komutu tanınmıyor.** Kurulum tamamlandıktan sonra VS Code’u kapatıp yeniden açın ve yeni terminalde `ollama --version` komutunu deneyin.
- **Dosya bulunamadı.** Terminalin `uyku_frontend.py` dosyasının bulunduğu klasörde açıldığını kontrol edin. Windows'ta `dir` ile dosyaları listeleyebilirsiniz.
- **Ollama bağlantısı kurulamadı.** Ollama'yı başlatıp `ollama list` komutunu tekrar deneyin. Model listede yoksa indirme adımını uygulayın.
- **Model özeti içerik kontrolünden geçmedi.** Uygulama kayıtlı bulguları gösterir. Ayrıntılı ret gerekçesi yalnızca terminalde ve deney izinde bulunur.
- **8765 bağlantı noktası kullanımda.** Önceden başlattığınız uygulama hâlâ açıksa mevcut sayfayı kullanın veya önceki terminalde Ctrl+C ile durdurup tekrar başlatın.

## Örnek sorular

| Soru | İlgili kaynak |
| --- | --- |
| Kafein uyku verimliliğini yüzde kaç azaltır ve derin uykuyu kaç dakika kısaltır? | S11 |
| 22 yaşındayım. Günde 5 saat uyuyorum. Kaç saat uyumam gerekiyor? | S15 |
| Sınav stresi uykuya dalmayı nasıl etkiler? | S14 |
| Yapay zekâ destekli sohbet botları uyku kalitesini iyileştirmede etkili midir? | S02 ve S07 |

## Backend nasıl çalışır?

**Web uygulamasını başlatmak için yalnızca `uyku_frontend.py` dosyasını çalıştırın.** Bu dosya tarayıcı arayüzünü sunar ve Python’un yerel HTTP sunucusunu başlatır. Soru işleme kodunu `uyku_asistani.py` dosyasından çağırır. İkinci bir Python sunucusu başlatmanız gerekmez. Dil modeli gerektiren işlemler için Ollama ayrıca açık olmalıdır.

### Dosyaların görevleri

- **`uyku_frontend.py`** hem HTML, CSS ve JavaScript arayüzünü hem de tarayıcıdan gelen istekleri karşılayan `AssistantHandler` sınıfını içerir. Sunucu `127.0.0.1:8765` adresinde çalışır.
- **`uyku_asistani.py`** içindeki `answer_question()` fonksiyonu kaynak seçimini, gerektiğinde model çağrısını ve yanıt kontrollerini yönetir. Bu dosyayı doğrudan çalıştırırsanız terminalde soru sorabilirsiniz.
- **`uyku_bilgileri.json`** 15 makalenin Türkçe özetlerini, konu etiketlerini, seçilmiş bulgularını ve kaynak bilgilerini içerir. Sunucu açılırken `load_documents()` bu kayıtları belleğe yükler. Dosyayı değiştirirseniz sunucuyu yeniden başlatın.

### Sorudan yanıta

1. **Soruyu alma.** Kullanıcı **Yanıtı getir** düğmesine bastığında tarayıcı soruyu JSON biçiminde `POST /api/ask` adresine gönderir. Sunucu boş veya 700 karakteri aşan soruları reddeder.
2. **Kaynak arama (RAG).** `normalize()` metni aramaya hazırlar. `plan()` sorudaki konuları ve istenen ölçümleri belirler. `retrieve()` konu kurallarıyla aday kaynakları seçer. BM25, sorudaki sözcüklerin makale kayıtlarında ne kadar ayırt edici olduğuna ve ne sıklıkta geçtiğine göre adayları sıralar. Genel aramada en fazla üç kaynak seçilir.
3. **Yanıt hazırlama (LLM).** Model gerektiğinde `generate()`, soruyu ve seçilen metinleri yerel Ollama servisine (`http://127.0.0.1:11434/api/chat`) gönderir. `qwen3.5:4b` soruya göre açıklama yazar, bulguları özetler veya ilgili cümleleri seçer. Sayısal bulgular kayıtlı metinden alınır.
4. **İçerik kontrolü.** Sohbet botları ve uyku hijyeni eğitimi karşılaştırmalarında `summary_issue()` özetin biçimini ve beklenen temel ifadeleri denetler. Özet reddedilirse model gerekçeyle bir kez daha dener. İkinci özet de reddedilirse uygulama ret gerekçesini günlüğe yazar ve kayıtlı bulguları gösterir. Bu kontroller bilimsel doğruluğu garanti etmez.
5. **Sonucu gösterme.** Sunucu tarayıcıya yanıt metnini (`answer`), yanıtın nasıl hazırlandığını (`mode`) ve kullanılan kaynakları (`sources`) gönderir. Tarayıcı bu bilgilerle yanıtı ve makale bağlantılarını gösterir.

### İki örnekle işlem farkı

- **“22 yaşındayım. Günde 5 saat uyuyorum. Kaç saat uyumam gerekiyor?”** Bu soruda Python, S15 kaydındaki öneriyle verilen süreyi karşılaştırır. Model çağrısı yapılmaz. Arayüzde **Doğrudan kaynak bulgusu** görünür.
- **“Sohbet botları uyku kalitesini iyileştirir mi?”** Uygulama S02 ve S07 bulgularını seçip Ollama’dan birlikte yorumlamasını ister. Kontrolden geçen metin **Model özeti** başlığıyla gösterilir. Altındaki araştırma bulguları bilgi tabanından gelir.

### Yerel API’yi VS Code’da deneme

Sunucu çalışırken **Terminal → New Terminal** ile ikinci bir PowerShell terminali açın. Aşağıdaki komutlar arayüzün kullandığı sunucuya doğrudan istek gönderir.

```powershell
$adres = 'http://127.0.0.1:8765'
Invoke-RestMethod -Uri "$adres/health"

$veri = @{ question = '22 yasindayim. Gunde 5 saat uyuyorum. Kac saat uyumam gerekiyor?' } | ConvertTo-Json
$sonuc = Invoke-RestMethod -Uri "$adres/api/ask" -Method Post -ContentType 'application/json' -Body $veri
$sonuc.answer
$sonuc.mode
$sonuc.sources | Select-Object id, citation
```

İlk komut grubunda `ok` değeri doğru ve `article_count` değeri 15 olmalıdır. İkinci grupta yanıt, üretim yöntemi ve S15 kaydı görünür. Bu deneme web sunucusunu ve bilgi tabanını kontrol eder. Ollama’yı sınamak için yukarıdaki sohbet botu sorusunu arayüzden gönderin.

## Testler

İsteğe bağlı olarak VS Code’da **Terminal → New Terminal** ile ayrı bir terminal açın ve proje klasöründe şu komutu çalıştırın.

```bash
python -m unittest -v
```

`test_uyku.py` kaynak seçimini ve yanıt akışını, `test_model.py` model çıktılarının kontrolünü sınar. Otomatik testler Ollama yanıtlarını taklit eder. Gerçek modelle çalışmayı kontrol etmek için web arayüzünde sohbet botu sorusunu sorun ve yanıtın üstündeki üretim yöntemini inceleyin.

## Kapsam ve sınırlamalar

- Makale PDF'leri dağıtıma dahil değildir. DOI ve PubMed bağlantıları üzerinden yayın kayıtlarına ulaşılabilir. Uygulamanın çalışması için PDF gerekmez.
- Uygulama canlı literatür taraması yapmaz. Konu kuralları ve metin kontrolleri bazı soruları veya geçerli yanıtları kaçırabilir.
- Proje eğitim amaçlıdır. Tıbbi tanı veya kişiye özel tedavi sunmaz.
